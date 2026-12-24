# Türkçe ilaç kullanma talimatlarında az veriyle varlık ismi tanıma

> **Taslak 2 (2026-12-24).** Bu metni yapay zekâ asistanı (Claude) yazdı. Yazarlar okuyup kendi cümleleriyle düzeltecek ve her
> kaynağı kendileri doğrulayacak. `[SONUÇ]` deneylerden gelecek; `[KARAR]` yazarların kararını bekliyor.
> Makale İngilizce yayımlanacak (Barış, 2026-12-24). İngilizce taslak: `draft_en.md`; bundan sonra o güncellenir.

## Özet

`[SONUÇ]` LLM koşuları bitince yazılacak.

## 1. Giriş

İlaç kullanma talimatları (KT), hastanın eline geçen ve yan etki, doz, kullanım sıklığı gibi güvenlik bilgisini taşıyan
metinlerdir. Bu bilginin otomatik çıkarılması ilaç güvenliği izlemi ve hasta bilgilendirme araçları için yararlıdır. İngilizce
ilaç etiketleri için etiketli veri setleri vardır [3]; Türkçe KT metni için açık bir varlık ismi tanıma (NER) veri seti
bulamadık.

Yeni bir alanda etiketleme pahalıdır. Bu yüzden asıl soru, modelin çok veriyle ne kadar iyi olduğu değil, **az örnekle nereye
kadar gidebildiğidir**. Bu çalışmada üç model ailesini aynı az örnekli protokolle karşılaştırıyoruz: ince ayarlı kodlayıcılar,
etiket adıyla sıfır örnekli çalışan GLiNER [5] ve örnekleri istemde gören büyük dil modelleri (LLM).

Araştırma soruları:

- **AS1.** Tür başına K örnekle hangi model ailesi en yüksek F1'i verir?
- **AS2.** İnce ayarlı kodlayıcı hangi K'dan sonra örneksiz ve istem tabanlı yöntemleri geçer?
- **AS3.** Bu eşik ilaç metninde ve hukuk metninde (TLNER [6]) aynı mıdır?
- **AS4.** Hangi varlık türleri az örnekle öğrenilir, hangileri zor kalır?

Katkılar:

1. Türkçe KT metni için 10 türlü bir NER veri seti ve etiketleme kılavuzu. Test metinlerini insanlar etiketledi, son kararları
   bir LLM verdi; eğitim havuzunun çoğunu LLM etiketledi. Kaynak her belge için ayrı kaydedildi (Bölüm 3.4).
2. Üç model ailesinin aynı sabit K alt kümeleriyle, iki alanda (ilaç, hukuk) karşılaştırılması.
3. Test etiketine LLM'in dokunmasının ölçülen başarıyı ne kadar değiştirdiğinin, insanların ilk etiketleriyle ayrıca ölçülmesi.

## 2. İlgili çalışmalar

**Türkçe tıbbi ve hukuki NER.** Türkçe radyoloji raporları için sentetik raporlardan oluşan bir NER çalışması [2] ve mamografi
raporlarından LLM ile varlık çıkarımı [10] vardır. Hukuk alanında TLNER [6] açık bir veri setidir ve burada ikinci alan
olarak kullanılır. İlaç talimatlarına odaklanan açık bir Türkçe veri seti bulamadık.

**İlaç etiketlerinden bilgi çıkarımı.** SPL-ADR-200db [3], ABD ilaç etiketlerinde yan etkileri işaretler. Etiket şemamız
n2c2 2018'in ilaç varlıklarından (ilaç, doz, sıklık, yol, form) uyarlandı; hasta diline göre yardımcı madde ve tedavi türleri
eklendi.

**Az örnekli NER.** Tür başına K örnek seçmek için Yang ve Katiyar'ın [4] açgözlü örneklemesini kullanıyoruz. Perez ve
arkadaşları [8] az örnekli çalışmalarda büyük doğrulama setiyle ayar yapmanın başarıyı olduğundan iyi gösterdiğini savunur; bu
yüzden doğrulama seti kullanmıyor ve ayarları deneyden önce sabitliyoruz. LLM ile kodlayıcı karşılaştırmalarında bulgular
çelişir [1, 9]; sonuç veri büyüklüğüne ve alana bağlı görünmektedir.

## 3. Veri seti

### 3.1 Derlem

Metinler Türkiye İlaç ve Tıbbi Cihaz Kurumu'nun (TİTCK) KÜB/KT listesindeki onaylı kullanma talimatlarıdır. Yalnız tek etkin
maddeli ürünler alındı, her etkin maddeden tek KT seçildi ve seçim 14 ATC ana grubuna dengeli dağıtıldı. Seçilen 170 KT'den metin
katmanı olmayan 5'i elendi. Kalan 165 KT'den 24.833 birim (cümle ya da madde işaretli öğe) ve 372.208 token çıktı. Aynı kalıp
cümle derlemde en çok 3 kez tutuldu.

KT'ler etkin madde düzeyinde bölündü: 52 test, 113 havuz. Böylece aynı etkin madde iki tarafta birden bulunmaz. Her KT'den bölüm
kotalarına göre 18 birim örneklendi. Bunlardan 30 test ve 50 havuz KT'si etiketleme için ayrıldı; metni bozuk olan bir havuz
KT'si çıkarıldı.

### 3.2 Etiket şeması

On tür vardır: `ILAC`, `ETKIN_MADDE`, `HASTALIK`, `YAN_ETKI`, `DOZ`, `SIKLIK_SURE`, `YOL`, `FORM`, `YARDIMCI_MADDE`,
`TEDAVI`. Aynı ifade bağlama göre `HASTALIK` ya da `YAN_ETKI` olabilir: "kalp krizi" tedavi bölümünde hastalık, yan etki
listesinde yan etkidir. Etiketler düz BIO (IOB2) biçimindedir; süreksiz varlıklar gösterilemez. Kesme işaretli ekler ayrı token'dır
ve varlığa girmez.

### 3.3 Uyum

Test KT'lerinin 15'ini iki kişi bağımsız etiketledi. İlk etiketleri arasındaki katı span F1 **0,691**'dir (%95 GA
0,628–0,752). `ILAC` dışındaki türlerde 0,583, sınır farkı hoş görülünce 0,776'dır. Uyum türe göre çok değişir: `ILAC` 0,95,
`YAN_ETKI` 0,79, buna karşılık `YOL` 0,27, `TEDAVI` 0,23 ve `SIKLIK_SURE` 0,19'dur. Negatif örnek sayısı tanımsız olduğu için kappa
yerine F1 veriyoruz [7]. 194 farkın 127'si, bir kişinin hiç işaretlemediği varlıklardır.

### 3.4 Etiketlerin kaynağı

| Küme | KT | Birim | Varlık | Nasıl etiketlendi |
| --- | --- | --- | --- | --- |
| Test, çift etiketli | 15 | 267 | 426 | İki kişi bağımsız etiketledi; farkları LLM çözdü |
| Test, tek etiketli | 15 | 270 | 504 | Bir kişi etiketledi; LLM 108 değişiklik yaptı |
| Havuz, denetimli | 13 | 234 | 454 | İnsan etiketi ya da LLM taslağı; insan denetiminden geçti |
| Havuz, model | 36 | 647 | 1.279 | LLM taslağı; insan denetiminden geçmiş sayılmaz |

LLM, Claude Opus 5.6'dır ve bu yüzden karşılaştırılan modeller arasında yer almaz. LLM test metinlerini ancak insanların ilk
etiketleri yedeklendikten sonra gördü. **Test setinde LLM'in verdiği kararları insan denetlemedi.** Bu yüzden veri setini "elle
etiketlenmiş" diye sunmuyoruz ve bütün sonuçları iki kez veriyoruz: son etiketlerle ve insanların ilk etiketleriyle.

Havuzdaki 37 KT'nin taslağına bir kişi baktı, ama belge başına ortalama 28 saniye harcandı ve eklenen etiketlerin çoğu kılavuza
uymuyordu. Bu değişiklikleri kullanmadık ve bu KT'leri denetlenmiş saymıyoruz.

## 4. Yöntem

### 4.1 Az örnekli protokol

K, tür başına en az örnek sayısıdır. Alt kümeler en seyrek türden başlayarak seçilir ve her tür K'ya ulaşınca durur [4]; sık
türler K'yı aşar. İlaç metninde K ∈ {1, 5, 10, 20} ve tam havuz kullanılır. Havuzda `YOL` 41 ve `SIKLIK_SURE` 42 kez geçtiği için
K = 50 ve 100 kurulamaz. TLNER'de K ∈ {1, 5, 10, 20, 50, 100} ve tam eğitim kümesidir. Her K için 5 tohum vardır; alt kümeler
modeller arasında aynıdır.

### 4.2 Modeller

- **Kodlayıcılar:** BERTurk (`dbmdz/bert-base-turkish-cased`) ve XLM-R (`FacebookAI/xlm-roberta-base`). Öğrenme oranı 5e-5,
  etkin yığın 16, 10 dönem ve en az 200 adım. Doğrulama seti yoktur; ayarlar deneyden önce sabitlendi.
- **GLiNER:** `urchade/gliner_multi-v2.1`, sıfır örnekli; etiket adları Türkçe ve İngilizce ayrı ayrı denendi, eşik 0,5.
- **Sözlük:** TİTCK kataloğundaki marka ve etkin madde adlarıyla en uzun eşleşme. Yalnız `ILAC` ve `ETKIN_MADDE` bulabilir. Kuralları
  havuza bakılarak yazıldı. İlk sürümü testte 0,075 aldı, çünkü katalog marka adlarını doz ve formla
  birlikte tutuyordu; bunu görünce ad ayrıştırmasını havuza bakarak düzelttik ve testi yeniden puanladık. Katalog testteki ürünlerin adlarını da içerir.
- **LLM:** qwen3-vl 4B (örneksiz ve örnekli) ve süresi uzun olduğu için yalnız örneksiz Turkish-Gemma-9b-T1 (4 bit); ikisi de
  yerelde çalışır. İkisi 30 havuz cümlesinde denendi, testte ayar yapılmadı. K alt kümesindeki cümleler istemde örnek olarak verilir; alt küme
  20 cümleden büyükse test cümlesine en benzer 20 cümle (BM25) alınır. Çıktı JSON şemasıyla sınırlanır,
  sıcaklık 0. Metinde bulunamayan çıktı "uydurma" sayılıp ayrıca raporlanır.

### 4.3 Değerlendirme

Ana ölçüt katı span mikro F1'dir: sınır da tür de aynı olmalıdır. Ayrıca makro F1 ve tür bazında F1 verilir. Modeller arasındaki
farklar eşleştirilmiş bootstrap ile sınanır ve çoklu karşılaştırma için Holm düzeltmesi yapılır. İlaç
metninde birimler aynı KT içinde bağımsız olmadığından KT'ler, TLNER'de belge kimliği olmadığından cümleler yeniden örneklenir.
Test yalnız test örneklerinin belirsizliğini ölçer; alt küme seçiminden gelen oynaklık ± ile verilir.

Kontroller:

1. **İlk etiketlerle puan.** Her tahmin, insanların düzeltilmemiş test etiketleriyle de puanlanır.
2. **Yalnız denetimli havuz.** Kodlayıcılar yalnız insan denetimli 13 KT ile de eğitilir.

## 5. Sonuçlar

LLM koşuları sürüyor; tablolara `[SONUÇ]` olarak eklenecek. Bütün sayılar katı span mikro F1'dir; ± beş tohumun standart
sapmasıdır.

### 5.1 İlaç metni

**Tablo 1.** Prospektüs testi (30 KT, 930 varlık), son etiketler.

| Model | K = 0 | K = 1 | K = 5 | K = 10 | K = 20 | tam |
| --- | --- | --- | --- | --- | --- | --- |
| BERTurk |  | 0,274 ± 0,021 | 0,355 ± 0,013 | 0,444 ± 0,040 | 0,515 ± 0,010 | 0,754 ± 0,007 |
| XLM-R |  | 0,265 ± 0,021 | 0,349 ± 0,020 | 0,433 ± 0,047 | 0,478 ± 0,027 | 0,739 ± 0,009 |
| GLiNER (tr) | 0,472 |  |  |  |  |  |
| GLiNER (en) | 0,471 |  |  |  |  |  |
| Sözlük | 0,343 |  |  |  |  |  |

Örneksiz GLiNER, K = 1 ve 5'te iki kodlayıcıdan da iyidir (Holm p = 0,008). K = 10 ve 20'de fark anlamlı değildir: BERTurk
K = 20'de ortalamada 0,043 öndedir, ama güven aralığı sıfırı içerir (−0,030 – +0,107). Tam havuzda kodlayıcılar GLiNER'i en az
0,266 farkla geçer (p = 0,008). BERTurk ile XLM-R arasındaki fark yalnız K = 20'de anlamlıdır (+0,037; p = 0,008).

Öğrenme eğrisi: `reports/prosp/learning_curve.png`.

### 5.2 Hukuk metniyle karşılaştırma

**Tablo 2.** TLNER testi (189 cümle).

| Model | K = 0 | K = 1 | K = 5 | K = 10 | K = 20 | K = 50 | K = 100 | tam |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| BERTurk |  | 0,595 ± 0,046 | 0,728 ± 0,030 | 0,787 ± 0,021 | 0,829 ± 0,022 | 0,874 ± 0,012 | 0,897 ± 0,008 | 0,950 ± 0,003 |
| XLM-R |  | 0,577 ± 0,054 | 0,687 ± 0,039 | 0,763 ± 0,019 | 0,808 ± 0,021 | 0,861 ± 0,016 | 0,892 ± 0,006 | 0,951 ± 0,003 |
| GLiNER (tr) | 0,378 |  |  |  |  |  |  |  |
| GLiNER (en) | 0,369 |  |  |  |  |  |  |  |

Hukuk metninde iki kodlayıcı da GLiNER'i daha K = 1'de geçer (p = 0,007). İlaç metninde ise K = 20'ye kadar anlamlı bir üstünlük
yoktur (AS2, AS3). Eşiğin alana bağlı olduğu görülüyor, ancak iki veri seti alan dışında da ayrılır: tür sayısı, cümle başına
varlık yoğunluğu ve etiketin kaynağı farklıdır. Bu yüzden farkı yalnız alana bağlayamayız.

### 5.3 Türler

**Tablo 3.** Prospektüste tür bazında F1, tohum ortalaması.

| Tür | GLiNER (tr) | BERTurk K = 5 | BERTurk K = 20 | BERTurk tam | XLM-R tam |
| --- | --- | --- | --- | --- | --- |
| `ILAC` | 0,78 | 0,53 | 0,59 | 0,89 | 0,86 |
| `ETKIN_MADDE` | 0,49 | 0,44 | 0,50 | 0,71 | 0,72 |
| `HASTALIK` | 0,38 | 0,17 | 0,41 | 0,65 | 0,62 |
| `YAN_ETKI` | 0,30 | 0,28 | 0,58 | 0,82 | 0,76 |
| `DOZ` | 0,40 | 0,40 | 0,51 | 0,70 | 0,76 |
| `SIKLIK_SURE` | 0,00 | 0,34 | 0,55 | 0,54 | 0,59 |
| `YOL` | 0,13 | 0,10 | 0,35 | 0,43 | 0,47 |
| `FORM` | 0,00 | 0,28 | 0,46 | 0,65 | 0,61 |
| `YARDIMCI_MADDE` | 0,67 | 0,39 | 0,59 | 0,74 | 0,76 |
| `TEDAVI` | 0,00 | 0,13 | 0,34 | 0,54 | 0,63 |

Tam havuzda en iyi türler `ILAC` ve `YAN_ETKI`, en zayıf tür `YOL`'dur. `YOL`, `TEDAVI` ve `SIKLIK_SURE` insanların da en az
uyuştuğu türlerdir (Bölüm 3.3); düşük puanın ne kadarı modelden, ne kadarı etiketin belirsizliğinden gelir, ayıramıyoruz (AS4).

### 5.4 Test etiketinin etkisi

**Tablo 4.** Aynı tahminler, testin üç etiket sürümüyle (hepsi 30 KT). A ve B yalnız 15 KT'de ayrılır; diğer 15'te ikisi de C'nin
ilk etiketidir.

| Model | Son etiket | İlk A | İlk B |
| --- | --- | --- | --- |
| GLiNER (tr) | 0,472 | 0,455 | 0,445 |
| Sözlük | 0,343 | 0,321 | 0,305 |
| BERTurk, K = 5 | 0,355 ± 0,013 | 0,332 ± 0,019 | 0,322 ± 0,017 |
| BERTurk, K = 20 | 0,515 ± 0,010 | 0,460 ± 0,016 | 0,441 ± 0,013 |
| BERTurk, yalnız denetimli havuz | 0,576 ± 0,014 | 0,525 ± 0,011 | 0,497 ± 0,009 |
| BERTurk, tam havuz | 0,754 ± 0,007 | 0,668 ± 0,006 | 0,628 ± 0,005 |
| XLM-R, yalnız denetimli havuz | 0,436 ± 0,029 | 0,412 ± 0,021 | 0,408 ± 0,019 |
| XLM-R, tam havuz | 0,739 ± 0,009 | 0,649 ± 0,005 | 0,617 ± 0,008 |

İnsanların ilk etiketleriyle bütün puanlar düşer. Mutlak düşüş, eğitimin çoğu LLM etiketi olan tam havuzda en büyüktür: BERTurk 0,754'ten
0,668 ve 0,628'e, GLiNER ise 0,472'den 0,455 ve 0,445'e iner. Bu, modelin LLM'in etiketleme alışkanlığını da öğrendiği
açıklamasıyla uyumludur; ilk etiketlerdeki kaçırmaların sonradan düzeltilmiş olması da aynı yönde etki eder. Tam havuzun üstünlüğü
üç sürümde de sürer. BERTurk K = 20 ile GLiNER arasındaki sıra ise B'nin etiketleriyle tersine döner.

Yalnız denetimli 13 KT (234 birim) ile eğitilen kodlayıcılar tam havuzun (881 birim) gerisindedir. Bu iki küme hem büyüklükte hem
etiket kaynağında ayrıldığı için farkın nedeni bu deneyle belirlenemez.

## 6. Hata analizi

Hatalar otomatik gruplandı (koşu başına ortalama, 930 altın varlık): sınır (tür doğru, aralık yanlış), tür (aralık doğru), ikisi
birden, kaçırma ve fazladan.

**Tablo 5.** Prospektüste hata türleri.

| Model | Doğru | Sınır | Tür | Sınır + tür | Kaçırma | Fazladan |
| --- | --- | --- | --- | --- | --- | --- |
| GLiNER (tr) | 354 | 34 | 111 | 3 | 428 | 67 |
| Sözlük | 210 | 64 | 3 | 14 | 639 | 2 |
| BERTurk, K = 5 | 360 | 218 | 84 | 74 | 195 | 362 |
| BERTurk, K = 20 | 557 | 183 | 76 | 45 | 69 | 371 |
| BERTurk, tam | 718 | 103 | 35 | 15 | 58 | 104 |
| XLM-R, tam | 701 | 100 | 41 | 17 | 72 | 111 |

- BERTurk K = 1'de en çok kaçırır (411); K = 5 ve 20'de ise asıl sorun fazladan varlık ve yanlış sınırdır. Tam havuzda fazladan etiketler azalır, sınır
  hataları ise hatanın yaklaşık üçte biri olarak kalır.
- GLiNER'in ana sorunu kaçırmadır; bulduğu varlıkların sınırı çoğunlukla doğrudur. En sık tür hatası, `YAN_ETKI`'yi `HASTALIK`
  saymaktır. Bu ayrım bağlama dayanır (Bölüm 3.2) ve etiket adından çıkarılamaz.
- `HASTALIK` ile `YAN_ETKI` kodlayıcılarda da K = 5'ten başlayarak en sık karışan çifttir.

`[SONUÇ]` Her model ailesinden 100 hata örneğinin elle incelenmesi.

## 7. Tartışma ve sınırlar

- **Etiketlerin kaynağı.** Eğitimin çoğu ve testin son kararları aynı LLM'den gelir. Model bu LLM'in alışkanlıklarını öğrenip
  testte bu yüzden iyi görünebilir. İlk etiketlerle verilen puanlar bu etkinin büyüklüğünü gösterir, tamamen ortadan kaldırmaz.
- **İnsan uyumu düşüktür.** `YOL`, `TEDAVI` ve `SIKLIK_SURE` sonuçları temkinli okunmalıdır.
- **Test küçüktür.** 30 KT, 537 birim; güven aralıkları geniştir. Anlamlı çıkmayan bir fark, modellerin eşit olduğunu göstermez.
- **Tek metin türü.** Yalnız hasta diliyle yazılmış KT'ler kullanıldı; hekimlere yönelik metinlere genellenemez.
- **Veri kirlenmesi.** LLM'ler TİTCK metinlerini eğitimde görmüş olabilir.

## 8. Veri ve kod

`[KARAR]` TİTCK metinlerinin yeniden dağıtım koşulu yazılı olarak doğrulanmadı. Yanıt gelene kadar yalnız etiketler, birim
kimlikleri ve metni indirip hizalayan betik paylaşılacaktır.

## Yapay zekâ kullanımı

Claude Opus 5.6 test etiketlerinin düzeltilmesinde ve hakemliğinde, havuzun ön etiketlenmesinde, kodda ve bu taslağın yazımında
kullanıldı. `[KARAR]` Yazarlar derginin kuralına göre son beyanı yazacak.

## Kaynaklar

Doğrulama durumu ve ayrıntılar: [kaynaklar.md](kaynaklar.md)
