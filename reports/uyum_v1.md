# A–B uyumu · test seti, ilk sürüm

Tarih: 2026-12-24 · Kılavuz v1.1 · Ölçen: `src/eval/agreement.py`

Barış Ercan (A) ile KaniCan (B) aynı 15 test KT'sini etiketledi. Ölçüm, atlama kontrolü ve hakemlikten **önceki**
ilk sürümle yapıldı; ilk sürüm yedeklendi. A 406, B 439 varlık etiketledi; 267 birimin 154'ünde etiketler aynı.

| Ölçü | Değer |
| --- | --- |
| Katı span F1 (sınır ve tür aynı) | **0,691** (%95 GA 0,628–0,752) |
| `ILAC` dışındaki türlerde katı F1 | 0,583 |
| Gevşek F1 (tür aynı, sınır örtüşüyor) | 0,776 |

- 194 farkın 127'si (%65) bir tarafın hiç etiketlemediği varlıktır: 80'ini A, 47'sini B etiketlememiş. "Etiketlememiş",
  o etiketin doğru olduğu anlamına gelmez; bazıları fazladan etikettir. Buna hakemlik karar verir.
- `ILAC` genel sayıyı yükseltir; türlere ayrı bakılmalıdır. `SIKLIK_SURE`, `TEDAVI` ve `YOL` uyumu 0,30'un altındadır.
  Bu türlerin sayısı az, güven aralıkları geniştir.
- Etiketleyicilerden birbirinin etiketine bakmamaları istendi; dosyalardan bunun ötesi doğrulanamaz. Geçmişte toplu ekleme yok.
- B'nin 3 `olcum` KT'sindeki etiketleri, C'nin düzeltilmiş etiketlerine göre katı F1 0,696'dır (yalnız 3 KT).

## Tür bazında F1

| Tür | F1 | %95 GA | A'daki varlık | B'deki varlık |
| --- | --- | --- | --- | --- |
| DOZ | 0.4615 | 0.276–0.632 | 25 | 14 |
| ETKIN_MADDE | 0.7556 | 0.560–0.968 | 23 | 22 |
| FORM | 0.4444 | 0.235–0.615 | 21 | 24 |
| HASTALIK | 0.5818 | 0.423–0.723 | 47 | 63 |
| ILAC | 0.9516 | 0.919–0.979 | 124 | 124 |
| SIKLIK_SURE | 0.1905 | 0.000–0.400 | 15 | 6 |
| TEDAVI | 0.2273 | 0.061–0.383 | 11 | 33 |
| YAN_ETKI | 0.7944 | 0.710–0.868 | 115 | 99 |
| YARDIMCI_MADDE | 0.5000 | 0.000–0.714 | 8 | 20 |
| YOL | 0.2745 | 0.091–0.474 | 17 | 34 |

## Anlaşmazlık kategorileri (194)

| Kategori | Sayı | Oran |
| --- | --- | --- |
| kacirma | 127 | %65 |
| sinir | 33 | %17 |
| tur | 27 | %14 |
| sinir+tur | 7 | %4 |

## En sık 10 anlaşmazlık

| Kategori | A | B | Sayı |
| --- | --- | --- | --- |
| kacirma | - | TEDAVI | 21 |
| kacirma | DOZ | - | 15 |
| kacirma | - | YOL | 15 |
| tur | YAN_ETKI | HASTALIK | 14 |
| kacirma | - | HASTALIK | 10 |
| kacirma | SIKLIK_SURE | - | 10 |
| kacirma | - | YARDIMCI_MADDE | 10 |
| sinir | YOL | YOL | 9 |
| kacirma | HASTALIK | - | 9 |
| kacirma | - | FORM | 9 |
