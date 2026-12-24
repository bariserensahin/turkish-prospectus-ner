# Ortak çalışma ve PR planı

Tarih: 2026-12-23 (v3) · Bu dosya güncel sıradır. Nasıl etiketlenir: [rehber](etiketleme_rehberi.md) ·
hangi etiket: [kılavuz](../guidelines/kilavuz.md).

## 1. İş bölümü

| Kişi | Etiketleme | Diğer |
| --- | --- | --- |
| **Barış Ercan (A)** | 15 test; 37 havuz KT'sinin taslağına baktı | — |
| **KaniCan (B)** | 15 test (A'nınkilerin ikinci etiketi) | — |
| **Barış (C)** | 15 test | PR kararları; deneyler, makale |
| **Koç** (yapay zekâ asistanı) | 37 havuz KT'sini ön etiketler; testte ilk etiketler bitince olası atlamaları işaretler | Kod, biçim kontrolü, uyum ölçümü, deneyler, taslaklar |

Durum: 165 KT'nin 13'ü alıştırma ve ölçümde, 30'u testte, 37'si havuzda bitti; veri sürümü `v1` ([sayılar](../data/splits/data_v1.json)); 85'i yedekte
(22 `test_yedek`, 63 `havuz_yedek`). Yedek test KT'leri eğitimde kullanılmaz.

**v3'te ne değişti (Barış, 2026-12-23):** 0,80 eşiğine takılıp ilerleyemediğimiz için eşik kalktı, test küçüldü,
havuz yapay zekâ ön etiketine geçti. Uyum kaç çıkarsa çıksın yazılır.

## 2. Değişmeyen kurallar

1. **Test KT'lerini önce insan etiketler.** Etiketlerken yapay zekâya "bu hangi etiket?" diye sorulmaz.
2. **Atlama kontrolü ancak ilk etiketler bittikten sonra yapılır.** Önce ilk sürüm yedeklenir ve uyum onunla ölçülür.
   Sonra Koç olası atlamaları işaretler; ekleyip eklememeye etiketleyen kişi karar verir. Eklenen etiketler sayılır.
   İstisna: C'nin 15 KT'sinde kararları, A–B KT'lerinde hakemliği Barış'ın isteğiyle Koç yaptı (2026-12-24, `DECISIONS.md`).
3. Aynı KT'yi etiketleyen iki kişi, o KT bitmeden birbirinin etiketine bakmaz.
4. Her KT'nin kaynağı `assignments.csv`'de kayıtlıdır (`elle`; `elle_yz` = elle etiketlendi, sonra yapay zekâ insan onayı olmadan düzeltti; `denetlenmis` = yapay zekâ ön etiketi ya da düzeltmesi, insan denetimi; `model` = yapay zekâ taslağı, insan denetimi yok sayılır) ve makalede yazılır.
5. Metin içeren dosya repoya girmez; etiket klasörleri doğrudan Barış'a gönderilir.
6. Bir PR tek konudur, testsiz kod girmez. Koç PR'ı açar, **birleştirme kararını Barış verir**.

## 3. Sıra

"İş" satırları PR değildir. Her satır, "Bekler" sütunundaki bitmeden başlamaz.

### Aşama 1 · Hazırlık

| # | Branch | Kim | İçerik | Bekler | Bitti sayılır |
| --- | --- | --- | --- | --- | --- |
| 1 | `c/plan-v2` | Koç | Bu plan, yeni dağılım, rehber | — | main'de |
| 2 | `c/kilavuz-v1` | Koç yazar, Barış onaylar | Kılavuzu dondurur; örnekleri 20 karara göre tarar | 1 | Çelişen örnek yok |
| 3 | İş: alıştırma | A, B | 10 KT, kimsenin etiketine bakmadan | 2 | Bitti; fark listeleri okundu |
| 3b | `c/plan-v3` | Koç | Eşiksiz plan, 30 KT'lik test, yeni dağılım | 3 | main'de |

### Aşama 2 · Etiketleme

| # | Branch | Kim | İçerik | Bekler | Bitti sayılır |
| --- | --- | --- | --- | --- | --- |
| 4 | İş: test seti | A 15, C 15, B 15 (ikinci) | Koç biçimi kontrol eder | 3b | Bitti (2026-12-24), ilk sürüm yedekte |
| 5a | `c/uyum-v1` | Koç | A–B uyumu, 15 KT, ilk sürümle | 4 | Rapor main'de |
| 5b | İş: atlama kontrolü | Koç | C'nin 15'inde yapıldı, kararları Koç verdi; A–B KT'lerinde yapılmadı | 5a | Bitti (2026-12-24) |
| 5c | İş: hakemlik | Koç (Barış'ın isteğiyle) | A ile B'nin farkları | 5b | Bitti (2026-12-24) |
| 6a | `c/havuz-on-etiket` | Koç | 37 havuz KT'sine ön etiket; ön etiketi A'nın sayfasına yükleyen betik | 3b | A sayfada görüyor |
| 6b | İş: havuz | A | Ön etiketi baştan sona okuyup düzeltir | A'nın 4'ü, 6a | Bitti (2026-12-24): KT başına ort. 28 sn; değişiklikler kullanılmadı, taslak `model` olarak girdi |
| 7 | İş: tekrar | C | En az iki hafta sonra 15 KT'sinden 10'unu yeniden etiketler | 4 | Kendi tutarlılığı raporda |
| 8 | `c/veri-v1` | Koç hazırlar, Barış onaylar | Tutarlılık taraması, birleştirme, `data-v1.0` | 5c, 6b | Sayılar veri kartında |

### Aşama 3 · Deneyler

| # | Branch | Koç | Barış | Bekler | Bitti sayılır |
| --- | --- | --- | --- | --- | --- |
| 9 | `c/kshot-prosp` | 49 havuz KT'sinden (13 `denetlenmis`, 36 `model`) K alt kümeleri; yetmeyen K'ları raporlar | K = 1, 5, 10, 20 ve tam havuz | 8 | Alt kümeler `experiments/splits/prosp_*` |
| 10 | `c/prosp-encoder` (LLM ayrı: P1) | BERTurk, XLM-R, GLiNER, sözlük; 11 ve 12'nin betikleri ile tabloları da bu PR'da | Bilgisayarı açık bırakır, sonuçları yorumlar | 9 | Sonuç tablosu ve öğrenme eğrisi |
| 11 | `c/anlamlilik` | Eşleştirilmiş bootstrap, Holm düzeltmesi | Yorumlar | 10 | Farklar güven aralığıyla |
| 12 | `c/hata-analizi` | Hataları örnekler ve gruplar | Her aileden 100 hatanın türünü onaylar | 10 | Kategori tablosu |

### Aşama 4 · Yayın

| # | Branch | Koç | Barış | Bekler | Bitti sayılır |
| --- | --- | --- | --- | --- | --- |
| 13 | `c/yayin-v1` | Veri kartı, lisans dosyası, metin ve anahtar taraması | TİTCK sorusunu gönderir, yayına onay verir | 8 | Yayın biçimi karara bağlı |
| 14 | `c/makale` | Taslak, tablo ve şekiller | Yazar, doğrular; yapay zekâ kullanımını beyan eder | 11, 12 | Taslak tam |

### Paralel · Etiketlemeyi beklemez

| # | Branch | Koç | Barış |
| --- | --- | --- | --- |
| P1 | `c/llm-acik` | Açık LLM adaylarını havuz cümlelerinde karşılaştırır, seçileni testte koşar | Model indirmeye onay verir, diskte yer açar |
| P2 | `c/gliner-ft` | GLiNER ince ayarı, K = 5–50 × 5 tohum | — |
| P3 | `c/prosp-encoder` içinde | TLNER karşılaştırmalarının testleri | — |

## 4. Zayıf yanlar (makalede yazılacak)

- Test 52 yerine 30 KT'dir; güven aralıkları kabaca %30 genişler (√(52/30) ≈ 1,32).
- C'nin 15 test KT'si tek kişinin etiketidir; uyum A ile B'nin 15'inden tahmin edilir. Bu etiketlerde Claude 108
  değişiklik yaptı (453 → 504 varlık) ve bunları insan denetlemedi. Test sonuçları ilk sürümle de verilir.
- A–B farklarında hakem Claude'dur; ortak 292 etikete dokunmadı, 17 yeni etiket ekledi. **Test setinde son karar hiçbir KT'de
  insanda değildir**; bu, veri kartında ve makalede açıkça yazılır.
- 0,80 hedefi tutmadı, bu yüzden geçme ölçütü olmaktan çıktı. A'nın 3 KT'lik kör ölçümü 0,75 (%95 GA 0,59–0,81);
  B'ninki 0,70. Testte ölçülen A–B uyumu **0,69** (%95 GA 0,63–0,75; `ILAC` dışında 0,58): [rapor](../reports/uyum_v1.md).
- Havuzdaki 49 KT'nin **36'sı Claude'un taslağıdır ve insan denetiminden geçmiş sayılmaz** (varlıkların %74'ü); 13'ü `denetlenmis`.
  Sonuçlar "az sayıda elle etiketli örnek" diye sunulmaz; "çoğu yapay zekâ etiketli eğitim örneği" denir.
- Testin son kararları da Claude'undur. Eğitim ve test aynı modelin alışkanlıklarını taşıdığı için F1 olduğundan yüksek
  çıkabilir. Bunu görmek için sonuçlar kişilerin ilk sürümleriyle de verilir (`data/annotated/test_ilk_{A,B}.jsonl`).
- Testteki atlama kontrolü, son etiketleri Claude'un önerilerine bir miktar yaklaştırabilir. Eklenen etiket sayısı
  ve ilk sürümdeki sonuçlar da verilir. Claude karşılaştırılan modeller arasında yer almaz.
- İlk ölçümde Barış ile Koç'un uyumu 0,73'tü (3 KT). Bu insanlar arası uyum değildir; asıl sayı 5. adımdan gelir.
- 10 alıştırma KT'si `denetlenmis`: insan ön etikete yaslanmış olabilir. 3 `olcum` KT'sini Barış elle etiketledi, sonra
  Koç'un kılavuza göre listelediği hatalar Barış'ın onayıyla düzeltildi; onlar da `denetlenmis`.
- Alıştırma (2026-12-23, Barış'a göre katı F1): A 0,75, B 0,68 (B'nin ikinci sürümü; ilk sürümü 0,55). Ölçüm yalnız
  3 KT olduğu için geniş belirsizlik taşır.
- Havuzda `YOL` 41, `SIKLIK_SURE` 42 varlık var: K = 50 bu iki türde, K = 100 ayrıca `FORM` (76) ve `ETKIN_MADDE`'de (96)
  dolmaz. Bu yüzden prospektüste K = 1, 5, 10, 20 ve tam havuz kullanılır; TLNER ile karşılaştırma bu K'larda yapılır.
- K kümelerinde insan denetimli cümlelerin payı küçük K'da tohuma göre çok değişir (K = 1'de %0–33, K = 20'de %21–30).
