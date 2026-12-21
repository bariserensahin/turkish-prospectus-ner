"""Ortak yardımcılar: yollar, Türkçe normalizasyon, tokenizasyon."""
from __future__ import annotations

import re
import unicodedata
from pathlib import Path

try:  # TİTCK sunucusu ara sertifikayı göndermiyor; işletim sisteminin sertifika deposunu kullan
    import truststore
    truststore.inject_into_ssl()
except ImportError:  # pragma: no cover
    pass

ROOT = Path(__file__).resolve().parents[2]
DATA = ROOT / "data"
CATALOG_DIR = DATA / "catalog"        # git dışı: TİTCK tam listeleri
SELECTION_DIR = DATA / "selection"    # git içi: seçilen ilaç listesi (yalnız metaveri)
RAW_KT = DATA / "raw" / "kt"          # git dışı: PDF'ler
TEXT_DIR = DATA / "interim" / "text"  # git dışı: PDF'ten çıkan metin
PROCESSED = DATA / "processed"        # git dışı: corpus.jsonl (metin içerir)
SPLITS = DATA / "splits"              # git içi: yalnız kimlik listeleri
EXTERNAL = DATA / "external"          # git dışı: TLNER kopyası
ANNOT_IN = DATA / "annotation" / "inception_import"  # git dışı

USER_AGENT = "Mozilla/5.0 (academic research; Turkish NER dataset project)"

_TR_UPPER = str.maketrans({"i": "\u0130", "\u0131": "I"})


def tr_upper(s: str) -> str:
    """Türkçe kurallara uygun büyük harf (i -> İ, ı -> I)."""
    return s.translate(_TR_UPPER).upper()


def norm_name(s: str) -> str:
    """Ürün ve etkin madde adlarını eşleştirmek için normalize eder."""
    s = unicodedata.normalize("NFC", str(s or ""))
    s = tr_upper(s)
    s = re.sub(r"\s+", " ", s).strip()
    return s


# Sayı (0,25 / 1.000), kelime, kesme işaretli ek ('ı, ’nın), tek karakter noktalama.
_TOKEN_RE = re.compile(r"\d+(?:[.,]\d+)+|\w+|['\u2019]\w+|[^\w\s]", re.UNICODE)


def tokenize(text: str) -> list[str]:
    """Boşluk + noktalama tokenizasyonu. Kesme işaretli ek ayrı token olur:
    "PLUS'ı" -> ["PLUS", "'ı"]. Kılavuza göre bu ek token her zaman O etiketi alır."""
    return _TOKEN_RE.findall(text)
