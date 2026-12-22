# Ortak çalışma ve PR planı

Tarih: 2026-12-22 · Bu dosya güncel sıradır. Etiketleme kuralları [etiketleme planında](etiketleme_plani.md),
etiket tanımları [kılavuzda](../guidelines/kilavuz.md).

KaniCan ve Barış Ercan şu an çalışamıyor. İşi **Barış** ile yapay zekâ asistanı **Koç** (Claude) yürütür; diğer iki
kişi KT aşamasına sonradan katılır (bölüm 3). Hiçbir adım onları beklemez.

## 1. Değişmeyen kurallar

1. **Test setinin 52 KT'si yalnız insan eliyle etiketlenir.** Koç bu KT'lere etiket önermez, "bu hangi etiket?"
   sorusuna cevap vermez; yalnız biçim hatası ve kendi içinde tutarsızlık listeler. Kararı insan verir.
2. **Koç yalnız havuza ön etiket koyar.** Barış, Koç'un ön etiketlerini test seti bitmeden görmez.
3. **Her KT'nin kaynağı kayıtlıdır:** `elle`, `denetlenmis` (ön etiket + insan denetimi) ya da `model`. Makalede yazılır.
4. **Ana deneyler yalnız `elle` ve `denetlenmis` KT'lerle yapılır.** `model` KT'leri ayrı bir deneydir.
5. Ön etiketi üreten model karşılaştırılan modeller arasında yer almaz; adı ve sürümü `DECISIONS.md`'ye yazılır.
6. Metin içeren dosya repoya girmez. Bir PR tek konudur ve testsiz kod girmez. Koç PR'ı açar, **Barış birleştirme
   kararını verir**.

## 2. Sıra

"İş" satırları PR değildir. Her satır, "Bekler" sütunundaki bitmeden başlamaz.

### Aşama 0 · Temizlik

| # | PR | Kim | İçerik | Durum |
| --- | --- | --- | --- | --- |
| 0a | #29, #19, #27 (KaniCan) | Koç inceledi | CoNLL ayracı; kirlenme listesi; INCEpTION kurulum notu | İncelendi, engel yok |
| 0b | #30, #31 | Koç | XLM-R sonuçları; elle etiketleme rehberi ve zip betiği | Açık |
| 0c | #20 (KaniCan) | KaniCan | Etiketler model üretimi olduğu için kullanılmaz; sahibi kapatır | Açık |

### Aşama 1 · Etiketlemeye hazırlık

| # | Branch | Koç | Barış | Bekler | Bitti sayılır |
| --- | --- | --- | --- | --- | --- |
| 1 | `c/pr-plani` | Bu dosya | Okur, onaylar | — | main'de |
| 2 | `c/atama-v2` | 10 alıştırma KT'sini sabit tohumla seçer (eski pilot ve kılavuz örneği olan 30 KT hariç); atama tablosunu yeniler | Onaylar | 1 | 165 KT'nin her birinin etiketleyicisi ve kaynağı belli |
| 3 | `c/etiketleme-sayfasi` | Bilgisayarda çalışan etiketleme sayfası: seç, 1–8 ile tür ver, süreyi ölç, otomatik kaydet; çıktı uyum betiğiyle aynı biçimde | 1 KT ile dener | 0a, 2 | Kaydet, kapat, aç: etiketler yerinde; dosya `import_annotations.py`'den geçiyor |
| 4 | `c/kilavuz-v0.2` | Çelişkileri ve açık soruları (parantez kuralı vb.) seçenekleriyle listeler, kararları işler | Her soruya karar verir | 1 | Kılavuzda çelişen kural yok |

### Aşama 2 · Alıştırma

| # | Branch | Koç | Barış | Bekler | Bitti sayılır |
| --- | --- | --- | --- | --- | --- |
| 5 | İş: 10 alıştırma KT'si | Etiketlere bakmaz; aynı KT'leri ayrıca kendisi etiketler | Elle etiketler; ilk 2 KT'den sonra süreye bakılır | 3, 4 | 10 KT bitti, süre belli |
| 6 | `c/kilavuz-v1` | Takılınan yerlerden kural taslağı | Karar verir, kılavuzu dondurur | 5 | v1 main'de |

### Aşama 3 · Test seti

| # | Branch | Koç | Barış | Bekler | Bitti sayılır |
| --- | --- | --- | --- | --- | --- |
| 7 | İş: 52 test KT'si | Her 10 KT'de biçim kontrolü | Elle etiketler | 6 | 52 KT bitti |
| 8 | `c/test-kalite` | Tutarlılık taraması; tür sayıları raporu (metinsiz) | Tutarsızlıkları kendisi çözer | 7 | Açık tutarsızlık yok; rapor main'de |
| 9 | İş: tekrar etiketleme | Eski ve yeni etiketin F1'ini hesaplar | En az iki hafta sonra 10 test KT'sini eskisine bakmadan yeniden etiketler | 7 | Kendi tutarlılığı raporda |

### Aşama 4 · Havuz

| # | Branch | Koç | Barış | Bekler | Bitti sayılır |
| --- | --- | --- | --- | --- | --- |
| 10 | `c/on-etiket` | Alıştırma KT'lerinde kendi etiketlerini Barış'ınkiyle karşılaştırır; F1 ≥ 0,80 ise kalan 103 KT'yi ön etiketler | Sonuca bakıp devam kararı verir | 7 | Karşılaştırma raporu main'de |
| 11 | İş: 40 havuz KT'si | Ön etiketleri sayfaya yükler, düzeltme oranını ölçer | Her parçayı okuyup düzeltir | 10 | 40 KT `denetlenmis` |
| 12 | `c/veri-v1` | Veriyi birleştirir, kaynağı işler, `data-v1.0` etiketini hazırlar | Dondurma kararını verir | 8, 11 | Sayılar veri kartında |

F1 0,80'in altındaysa ön etiket kullanılmaz: 40 KT elle etiketlenir, `model` KT'leri deneyden çıkar.

### Aşama 5 · Deneyler

| # | Branch | Koç | Barış | Bekler | Bitti sayılır |
| --- | --- | --- | --- | --- | --- |
| 13 | `c/kshot-prosp` | 50 insan kontrollü KT'den K alt kümeleri; yetmeyen K'ları raporlar | Eksik tür varsa ek denetim ya da K'yı düşürme kararı | 12 | Alt kümeler ve doğrulama tablosu |
| 14 | `c/prosp-matris` | BERTurk, XLM-R, GLiNER, LLM, sözlük; ayrıca `model` KT'leri ekli eğitim | Bilgisayarı açık bırakır, sonuçları yorumlar | 13 | Sonuç tablosu ve öğrenme eğrisi |
| 15 | `c/anlamlilik` | Eşleştirilmiş bootstrap, Holm düzeltmesi | Yorumlar | 14 | Farklar güven aralığıyla |
| 16 | `c/hata-analizi` | Hataları örnekler ve gruplar | Her aileden 100 hatanın türünü onaylar | 14 | Kategori tablosu |

### Aşama 6 · Yayın

| # | Branch | Koç | Barış | Bekler | Bitti sayılır |
| --- | --- | --- | --- | --- | --- |
| 17 | `c/yayin-v1` | Veri kartı, lisans dosyası, metin ve anahtar taraması | TİTCK sorusunu gönderir, yayına onay verir | 12 | Yayın biçimi karara bağlı |
| 18 | `c/makale` | Taslak, tablo ve şekiller | Yazar, doğrular; yapay zekâ kullanımını beyan eder | 15, 16 | Taslak tam |

### Paralel · Etiketlemeyi beklemez

| # | Branch | Koç | Barış |
| --- | --- | --- | --- |
| P1 | `c/llm-acik` | Açık Türkçe LLM adaylarını TLNER eğitim cümlelerinde karşılaştırır, seçileni testte koşar | Model indirmeye onay verir, diskte yer açar |
| P2 | `c/gliner-ft` | GLiNER ince ayarı, K = 5–50 × 5 tohum | — |
| P3 | `c/tlner-anlamlilik` | TLNER karşılaştırmalarının testleri | — |

## 3. Arkadaşlar katılınca

Her katılan şu sırayla ilerler; önceki adım bitmeden sonrakine geçmez.

| Adım | İş | Neden |
| --- | --- | --- |
| K1 | Kılavuz v1'i okur; 10 alıştırma KT'sini başkasının etiketini görmeden etiketler | Barış'la F1 ≥ 0,80 ise devam eder; değilse farklar konuşulur |
| K2 | **Test setinin çift etiketi:** `assignments.csv`'deki 29 KT'yi paylaşırlar (tek kişi katılırsa 15'iyle başlar) | İnsanlar arası uyum; makalenin en önemli eksiğini kapatır |
| K3 | Farkları, o KT'yi etiketlemeyen kişi çözer; yoksa iki etiketleyici konuşarak çözer | Tarafsız hakem |
| K4 | Kalan 63 `model` KT'sini denetlerler | İnsan kontrollü eğitim verisi büyür |

Katılım geç olursa K2 yine yapılır; K4 yerine `data-v1.1` çıkar. İlgili PR'lar: `c/uyum-v1` (K2–K3), `c/veri-v1.1` (K4).

## 4. Zayıf yanlar (makalede yazılacak)

- Test etiketleri K2 yapılana kadar tek kişinin kararıdır; tekrar etiketleme (9) insanlar arası uyumun yerini tutmaz.
- `denetlenmis` KT'lerde insan ön etikete yaslanmış olabilir. Düzeltme oranı bunun göstergesi olarak raporlanır.
- 50 KT, seyrek türlerde K = 50 ve 100 için yetmeyebilir.
