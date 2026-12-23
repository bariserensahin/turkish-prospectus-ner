# Ortak çalışma ve PR planı

Tarih: 2026-12-22 (v2) · Bu dosya güncel sıradır. Nasıl etiketlenir: [rehber](etiketleme_rehberi.md) ·
hangi etiket: [kılavuz](../guidelines/kilavuz.md).

## 1. İş bölümü

| Kişi | Etiketleme | Diğer |
| --- | --- | --- |
| **Barış Ercan (A)** | 10 alıştırma, 37 test, 37 havuz | 15 KT'de hakem |
| **KaniCan (B)** | 10 alıştırma, 29 test (ikinci etiket) | — |
| **Barış (C)** | 15 test (alıştırma ve ilk ölçüm bitti) | 14 KT'de hakem; PR kararları; deneyler, makale |
| **Koç** (yapay zekâ asistanı) | Test ve havuza etiket önermez | Kod, biçim kontrolü, uyum ölçümü, deneyler, taslaklar |

Durum: 165 KT'nin 13'ü bitti, 89'u etiketlenecek, 63'ü yedekte (`havuz_yedek`).

## 2. Değişmeyen kurallar

1. **Test ve havuz KT'leri insan eliyle etiketlenir.** Yapay zekâya "bu hangi etiket?" diye sorulmaz. Koç yalnız
   biçim hatası ve kendi içinde tutarsızlık listeler.
2. A ve B, alıştırmada ya da ardından 3 `olcum` KT'sinde F1 ≥ 0,80 olmadan asıl KT'lere başlamaz.
3. Aynı KT'yi etiketleyen iki kişi, o KT bitmeden birbirinin etiketine bakmaz.
4. Her KT'nin kaynağı `assignments.csv`'de kayıtlıdır (`elle`, `denetlenmis`) ve makalede yazılır.
5. Metin içeren dosya repoya girmez; etiket klasörleri doğrudan Barış'a gönderilir.
6. Bir PR tek konudur, testsiz kod girmez. Koç PR'ı açar, **birleştirme kararını Barış verir**.

## 3. Sıra

"İş" satırları PR değildir. Her satır, "Bekler" sütunundaki bitmeden başlamaz.

### Aşama 1 · Hazırlık

| # | Branch | Kim | İçerik | Bekler | Bitti sayılır |
| --- | --- | --- | --- | --- | --- |
| 1 | `c/plan-v2` | Koç | Bu plan, yeni dağılım, rehber | — | main'de |
| 2 | `c/kilavuz-v1` | Koç yazar, Barış onaylar | Kılavuzu dondurur; örnekleri 20 karara göre tarar | 1 | Çelişen örnek yok |
| 3 | İş: alıştırma | A, B | 10 KT, kimsenin etiketine bakmadan | 2 | İkisi de F1 ≥ 0,80 |

### Aşama 2 · Etiketleme

| # | Branch | Kim | İçerik | Bekler | Bitti sayılır |
| --- | --- | --- | --- | --- | --- |
| 4 | İş: test seti | A 37, C 15, B 29 (ikinci) | Her 10 KT'de Koç biçimi kontrol eder. C, 2 bitince başlar | 3 | 52 KT bitti |
| 5 | `c/uyum-v1` | Koç ölçer; hakem A ve C | 29 KT'de uyum; farkları hakem çözer | 4 | Rapor main'de, açık fark yok |
| 6 | İş: havuz | A 37 | Elle | 4 | 37 KT bitti |
| 7 | İş: tekrar | C | En az iki hafta sonra 15 KT'sinden 10'unu yeniden etiketler | 4 | Kendi tutarlılığı raporda |
| 8 | `c/veri-v1` | Koç hazırlar, Barış onaylar | Tutarlılık taraması, birleştirme, `data-v1.0` | 5, 6 | Sayılar veri kartında |

### Aşama 3 · Deneyler

| # | Branch | Koç | Barış | Bekler | Bitti sayılır |
| --- | --- | --- | --- | --- | --- |
| 9 | `c/kshot-prosp` | 50 insan kontrollü KT'den K alt kümeleri; yetmeyen K'ları raporlar | Eksik tür varsa ek etiketleme ya da K'yı düşürme kararı | 8 | Alt kümeler ve doğrulama tablosu |
| 10 | `c/prosp-matris` | BERTurk, XLM-R, GLiNER, LLM, sözlük | Bilgisayarı açık bırakır, sonuçları yorumlar | 9 | Sonuç tablosu ve öğrenme eğrisi |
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
| P1 | `c/llm-acik` | Açık Türkçe LLM adaylarını TLNER eğitim cümlelerinde karşılaştırır, seçileni testte koşar | Model indirmeye onay verir, diskte yer açar |
| P2 | `c/gliner-ft` | GLiNER ince ayarı, K = 5–50 × 5 tohum | — |
| P3 | `c/tlner-anlamlilik` | TLNER karşılaştırmalarının testleri | — |

## 4. Zayıf yanlar (makalede yazılacak)

- 23 test KT'si tek kişinin (A) kararıdır; uyum diğer 29'undan tahmin edilir.
- İlk ölçümde Barış ile Koç'un uyumu 0,73'tü (3 KT). Bu insanlar arası uyum değildir; asıl sayı 5. adımdan gelir.
- 10 alıştırma KT'si `denetlenmis`: insan ön etikete yaslanmış olabilir. 3 `olcum` KT'sini Barış elle etiketledi, sonra
  Koç'un kılavuza göre listelediği hatalar Barış'ın onayıyla düzeltildi; onlar da `denetlenmis`.
- Alıştırma (2026-12-23, Barış'a göre katı F1): A 0,75, B 0,68 (B'nin ikinci sürümü; ilk sürümü 0,55). Ölçüm yalnız
  3 KT olduğu için geniş belirsizlik taşır.
- 50 KT, seyrek türlerde K = 50 ve 100 için yetmeyebilir. Gerekirse `havuz_yedek`'ten etiketlenir.
