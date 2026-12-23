"""Bilgisayarda çalışan etiketleme sayfası (yalnız bu makineden açılır, internete bağlanmaz).

  python src/annotate/server.py --kisi C                    # 10 alıştırma KT'si
  python src/annotate/server.py --kisi C --gorev test       # kişiye atanan test KT'leri
  python src/annotate/server.py --kisi C --ozet             # ilerleme ve süre, sayfayı açmadan

Her değişiklik anında kaydedilir (git dışı, metin içerir):
  data/annotation/exports/<kişi>/<kt_id>.conll   "token<TAB>etiket"; import_annotations.py ve agreement.py okur
  data/annotation/exports/<kişi>/_durum.json     KT başına durum, süre (sn), not
  data/annotation/exports/<kişi>/_gecmis.jsonl   her kaydın kopyası (geri dönmek için)

Sayfa etiket önermez, başka kişinin etiketini göstermez.
"""
from __future__ import annotations

import argparse
import csv
import json
import os
import re
import sys
import threading
import time
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src" / "data"))
from import_annotations import DEFAULT_EXPORTS, LABEL_TYPES, PROCESSED, SPLITS, latest, load_skip  # noqa: E402

PAGE = Path(__file__).with_name("page.html")
STATES = ("yeni", "suruyor", "bitti")


def spans_to_tags(spans: list, n: int) -> list[str]:
    """[[başlangıç, bitiş, tür], ...] -> BIO. Aralık, tür ya da çakışma hatasında ValueError."""
    tags = ["O"] * n
    for s, e, t in spans:
        if type(s) is not int or type(e) is not int or not 0 <= s < e <= n or t not in LABEL_TYPES:
            raise ValueError(f"geçersiz varlık: {[s, e, t]}")
        if any(x != "O" for x in tags[s:e]):
            raise ValueError(f"çakışan varlık: {[s, e, t]}")
        tags[s:e] = [f"B-{t}"] + [f"I-{t}"] * (e - s - 1)
    return tags


def tags_to_spans(tags: list[str]) -> list[list]:
    out: list[list] = []
    for i, t in enumerate(tags):
        if t.startswith("B-"):
            out.append([i, i + 1, t[2:]])
        elif t.startswith("I-") and out and out[-1][1] == i and out[-1][2] == t[2:]:
            out[-1][1] = i + 1
        elif t != "O":
            raise ValueError(f"bozuk BIO etiketi: {t} (konum {i})")
    return out


def write_atomic(path: Path, text: str) -> None:
    tmp = path.with_name(path.name + ".tmp")
    tmp.write_text(text, encoding="utf-8", newline="\n")
    for i in range(5):  # OneDrive/virüs tarayıcı dosyayı kısa süre kilitleyebilir
        try:
            os.replace(tmp, path)
            return
        except PermissionError:
            if i == 4:
                raise
            time.sleep(0.1 * (i + 1))


class Store:
    """Bir etiketleyicinin dosyaları. units: {kt_id: [(birim_id, bölüm, tokenlar), ...]}"""

    def __init__(self, folder: Path, units: dict, names: dict[str, str], skip: set[str]):
        self.folder, self.units, self.names, self.skip = folder, units, names, skip
        self.lock = threading.Lock()
        folder.mkdir(parents=True, exist_ok=True)

    def status(self) -> dict:
        f = self.folder / "_durum.json"
        return json.loads(f.read_text(encoding="utf-8")) if f.exists() else {}

    def entry(self, kt: str) -> dict:
        return {"durum": "yeni", "saniye": 0, "not": "", "surum": 0, **self.status().get(kt, {})}

    def listing(self) -> list[dict]:
        st = self.status()
        return [{"kt": k, "ilac": self.names.get(k, ""), "durum": st.get(k, {}).get("durum", "yeni"),
                 "saniye": st.get(k, {}).get("saniye", 0)} for k in self.units]

    def load(self, kt: str) -> dict:
        units = self.units[kt]
        spans: list[list] = [[] for _ in units]
        f = self.folder / f"{kt}.conll"
        if f.exists():
            blocks = [b.split("\n") for b in f.read_text(encoding="utf-8").strip("\n").split("\n\n")]
            rows = [[x.rsplit("\t", 1) for x in b] for b in blocks]
            if [[r[0] for r in b] for b in rows] != [u[2] for u in units]:
                raise ValueError(f"{f.name}: metin korpusla uyuşmuyor; dosya elle değişmiş olabilir")
            spans = [tags_to_spans([r[1] for r in b]) for b in rows]
        return {"kt": kt, "ilac": self.names.get(kt, ""), **self.entry(kt), "birimler": [
            {"id": uid, "bolum": sec, "tokens": toks, "spans": sp, "atla": uid in self.skip}
            for (uid, sec, toks), sp in zip(units, spans)]}

    def save(self, kt: str, spans: list, durum: str, saniye: int, note: str, surum: int) -> dict:
        units = self.units[kt]
        if len(spans) != len(units) or durum not in STATES or type(saniye) is not int or saniye < 0:
            raise ValueError("eksik ya da hatalı kayıt")
        for (uid, _, _), sp in zip(units, spans):
            if sp and uid in self.skip:
                raise ValueError(f"{uid} etiketlenmeyen birim")
        text = "\n".join("".join(f"{t}\t{g}\n" for t, g in zip(toks, spans_to_tags(sp, len(toks))))
                         for (_, _, toks), sp in zip(units, spans))
        with self.lock:
            st, cur = self.status(), self.entry(kt)
            if surum != cur["surum"]:
                raise RuntimeError("Bu KT başka bir sekmede değişti. Sayfayı yenile.")
            new = {"durum": durum, "saniye": saniye, "not": str(note)[:5000], "surum": surum + 1,
                   "zaman": time.strftime("%Y-%m-%dT%H:%M:%S")}
            with (self.folder / "_gecmis.jsonl").open("a", encoding="utf-8", newline="\n") as f:
                f.write(json.dumps({"kt": kt, **new, "spans": spans}, ensure_ascii=False) + "\n")
            write_atomic(self.folder / f"{kt}.conll", text)
            st[kt] = new
            write_atomic(self.folder / "_durum.json", json.dumps(st, ensure_ascii=False, indent=1))
        return new


def make_handler(store: Store, title: str):
    class Handler(BaseHTTPRequestHandler):
        def log_message(self, *args):
            pass

        def reply(self, code: int, body: bytes, ctype: str = "application/json; charset=utf-8") -> None:
            self.send_response(code)
            for k, v in (("Content-Type", ctype), ("Content-Length", str(len(body))), ("Cache-Control", "no-store"),
                         ("X-Content-Type-Options", "nosniff"), ("X-Frame-Options", "DENY")):
                self.send_header(k, v)
            self.end_headers()
            self.wfile.write(body)

        def js(self, code: int, obj) -> None:
            self.reply(code, json.dumps(obj, ensure_ascii=False).encode("utf-8"))

        def local(self) -> bool:
            """Başka bir web sitesinin bu sunucuya istek göndermesini engeller."""
            port = self.server.server_address[1]
            hosts = {f"localhost:{port}", f"127.0.0.1:{port}"}
            origin = self.headers.get("Origin")
            return self.headers.get("Host") in hosts and (origin is None or origin in {f"http://{h}" for h in hosts})

        def do_GET(self):
            if not self.local():
                return self.js(403, {"hata": "yalnız bu bilgisayardan açılır"})
            try:
                if self.path == "/":
                    return self.reply(200, PAGE.read_bytes(), "text/html; charset=utf-8")
                if self.path == "/api/liste":
                    return self.js(200, {"baslik": title, "turler": LABEL_TYPES, "kts": store.listing()})
                m = re.fullmatch(r"/api/kt/(KT\d+)", self.path)
                if m and m[1] in store.units:
                    return self.js(200, store.load(m[1]))
                self.js(404, {"hata": "bulunamadı"})
            except (ValueError, OSError) as e:
                self.js(500, {"hata": str(e)})

        def do_POST(self):
            m = re.fullmatch(r"/api/kt/(KT\d+)", self.path)
            size = int(self.headers.get("Content-Length") or 0)
            if not 0 < size < 2_000_000:
                self.close_connection = True
                return self.js(413, {"hata": "kayıt boyutu hatalı"})
            body = self.rfile.read(size)  # reddedilse de okunur; yoksa Windows bağlantıyı sıfırlar
            if not self.local() or not (self.headers.get("Content-Type") or "").startswith("application/json"):
                return self.js(403, {"hata": "yalnız bu bilgisayardan kaydedilir"})
            if not m or m[1] not in store.units:
                return self.js(404, {"hata": "bulunamadı"})
            try:
                d = json.loads(body)
                self.js(200, store.save(m[1], d["spans"], d["durum"], d["saniye"], d["not"], d["surum"]))
            except RuntimeError as e:
                self.js(409, {"hata": str(e)})
            except (ValueError, KeyError, TypeError, OSError) as e:
                self.js(400, {"hata": f"Kaydedilemedi: {e}"})

    return Handler


def load_store(kisi: str, gorev: str, out: Path) -> Store:
    corpus_f = PROCESSED / "corpus.jsonl"
    if not corpus_f.exists():
        raise SystemExit("corpus.jsonl yok; önce: python run_data_pipeline.py --from download")
    with corpus_f.open(encoding="utf-8") as f:
        corpus = {r["id"]: r for r in map(json.loads, filter(str.strip, f))}
    manifest = json.loads(latest(SPLITS, "inception_manifest_*.json").read_text(encoding="utf-8"))
    with (ROOT / "data/annotation/assignments.csv").open(encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f))
    # Alıştırma ve ölçümü herkes yapar; diğer görevlerde yalnız kişiye atanan KT'ler gelir
    mine = [r for r in rows if r["gorev"] == gorev
            and (gorev in ("alistirma", "olcum") or kisi in (r["etiketleyici1"], r["etiketleyici2"]))]
    if not mine:
        raise SystemExit(f"{kisi} için '{gorev}' görevinde KT yok (data/annotation/assignments.csv)")
    missing = [u for r in mine for u in manifest[r["kt_id"]] if u not in corpus]
    if missing:
        raise SystemExit(f"{len(missing)} birim korpusta yok (ör. {missing[0]}); "
                         "python run_data_pipeline.py --from extract çalıştır")
    units = {r["kt_id"]: [(u, corpus[u]["section"], corpus[u]["tokens"]) for u in manifest[r["kt_id"]]] for r in mine}
    return Store(out / kisi, units, {r["kt_id"]: r["ilac"] for r in mine}, load_skip())


class Server(ThreadingHTTPServer):
    allow_reuse_address = os.name != "nt"  # Windows'ta True, iki sunucunun aynı portu paylaşmasına izin verir


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--kisi", required=True, choices=["A", "B", "C"])
    ap.add_argument("--gorev", default="alistirma", choices=["alistirma", "olcum", "test", "havuz"])
    ap.add_argument("--port", type=int, default=8770)
    ap.add_argument("--cikti", type=Path, default=DEFAULT_EXPORTS)
    ap.add_argument("--ozet", action="store_true", help="ilerlemeyi yazıp çıkar")
    ap.add_argument("--acma", action="store_true", help="tarayıcıyı kendiliğinden açma")
    a = ap.parse_args()
    store = load_store(a.kisi, a.gorev, a.cikti)
    rows = store.listing()
    done = [r for r in rows if r["durum"] == "bitti"]
    print(f"{a.kisi} · {a.gorev}: {len(done)}/{len(rows)} KT bitti")
    if a.ozet:
        for r in rows:
            print(f"  {r['kt']}  {r['durum']:8} {r['saniye'] / 60:5.1f} dk  {r['ilac'][:50]}")
        if done:
            avg = sum(r["saniye"] for r in done) / len(done) / 60
            print(f"KT başına ortalama {avg:.1f} dk; kalan {len(rows) - len(done)} KT ≈ {avg * (len(rows) - len(done)) / 60:.1f} saat")
        return
    try:
        srv = Server(("127.0.0.1", a.port), make_handler(store, f"{a.kisi} · {a.gorev}"))
    except OSError:
        raise SystemExit(f"{a.port} portu dolu. Sayfa zaten açık olabilir; değilse --port 8771 dene.")
    url = f"http://localhost:{a.port}/"
    print(f"Sayfa: {url}\nKayıt: {store.folder}\nKapatmak için Ctrl+C", flush=True)
    if not a.acma:
        webbrowser.open(url)
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        print("kapatıldı")


if __name__ == "__main__":
    main()
