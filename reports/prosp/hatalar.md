# PROSP: hata türleri

Koşu başına ortalama sayı (tohumlar üzerinden). Testte 930 varlık var. Üretim: `src/eval/error_analysis.py`.

| Model | K | dogru | sinir | tur | sinir+tur | kacirma | fazladan | En sık tür karışması |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| bert-base-turkish-cased | 1 | 228 | 149 | 74 | 69 | 411 | 213 | ETKIN_MADDE → YARDIMCI_MADDE (15); ETKIN_MADDE → ILAC (12) |
| bert-base-turkish-cased | 5 | 360 | 218 | 84 | 74 | 195 | 362 | YAN_ETKI → HASTALIK (20); HASTALIK → YAN_ETKI (17) |
| bert-base-turkish-cased | 10 | 478 | 192 | 78 | 61 | 122 | 409 | HASTALIK → YAN_ETKI (21); YAN_ETKI → HASTALIK (20) |
| bert-base-turkish-cased | 20 | 557 | 183 | 76 | 45 | 69 | 371 | YAN_ETKI → HASTALIK (27); HASTALIK → YAN_ETKI (22) |
| bert-base-turkish-cased | insan | 576 | 180 | 72 | 26 | 76 | 216 | HASTALIK → YAN_ETKI (30); YAN_ETKI → HASTALIK (18) |
| bert-base-turkish-cased | full | 718 | 103 | 35 | 15 | 58 | 104 | HASTALIK → YAN_ETKI (17); ETKIN_MADDE → YARDIMCI_MADDE (5) |
| dictionary | 0 | 210 | 64 | 3 | 14 | 639 | 2 | YARDIMCI_MADDE → ETKIN_MADDE (3) |
| gliner_multi-v2.1-en | 0 | 364 | 54 | 114 | 8 | 390 | 76 | YAN_ETKI → HASTALIK (73); ETKIN_MADDE → ILAC (15) |
| gliner_multi-v2.1-tr | 0 | 354 | 34 | 111 | 3 | 428 | 67 | YAN_ETKI → HASTALIK (67); ETKIN_MADDE → ILAC (18) |
| xlm-roberta-base | 1 | 248 | 161 | 89 | 102 | 330 | 344 | ETKIN_MADDE → ILAC (14); ETKIN_MADDE → YARDIMCI_MADDE (11) |
| xlm-roberta-base | 5 | 402 | 227 | 108 | 96 | 97 | 539 | HASTALIK → YAN_ETKI (29); YAN_ETKI → HASTALIK (22) |
| xlm-roberta-base | 10 | 503 | 177 | 99 | 82 | 69 | 534 | YAN_ETKI → HASTALIK (28); HASTALIK → YAN_ETKI (27) |
| xlm-roberta-base | 20 | 540 | 162 | 105 | 61 | 63 | 462 | YAN_ETKI → HASTALIK (38); HASTALIK → YAN_ETKI (28) |
| xlm-roberta-base | insan | 414 | 168 | 99 | 60 | 189 | 227 | HASTALIK → YAN_ETKI (29); YAN_ETKI → HASTALIK (17) |
| xlm-roberta-base | full | 701 | 100 | 41 | 17 | 72 | 111 | HASTALIK → YAN_ETKI (17); YAN_ETKI → HASTALIK (8) |
