# B pilot etiketleri — 20 KT / 360 birim (v2 manifest)

Tek etiketleyici (B) tarafından `data/annotation/pilot_v1.txt`'deki 20 prospektüsün
tamamı etiketlendi. Etiketler metin içerdiği için depoya girmez; çalışma çıktıları:

- `data/annotation/exports/b_pilot/<KT>.conll` — INCEpTION dışa aktarım biçiminde,
  blok sırası `inception_manifest_v2.json` ile birebir (360 blok).
- `data/interim/b_pilot_spans.py` — span düzeyinde kaynak etiketler (denetim için).
- `data/interim/b_pilot_annotated.jsonl` — `{id, tokens, tags}` biçiminde,
  `consistency.py` girdisi olarak kullanıldı.

`agreement.py` çalıştırılabilir hâle geldiğinde B tarafı hazır; A'nın aynı 20 KT
üzerindeki bağımsız etiketleri bekleniyor.

## Hacim

360 birim, 1102 varlık öbeği:

| Tür | Öbek | Token |
| --- | ---: | ---: |
| YAN_ETKI | 354 | 708 |
| HASTALIK | 306 | 612 |
| ILAC | 203 | 406 |
| DOZ | 88 | 176 |
| SIKLIK_SURE | 52 | 104 |
| ETKIN_MADDE | 48 | 96 |
| FORM | 31 | 62 |
| YOL | 20 | 40 |

Her KT 18 birim; KT başına öbek sayısı 29–101 arası (KT0137 en yoğun — inhale
kapsül talimatı). YAN_ETKI ve HASTALIK birlikte token'ların ~%66'sı — beklenen
dengesizlik, KT metinleri ağırlıkla uyarı ve yan etki bölümleri içeriyor.

## Kendi tutarlılık taraması (consistency.py)

İlk taramada 16 tutarsız yüzey çıktı; 13'ü etiket hatası/düzeltme gerektiren
uyuşmazlıktı ve düzeltildi (kaçan ilaç adı anımları, "alerjiniz"/"hamile"
durumları, parantez içi açıklamaların YAN_ETKI sayılması, FORM eksikleri).
Kalan 4 yüzey **bağlama bağlı** ve kılavuz kuralıyla uyumlu:

- `ağrı` — "ağrı kesici" (ilaç sınıfı betimlemesi) `O`; ağrı şikâyeti/yan etkisi
  olarak geçtiği yerde `HASTALIK`/`YAN_ETKI`.
- `kanama`, `kalp yetmezliği`, `glokom` — endikasyon/uyarı bağlamında `HASTALIK`,
  yan etki listesinde `YAN_ETKI`. Aynı yüzeyin iki türü de alması hata değil,
  bağlam kuralının çalıştığını gösteriyor.

Kılavuz v1'e not: "ilaç sınıfı işlev bildiren kullanımlar" (ağrı kesici, ateş
düşürücü, idrar söktürücü) `O` sayılmalı; bunlar varlık değil sınıf betimlemesi.

## Altyapı notları (A'ya)

1. `data/annotation/inception_import/pool/*.conll` dosyaları v2 manifest ile
   uyumsuz: KT0017 ve KT0030'da 17 blok var, manifest 18 birim bekliyor
   (`KT0017-s4-df1fdaab`, `KT0030-s4-23d7d7ea` yerel korpusta yok — pdftotext
   sürüm farkı, daha önce bildirilen 57 kimlik uyuşmazlığının parçası).
   `agreement.py` bu iki KT'de "blok sayısı uyuşmuyor" hatası verir.
   B tarafı export'u manifest sırasında 18 blok üretildi; eksik iki birim aynı
   metindeki ikiz birimden (`-8343bd11`, `-45c1faee`) etiketlendi.
2. `KT0136-s3-c7b51048` bozuk metin hâlâ corpus'ta (daha önce bildirildi).

## Sıradaki adımlar

- A aynı 20 KT'yi bağımsız etiketleyince `agreement.py --a <A export> --b
  data/annotation/exports/b_pilot` → genel ve tür bazlı F1 → `b/kilavuz-v1`.
- F1 düşükse uyuşmazlıklar `disagreements.csv`'den okunur, hakem (rotasyona
  göre C) karar verir, kılavuz v1'e işlenir.
