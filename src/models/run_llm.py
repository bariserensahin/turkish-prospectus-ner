"""LLM ile az-veri NER (in-context learning), yerel Ollama üzerinden.

Örnek:
  python src/models/run_llm.py --data tlner --model qwen3-vl:4b-instruct --k 0
  python src/models/run_llm.py --data tlner --model qwen3-vl:4b-instruct --k 5 --seed 1

Prompt = görev + her türün bir satırlık tanımı (configs/labels_<veri>.json) + K alt kümesindeki cümleler
(cümle -> JSON) + test cümlesi. K alt kümesi experiments/splits/<veri>_K<K>_seed<s>.json dosyasından gelir;
örnekler yalnız o alt kümeden seçilir (tüm havuzdan seçmek K'yı ihlal eder). Alt küme --max-demos'tan büyükse
test cümlesine BM25 ile en benzer cümleler alınır.

Çıktı Ollama'nın `format` parametresine verilen JSON şemasıyla sınırlanır: {"varliklar": [{"metin", "tur"}]},
`tur` yalnız izin verilen türlerden. Her `metin` cümlede soldan sağa aranır (src/eval/spans.py); bulunamayan
çıktı "uydurma" sayılır ve oranı metrics.json'a yazılır. Sıcaklık 0. Her istek ve cevap
experiments/cache/llm_<model>.jsonl dosyasında saklanır; aynı istek tekrar modele gönderilmez.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import random
import sys
import time
import urllib.error
import urllib.request
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src" / "eval"))
from score import write_run  # noqa: E402
from spans import surface_to_bio  # noqa: E402

DATA = {
    "tlner": {"pool": ROOT / "data/external/tlner/train.jsonl", "test": ROOT / "data/external/tlner/test.jsonl",
              "domain": "Türkçe Yargıtay kararları"},
    "prosp": {"pool": ROOT / "data/annotated/pool.jsonl", "test": ROOT / "data/annotated/test.jsonl",
              "domain": "Türkçe ilaç kullanma talimatları (prospektüs)"},
}


def read_jsonl(p: Path) -> list[dict]:
    return [json.loads(l) for l in p.open(encoding="utf-8") if l.strip()]


def dev_rows(pool: list[dict], n: int, exclude: set[str], allowed: set[str] | None = None) -> list[dict]:
    """Ayar denemesi için havuzdan sabit n cümle (tohum 13). exclude: prompttaki örnekler; allowed: izinli kimlikler."""
    rows = [r for r in sorted(pool, key=lambda r: r["id"]) if allowed is None or r["id"] in allowed]
    random.Random(13).shuffle(rows)
    return [r for r in rows if r["id"] not in exclude][:n]


def gold_entities(row: dict) -> list[dict]:
    out, i, tags, toks = [], 0, row["tags"], row["tokens"]
    while i < len(tags):
        if tags[i] != "O":
            typ, j = tags[i][2:], i + 1
            while j < len(tags) and tags[j] == f"I-{typ}":
                j += 1
            out.append({"metin": " ".join(toks[i:j]), "tur": typ})
            i = j
        else:
            i += 1
    return out


class BM25:
    def __init__(self, docs: list[list[str]], k1: float = 1.5, b: float = 0.75):
        self.docs = [[t.casefold() for t in d] for d in docs]
        self.avg = sum(map(len, self.docs)) / max(1, len(self.docs))
        df = Counter(t for d in self.docs for t in set(d))
        n = len(self.docs)
        self.idf = {t: math.log(1 + (n - f + 0.5) / (f + 0.5)) for t, f in df.items()}
        self.tf = [Counter(d) for d in self.docs]
        self.k1, self.b = k1, b

    def top(self, query: list[str], n: int) -> list[int]:
        q = [t.casefold() for t in query]
        scores = []
        for i, (d, tf) in enumerate(zip(self.docs, self.tf)):
            norm = self.k1 * (1 - self.b + self.b * len(d) / self.avg)
            scores.append(sum(self.idf.get(t, 0) * tf[t] * (self.k1 + 1) / (tf[t] + norm) for t in q if t in tf))
        return sorted(range(len(scores)), key=lambda i: (-scores[i], i))[:n]


def build_messages(domain: str, types: dict, demos: list[dict], sentence: list[str]) -> list[dict]:
    lines = [f"- {t}: {v['tanim']}" for t, v in types.items()]
    system = (
        f"Görevin {domain} metinlerinde adlandırılmış varlık tanımadır. Cümledeki varlıkları bul ve her birini "
        "aşağıdaki türlerden birine ata. Varlık metnini cümlede geçtiği haliyle, kelimesi kelimesine yaz; "
        "değiştirme, düzeltme ya da kısaltma. Aynı varlık birden çok kez geçiyorsa her geçişi ayrı yaz. "
        "Varlık yoksa boş liste döndür.\n\nTürler:\n" + "\n".join(lines))
    msgs = [{"role": "system", "content": system}]
    for d in demos:
        msgs.append({"role": "user", "content": " ".join(d["tokens"])})
        msgs.append({"role": "assistant", "content": json.dumps({"varliklar": gold_entities(d)}, ensure_ascii=False)})
    msgs.append({"role": "user", "content": " ".join(sentence)})
    return msgs


def schema(types: list[str]) -> dict:
    return {"type": "object", "required": ["varliklar"], "properties": {"varliklar": {"type": "array", "items": {
        "type": "object", "required": ["metin", "tur"],
        "properties": {"metin": {"type": "string"}, "tur": {"type": "string", "enum": types}}}}}}


MAX_OUTPUT_TOKENS = 2048  # tekrara giren cevabı keser; en uzun altın cevap ~955 karakter, geçerli en uzun çıktı ~3.200


class Cache:
    def __init__(self, path: Path):
        self.path, self.mem = path, {}
        if path.exists():
            for l in path.open(encoding="utf-8"):
                if l.strip():
                    r = json.loads(l)
                    self.mem[r["key"]] = (r["response"], r.get("prompt_tokens"))

    def get(self, key: str):
        """(cevap, prompt token sayısı) ya da None. Eski kayıtlarda token sayısı None'dır."""
        return self.mem.get(key)

    def put(self, key: str, request: dict, response: str, prompt_tokens: int | None) -> None:
        self.mem[key] = (response, prompt_tokens)
        self.path.parent.mkdir(parents=True, exist_ok=True)
        with self.path.open("a", encoding="utf-8") as f:
            f.write(json.dumps({"key": key, "request": request, "response": response,
                                "prompt_tokens": prompt_tokens}, ensure_ascii=False) + "\n")


def ollama_chat(host: str, req: dict, timeout: int) -> tuple[str, int | None]:
    """Cevap metni ve Ollama'nın işlediği prompt token sayısı (prompt_eval_count).

    Ollama varsayılan olarak num_ctx'e sığmayan promptu uyarı vermeden baştan kırpar (sistem mesajı ve örnekler
    kaybolur). `truncate: false` ile bunun yerine hata döner; koşu durur. Alan önbellek anahtarına girmez.
    Cevap MAX_OUTPUT_TOKENS'ta kesilir (kesilen JSON bozuk sayılır); bu da anahtara girmez, çünkü yalnız sonsuz
    tekrara giren cevapları etkiler. Onlar sınırsız halde bağlam dolunca kesiliyor ve yine bozuk çıkıyordu.
    """
    data = json.dumps({**req, "truncate": False,
                       "options": {**req["options"], "num_predict": MAX_OUTPUT_TOKENS}}).encode("utf-8")
    r = urllib.request.Request(f"{host}/api/chat", data=data, headers={"Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(r, timeout=timeout) as resp:
            out = json.loads(resp.read())
    except urllib.error.HTTPError as e:
        raise SystemExit(f"Ollama hatası ({e.code}): {e.read().decode('utf-8', 'replace')[:300]}\n"
                         "Prompt bağlama sığmıyorsa --num-ctx'i artırın ya da --max-demos'u düşürün.") from e
    return out["message"]["content"], out.get("prompt_eval_count")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", choices=DATA, default="tlner")
    ap.add_argument("--model", required=True, help="Ollama model adı, ör. qwen3-vl:4b-instruct")
    ap.add_argument("--k", type=int, default=0)
    ap.add_argument("--seed", type=int, default=1, help="K alt kümesinin tohumu")
    ap.add_argument("--max-demos", type=int, default=20)
    ap.add_argument("--num-ctx", type=int, default=8192)
    ap.add_argument("--host", default="http://localhost:11434")
    ap.add_argument("--timeout", type=int, default=600)
    ap.add_argument("--limit-test", type=int)
    ap.add_argument("--dev", type=int, help="test yerine havuzdan bu kadar cümlede dene (ayar için; prosp: insan "
                                            "denetimli KT'ler). Çıktı adı dev_ ile başlar, tablolara girmez")
    ap.add_argument("--out")
    a = ap.parse_args()

    cfg = json.loads((ROOT / f"configs/labels_{a.data}.json").read_text(encoding="utf-8"))["types"]
    test = read_jsonl(DATA[a.data]["test"])
    if a.limit_test:
        test = test[: a.limit_test]
    demos_pool = []
    if a.k > 0:
        sub = json.loads((ROOT / f"experiments/splits/{a.data}_K{a.k}_seed{a.seed}.json").read_text(encoding="utf-8"))
        keep = set(sub["ids"])
        demos_pool = [r for r in read_jsonl(DATA[a.data]["pool"]) if r["id"] in keep]
    if a.dev:
        ok = ROOT / f"experiments/splits/{a.data}_insan.json"
        allowed = set(json.loads(ok.read_text(encoding="utf-8"))["ids"]) if ok.exists() else None
        test = dev_rows(read_jsonl(DATA[a.data]["pool"]), a.dev, {d["id"] for d in demos_pool}, allowed)
    bm25 = BM25([d["tokens"] for d in demos_pool]) if len(demos_pool) > a.max_demos else None
    cache = Cache(ROOT / "experiments/cache" / f"llm_{a.model.replace(':', '_').replace('/', '_')}.jsonl")
    fmt = schema(list(cfg))

    y_pred, stats, n_bad_json, n_called = [], {"matched": 0, "unmatched": 0}, 0, 0
    prompt_tokens = []
    t0 = time.time()
    for i, r in enumerate(test):
        demos = [demos_pool[j] for j in bm25.top(r["tokens"], a.max_demos)][::-1] if bm25 else demos_pool
        req = {"model": a.model, "messages": build_messages(DATA[a.data]["domain"], cfg, demos, r["tokens"]),
               "format": fmt, "stream": False, "think": False,
               "options": {"temperature": 0, "seed": 0, "num_ctx": a.num_ctx}}
        key = hashlib.sha256(json.dumps(req, sort_keys=True, ensure_ascii=False).encode("utf-8")).hexdigest()
        hit = cache.get(key)
        if hit is None:
            content, n_tok = ollama_chat(a.host, req, a.timeout)
            cache.put(key, req, content, n_tok)
            n_called += 1
        else:
            content, n_tok = hit
        if n_tok is not None:
            prompt_tokens.append(n_tok)
        try:
            ents = json.loads(content).get("varliklar", [])
            ents = [e for e in ents if isinstance(e, dict) and e.get("tur") in cfg]
        except (json.JSONDecodeError, AttributeError):
            ents, n_bad_json = [], n_bad_json + 1
        tags, st = surface_to_bio(r["tokens"], ents)
        stats = {k: stats[k] + st[k] for k in stats}
        y_pred.append(tags)
        if (i + 1) % 20 == 0:
            print(f"{i + 1}/{len(test)} cümle, {time.time() - t0:.0f} sn", flush=True)

    total = stats["matched"] + stats["unmatched"]
    name = a.out or f"{'dev_' if a.dev else ''}{a.data}_llm-{a.model.replace(':', '-').replace('/', '-')}_K{a.k}_s{a.seed if a.k else 0}"
    write_run(name, test, y_pred, {
        "family": "llm", "model": a.model, "k": a.k, "seed": a.seed if a.k else 0, "data": a.data,
        "n_demos_pool": len(demos_pool), "max_demos": a.max_demos, "demo_selection": "bm25" if bm25 else "all",
        "span_matching": stats, "hallucination_rate": stats["unmatched"] / total if total else 0.0,
        "invalid_json": n_bad_json, "model_calls": n_called, "seconds": round(time.time() - t0, 1),
        "num_ctx": a.num_ctx, "max_output_tokens": MAX_OUTPUT_TOKENS, "max_prompt_tokens": max(prompt_tokens, default=None),
        "prompt_tokens_known": len(prompt_tokens),
    })


if __name__ == "__main__":
    main()
