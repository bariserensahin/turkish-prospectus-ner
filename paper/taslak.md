# Türkçe ilaç kullanma talimatlarında az veriyle varlık ismi tanıma

> **Taslak 1 (2026-12-24).** Bu metni yapay zekâ asistanı (Claude) yazdı. Yazarlar okuyup kendi cümleleriyle düzeltecek ve her
> kaynağı kendileri doğrulayacak. `[SONUÇ]` deneylerden gelecek; `[KARAR]` yazarların kararını bekliyor.

## Özet

`[SONUÇ]` Deneyler ve anlamlılık testleri bitince yazılacak.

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
  havuza bakılarak düzeltildi, teste bakılmadı. Katalog testteki ürünlerin adlarını da içerir.
- **LLM:** `[KARAR]` Yerel açık model. K alt kümesindeki cümleler istemde örnek olarak verilir, çıktı JSON şemasıyla sınırlanır,
  sıcaklık 0. Metinde bulunamayan çıktı "uydurma" sayılıp ayrıca raporlanır.

### 4.3 Değerlendirme

Ana ölçüt katı span mikro F1'dir: sınır da tür de aynı olmalıdır. Ayrıca makro F1 ve tür bazında F1 verilir. Modeller arasındaki
farklar eşleştirilmiş bootstrap ile sınanır ve çoklu karşılaştırma için Holm düzeltmesi yapılır. Birimler aynı KT içinde
bağımsız olmadığından yeniden örnekleme KT düzeyindedir.

Kontroller:

1. **İlk etiketlerle puan.** Her tahmin, insanların düzeltilmemiş test etiketleriyle de puanlanır.
2. **Yalnız denetimli havuz.** Kodlayıcılar yalnız insan denetimli 13 KT ile de eğitilir.

## 5. Sonuçlar

`[SONUÇ]` Öğrenme eğrisi, model × K tablosu, ilk etiketlerle puan, tür × K tablosu.

## 6. Hata analizi

`[SONUÇ]` Sınır, tür, kaçırma ve fazladan etiket oranları.

## 7. Tartışma ve sınırlar

- **Etiketlerin kaynağı.** Eğitimin çoğu ve testin son kararları aynı LLM'den gelir. Model bu LLM'in alışkanlıklarını öğrenip
  testte bu yüzden iyi görünebilir. İlk etiketlerle verilen puanlar bu etkinin büyüklüğünü gösterir, tamamen ortadan kaldırmaz.
- **İnsan uyumu düşüktür.** `YOL`, `TEDAVI` ve `SIKLIK_SURE` sonuçları temkinli okunmalıdır.
- **Test küçüktür.** 30 KT, 537 birim; güven aralıkları geniştir.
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
