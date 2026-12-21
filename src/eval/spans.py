"""Model çıktılarını token düzeyinde BIO etiketlerine çevirme.

İki giriş türü var:
  * Karakter aralığı (GLiNER): metin = tokenların tek boşlukla birleşimi; aralık, kesiştiği tokenlara genişletilir.
  * Yüzey biçimi (LLM): modelin yazdığı varlık metni cümlede soldan sağa, çakışmasız aranır. Bulunamayan
    çıktı "uydurma" (unmatched) sayılır.
Çakışan aralıklarda önce gelen (GLiNER'de yüksek skorlu, LLM'de önce yazılan) korunur.
"""
from __future__ import annotations

import unicodedata


def join_tokens(tokens: list[str]) -> tuple[str, list[tuple[int, int]]]:
    offsets, pos = [], 0
    for t in tokens:
        offsets.append((pos, pos + len(t)))
        pos += len(t) + 1
    return " ".join(tokens), offsets


def spans_to_bio(n_tokens: int, token_spans: list[tuple[int, int, str]]) -> list[str]:
    """[(başlangıç_token, bitiş_token_dahil_değil, tür)] -> BIO. Çakışan sonraki aralıklar atlanır."""
    tags = ["O"] * n_tokens
    for s, e, typ in token_spans:
        if s >= e or any(t != "O" for t in tags[s:e]):
            continue
        tags[s] = f"B-{typ}"
        for i in range(s + 1, e):
            tags[i] = f"I-{typ}"
    return tags


def char_spans_to_bio(tokens: list[str], spans: list[dict]) -> tuple[list[str], dict]:
    """spans: [{"start", "end", "label", "score"?}] karakter aralıkları (join_tokens metnine göre).

    Dönüş: (BIO etiketleri, {"exact": tam hizalı aralık sayısı, "expanded": token sınırına genişletilen})
    """
    _, offs = join_tokens(tokens)
    stats = {"exact": 0, "expanded": 0}
    out = []
    for sp in sorted(spans, key=lambda x: -x.get("score", 0)):
        idx = [i for i, (a, b) in enumerate(offs) if a < sp["end"] and b > sp["start"]]
        if not idx:
            continue
        s, e = idx[0], idx[-1] + 1
        exact = offs[s][0] == sp["start"] and offs[e - 1][1] == sp["end"]
        stats["exact" if exact else "expanded"] += 1
        out.append((s, e, sp["label"]))
    return spans_to_bio(len(tokens), out), stats


def _norm(s: str) -> str:
    s = unicodedata.normalize("NFC", s).replace("\u2019", "'").replace("\u2018", "'")
    return s.casefold()


def surface_to_bio(tokens: list[str], entities: list[dict]) -> tuple[list[str], dict]:
    """entities: [{"metin", "tur"}]. Her metin, tokenlaştırılmış cümlede soldan sağa ve önceki eşleşmelerle
    çakışmadan aranır; boşluk farkları önemsizdir ("2015/85" ile "2015 / 85" eşleşir).

    Dönüş: (BIO etiketleri, {"matched": n, "unmatched": n})
    """
    norm_toks = [_norm(t) for t in tokens]
    used = [False] * len(tokens)
    out, stats = [], {"matched": 0, "unmatched": 0}
    for ent in entities:
        target = "".join(_norm(ent.get("metin", "")).split())
        found = None
        if target:
            for s in range(len(tokens)):
                acc = ""
                for e in range(s, len(tokens)):
                    acc += norm_toks[e]
                    if not target.startswith(acc):
                        break
                    if acc == target:
                        if not any(used[s:e + 1]):
                            found = (s, e + 1)
                        break
                if found:
                    break
        if found:
            for i in range(*found):
                used[i] = True
            out.append((found[0], found[1], ent["tur"]))
            stats["matched"] += 1
        else:
            stats["unmatched"] += 1
    return spans_to_bio(len(tokens), out), stats
