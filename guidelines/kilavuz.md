# Etiketleme kılavuzu · v1.1

**Donduruldu (v1: 2026-12-22, v1.1: 2026-12-23).** Etiketleme sürerken kural değişmez. Kılavuzda cevabı olmayan bir durumla karşılaşırsan en
yakın kuralı uygula ve KT'nin notuna yaz. Değişiklik gerekirse yeni sürüm çıkar ve bitmiş KT'ler ona göre taranır.

Örnekler yalnız havuz prospektüslerindendir. Genel kurallar ile "Şema kararları" birlikte geçerlidir.

## Genel kurallar

1. Format BIO (IOB2): varlığın ilk tokenı `B-TUR`, devamı `I-TUR`, diğer her şey `O`.
2. **En uzun anlamlı öbek** etiketlenir: "hafif ve orta şiddetli ağrılar" tek `HASTALIK`.
3. **Kelime içindeki ek varlığa dahildir:** "ateşin" tümüyle `HASTALIK`.
4. **Kesme işaretiyle ayrılan ek `O` olur:** `TAMOL PLUS` `B-ILAC I-ILAC`, `'ı` `O`.
5. **Parantez içi açıklama ayrı varlıktır:** "yüzde, dilde ve boğazda şişlik (anjiyoödem)" → iki `YAN_ETKI`.
   Ancak parantez **tanım** içeriyorsa (eş anlam değil, açıklama) içi `O` kalır:
   "Agranülositoz (akyuvar sayısının azalması)" → yalnız `Agranülositoz` `YAN_ETKI`.
6. **Parantez öbeği bölüyorsa** (öbek parantezden sonra devam ediyorsa) baştan sona, parantezle birlikte **tek varlıktır:**
   "karaciğer enzimlerinde (AST, ALT) artış" → tek `YAN_ETKI`. Öbek parantezden önce tamamsa kural 5 geçerlidir.
7. Varlık başında/sonunda noktalama, bağlaç ve tanımlık (ve, ile, bir) yer almaz: "ağız yolu ile" → `ağız yolu`.
   Sayı ya da sıklık bildiren "bir" varlığın içindedir: "bir tablet", "24 saatte bir".
   **Varlık içindeki** noktalama ve tescil simgeleri varlığın parçasıdır:
   `MON . NaF ( 18F )` tek `ILAC`; `HIBOR ®` → `HIBOR` `B-ILAC`, `®` `O`.
   (®/™ ayrı token olduğunda `O`; harf-rakam içeren ad parçası `I-TUR`.)
8. Sıklık kelimeleri ("yaygın", "seyrek", "çok seyrek", "çok yaygın") etiketlenmez.
9. **Göndermeler** ("bu ilaç", "ilacınız", "bu ürün") `ILAC` değildir → `O`.
10. **İlaç sınıfları ve grupları** ("antibiyotikler", "diüretikler", "beta blokör ilaçlar",
    "florokinolon grubu", "doğum kontrol hapı"), aşılar ve ilaç işlevleri ("ağrı kesici", "idrar söktürücü") → `TEDAVI`.
    İçlerindeki hastalık ya da belirti adı ("ağrı kesici"deki "ağrı") ayrıca etiketlenmez.
11. **Hastalık yapıcı organizmalar** ("Candida albicans", "Giardia lamblia",
    "helicobacter pylori", "mantar türü") varlık türü değildir → `O`.
    Hastalık adının parçasıysa öbeğe dahildir: "mantar enfeksiyonları" tek `HASTALIK`.
12. **Firma, kurum ve ürün dışı adlar** ("TÜFAM", "NOBEL İLAÇ", "Ruhsat Sahibi") → `O`.
13. **Ambalaj ve araçlar** ("ampul", "şişe", "kutu", "blister", "ambalaj", "inhalasyon cihazı",
    "enjektör") farmasötik form değildir → `O`. "Tablet sayısı" dozun parçasıdır → `DOZ`.

## Varlık türleri

| Tür | Tanım | Etiketlenmez |
| --- | --- | --- |
| `ILAC` | Ticari ürün adı (güç ve form hariç) | "bu ilaç", "ilacınız", firma/kurum adları |
| `ETKIN_MADDE` | Etkin (etken) madde adı; metinde geçen **herhangi bir ilacın** etkin maddesi ("varfarin", "heparin", "furosemid" gibi etkileşim metinlerindeki isimler dahil); ilaç gibi kullanılan bitki adı ("sarı kantaron") | yardımcı maddeler (→ `YARDIMCI_MADDE`), ilaç sınıfları (→ `TEDAVI`), organizmalar |
| `HASTALIK` | Tedavi edilen ya da dikkat gerektiren hastalık, durum, belirti; gebelik, böbrek yetmezliği gibi durumlar | ilaca bağlı istenmeyen etki (→ `YAN_ETKI`), organizmalar, tedavi yöntemleri (→ `TEDAVI`), tanı yöntemleri |
| `YAN_ETKI` | İlaca bağlı istenmeyen etki; bölümler 2–4'te "görülebilir", "olabilir" ile anılan bulgular; laboratuvar değeri değişiklikleri ("karaciğer enzimlerinde artış") | tedavi edilen durum (→ `HASTALIK`), sıklık dereceleri |
| `DOZ` | İlacın miktarı ve gücü; tablet/kapsül sayısı doz ifadesinin parçası | yardımcı maddenin miktarı ("23 mg'dan az sodyum"), tarih, telefon, yaş, "doz miktarı" gibi rakamsız ifadeler |
| `SIKLIK_SURE` | Kullanım sıklığı ve süresi; "2-3 saat önce", "48 saat sonraya kadar" gibi zaman ifadeleri | ilacın kullanımına ait olmayan süre ("12 saat bebek emzirilmemeli"), yan etki sıklığı ("10 hastanın 1'inde", "yaygın") — bunlar `O` |
| `YOL` | Uygulama yolu ve uygulanan yer; olumsuz kullanımdaki yol ifadesi de etiketlenir ("göz içine enjekte edilmez" → `göz içine` `YOL`) | uygulama fiili ("enjekte edecektir"), genel "uygulama yolu" ifadesi |
| `FORM` | Farmasötik form | ambalaj, kap, cihaz, alet |
| `YARDIMCI_MADDE` | İlacın içindeki, etkin olmayan madde: "Yardımcı maddeler" listesi ve içerik uyarılarındaki adlar (laktoz, sodyum, sorbitol…) | "yardımcı madde" sözünün kendisi; aynı madde etkin madde olarak geçiyorsa `ETKIN_MADDE`; "laktoz intoleransı" → `HASTALIK` |
| `TEDAVI` | İlacın işlevi ya da sınıfı ("ağrı kesici", "diüretik", "antibiyotik", "canlı aşılar") ve tedavi yöntemi ("ameliyat", "diyaliz", "kemoterapi") | tek başına "tedavi", "ilaç"; tanı yöntemleri ("kan testi"); belirli etkin madde adı (→ `ETKIN_MADDE`) |

## Örnekler (yalnız havuz prospektüslerinden)

### `ILAC`
- + `HIBOR` (KT0014), `MYCOCUR` (KT0040), `FEMİSTRA` (KT0052), `DUOCID` (KT0076),
  `NİDAZOL` (KT0123), `İNHAWELL` (KT0136), `BEFSİLOD` (KT0147), `PROLFAT` (KT0159),
  `MON . NaF ( 18F )` (KT0001), `NEFRİNOR` (KT0027)
- − `bu ilaç`, `ilacınız`, `TÜFAM` (kurum), `NOBEL İLAÇ SANAYİİ` (firma),
  `İlaç Yan Etki Bildirimi` (ikon adı)

### `ETKIN_MADDE`
- + `bemiparin sodyum` (KT0014), `terbinafine`, `terbinafin hidroklorür` (KT0040),
  `fentikonazol nitrat` (KT0052), `sultamisilin` (KT0076), `levosalbutamol`,
  `levosalbutamol sülfat` (KT0136), `besifloksasin` (KT0147), `protamin sülfat`
  (KT0159), `norepinefrin` (KT0027), `varfarin`, `asenokumerol`, `furosemid`,
  `allopurinol`, `penisilin`, `ampisilin`, `sulbaktam`, `heparin`
- − `gliserol`, `mannitol`, `sodyum etil paraben`, `sodyum propil paraben` (→ `YARDIMCI_MADDE`),
  `antibiyotikler`, `diüretikler`, `beta blokör ilaçlar` (→ `TEDAVI`),
  `Candida albicans`, `Giardia lamblia` (organizma)

### `HASTALIK`
- + `böbrek yetmezliği` (KT0014, KT0147, KT0159), `Akut hipotansiyon` (KT0027),
  `mantar enfeksiyonları` (KT0040), `vulvavajinal kandidiyazis`
  (KT0052), `giardiyaz` (KT0123), `Gonore` (KT0076), `Astım` (KT0136), `gut` (KT0076),
  `Hamilelik` (KT0052), `yüksek tansiyon`, `kronik kalp hastalığı` (KT0136),
  `enfeksiyonların` (KT0123), `kan pıhtılaşması` (KT0014)
- − `Pozitron Emisyon Tomografi` (yöntem), `idrar söktürücü` (→ `TEDAVI`),
  `helicobacter pylori`, `Candida`, `Giardia lamblia` (organizma),
  `doğum kontrol yöntemleri`, `kan testi` (yöntem; "doğum kontrol **hapı**" ise `TEDAVI`), `diyaliz` (→ `TEDAVI`)

### `YAN_ETKI`
- + `karaciğer yetmezliği` (KT0040), `deri döküntüsü`, `kaşıntı`,
  `nekroz` (KT0014), `bulantı`, `kusma`, `ishal` (KT0014), `Agranülositoz`, `nötropeni`,
  `trombositopeni`, `pansitopeni` (KT0123), `kolestatik hepatit`, `sarılık`, `pankreatit`
  (KT0123), `Steven Johnson Sendromu`, `toksik epidermal nekroliz` (KT0123),
  `Görme bozuklukları`, `Kilo kaybı` (KT0040), `nöbetler` (KT0076), `alerji`
  (KT0014, KT0136), `Kaşıntı`, `raş`, `Bronşlarda ( … ) daralma`, `nefes almada zorluk`
  (KT0159)
- + (devam) `regl düzensizliği`, `ani kanama` (KT0040), `bulanıklık`, `kızarıklık`,
  `ağrı`, `kaşınma` (KT0147), `Görmede bulanıklık`, `Gözde kaşınma veya tahriş`
  (KT0147), `aşırı duyarlılık tepkisi` ve şişme belirtileri (KT0136)
- − `yan etkiler` ifadesinin kendisi, `çok yaygın`, `yaygın olmayan` (sıklık derecesi),
  `giardiyaz`, `böbrek yetmezliği` (hastalık → `HASTALIK`)

### `DOZ`
- + `250 mg`, `1000 mg` (KT0040, KT0052), `0.4 mL`, `10.000 Uluslararası Ünite ( IU )`,
  `3.500 IU` (KT0014), `5 mL`, `50 mg ( 5000 IU )` (KT0159), `100 mcg`, `120,47 mcg`
  (KT0136), `1 - 2 tablettir ( 375 mg - 750 mg )`, `altı adet 375 mg tablet` (KT0076),
  `10 adet 4 ml` (KT0027), `3,54 mg / mL` (KT0001),
  `60 veya 120` (KT0136)
- − `1 mmol ( 23 mg )` (sodyumun miktarı, KT0027), `65 yaş ve üzeri`, `15 / 12 / 2021` (tarih), `0 800 314 00 08` (telefon),
  `doz miktarı` (rakam yok), `10 dakikalık bir süre` (→ `SIKLIK_SURE`)

### `SIKLIK_SURE`
- + `24 saatte bir` (KT0014), `12 saat arayla`
  (KT0076), `48 saat sonraya kadar` (KT0076), `2 - 3 saat önce` (KT0123),
  `Yaklaşık 10 dakikalık bir süre içinde` (KT0159)
- − `10 hastanın en az 1 'inde görülebilir` (yan etki sıklığı → `O`),
  `en az 12 saat süre` (emzirmeme süresi, KT0001),
  `yaygın olmayan`, `çok yaygın` (sıklık derecesi), `65 yaş ve üzeri` (yaş)

### `YOL`
- + `Ağızdan`, `Ağız yolu` (KT0040, KT0076), `vajinaya` (KT0052),
  `Göze` ("Göze damlatılır"), `göz içine` (KT0147), `damar içi` (KT0159), `IM / IV`,
  `kas veya damar içine`, `ağızdan` (KT0076)
- − `enjekte edecektir`, `damlatılır` (uygulama fiili), `uygulama yoluna` (genel ifade),
  `enjeksiyonluk` (form bağlamında)

### `FORM`
- + `tablet`, `film kaplı tablet` (KT0040, KT0076), `vajinal yumuşak kapsül`
  (KT0052), `Süspansiyon` (KT0123), `enjeksiyonluk çözeltidir` (KT0159),
  `inhaler kapsül`, `kapsül`, `çözelti` (KT0136, KT0001), `tabletlerdir` (KT0040)
- − `ampul`, `şişe`, `kutu`, `blister ambalaj`, `ambalaj` (ambalaj),
  `inhalasyon cihazı`, `enjektör`, `damlalık` (alet/ambalaj)

### `YARDIMCI_MADDE`
- + `Povidon K - 30`, `mikrokristalin selüloz` (KT0017), `Sodyum klorür` (yardımcı madde listesinde, KT0015),
  `Benzil alkol`, `Trietanolamin` (KT0041), `sodyum` ("23 mg'dan daha az sodyum", KT0027),
  `laktoz` ("içeriğinde bulunan laktoz", KT0032)
- − `Yardımcı maddeler` (başlık), `etil selüloz , laktoz` (virgülle ayrılanlar tek varlık değil, ayrı ayrı)

### `TEDAVI`
- + `ağrı kesici` ve `analjezik` (iki varlık, KT0002), `idrar söktürücü` (KT0001),
  `antikoagülanlar`, `kan sulandırıcı` (KT0017), `diüretikler` (KT0027), `Kortikosteroidler` (KT0070),
  `antibiyotiklere` (KT0076), `guatr ameliyatı` (KT0074), `Hemodiyaliz` (KT0024)
- − `tedavi`, `ilaç` (tek başına), `kan testi` (tanı), `furosemid` (→ `ETKIN_MADDE`)

## YAN_ETKI ile HASTALIK ayrımı

- Bölüm 4'te (olası yan etkiler) geçen etki → `YAN_ETKI`.
- Bölüm 1'de tedavi edilen durum → `HASTALIK`.
- Bölüm 2'deki "karaciğer hastalığınız varsa" gibi önceden var olan durumlar → `HASTALIK`.
- Bölüm 2–3'te "aşırı doz alırsanız bulantı görülebilir" gibi ilacın yol açtığı etki → `YAN_ETKI`.
- **Laboratuvar bulguları** ("karaciğer enzimlerinde artış", "pıhtılaşma parametreleri")
  yan etki bağlamındaysa `YAN_ETKI`; izlem talimatındaysa `O`.
- **Belirti mi hastalık mı:** "karın ağrısı", "şişme" gibi belirti → `YAN_ETKI`
  (bölüm 4'te); "pankreatit", "kandidiyazis" gibi tanı → bağlama göre
  `YAN_ETKI` (yan etki olarak) ya da `HASTALIK` (tedavi edilen).

## Şema kararları (Barış, 2026-12-22)

1. **Parantezdeki eş ad ya da kısaltma** iki ayrı varlıktır: `KOAH` ve `kronik tıkayıcı akciğer hastalığı`,
   `şişlik` ve `anjiyoödem`. Parantez işaretleri `O` (kural 5).
2. **Yardımcı maddeler** (sorbitol, gliserol, parabenler…) → `YARDIMCI_MADDE`.
3. **İlaç işlevi ve ilaç sınıfı** ("ağrı kesici", "idrar söktürücü", "antibiyotik") → `TEDAVI`.
4. **Laboratuvar bulguları:** yan etki olarak anlatılıyorsa `YAN_ETKI`; izlem talimatında `O`.
5. **Genel sorun başlıkları** ("Kalp sorunları:") bağlama göre `HASTALIK` ya da `YAN_ETKI`.
   Sorun bildirmeyen başlık ("Sindirim sistemi:", "Yaygın:") → `O`.
6. **Göndermeler** ("bu ilaç", "ilacınız") → `O`.
7. **Yan etki sıklığı** ("10 hastanın 1'inden fazla") → `O`.
8. **Yan yana süre ve sıklık** tek `SIKLIK_SURE`: "7 gün boyunca günde üç kez". Araya virgül ya da başka
   sözcük girerse iki ayrı varlık.
9. **Dozun parantezli karşılığı** dozla birlikte tek `DOZ`: "1 tablet (500 mg)". Karar 1'in istisnasıdır.
10. **"8 saatte bir tablet"**: "8 saatte bir" `SIKLIK_SURE`, "tablet" `FORM`.
    **"Günde bir tablet"** ise "günde 1 tablet" gibidir: "günde" `SIKLIK_SURE`, "bir tablet" `DOZ`.
11. **"… içeren ilaçlar"** kalıbında yalnız madde adı etiketlenir: "östrojen hormonu içeren ilaçlar" →
    `östrojen` `ETKIN_MADDE`, kalanı `O`.
12. **İlaç sınıfının önündeki sıfat** varlığa dahildir: "güçlü steroid kullanımı" → `güçlü steroid` `TEDAVI`.
13. **Ortak sözcüklü sıralama** tek varlıktır: "kas ağrısı veya güçsüzlüğü". İki parça da tek başına tamsa
    ayrı etiketlenir: "bulantı veya kusma".
14. **Yemeğe göre alma zamanı** `SIKLIK_SURE`: "yemeklerden önce ya da sonra", "yemekle birlikte".
15. **İlaç olmayan ürünler** ("güneş kremi", "nemlendirici") → `O`.
16. **Tedavi gerektiren temas durumu** `HASTALIK`: "şarbon mikrobuna maruz kalma". Tek başına mikrop adı `O` (kural 11).
17. **Doz yalnız ilacın miktarıdır:** "20 g'lık tüp", "her bir gram kremde" → `DOZ`. İlaç olmayan şeyin miktarı
    ("100 mL şaraba eşdeğerdir") ve yardımcı maddenin miktarı ("1 mmol (23 mg)'dan az sodyum") → `O`; `sodyum` yine
    `YARDIMCI_MADDE`. "Tek doz", "çift doz" → `DOZ`; "yüksek doz", "doz miktarı" → `O`.
18. **İlacın kullanımına ait olmayan süre** ("çekim 40 dakika sürer", "en az 12 saat bebek emzirilmemeli") → `O`.
19. **İlacın uygulandığı yer** `YOL`: "her iki kulağa iki damla" → `kulağa` `YOL`, `iki damla` `DOZ`.
20. **`TEDAVI` ilacın ne işe yaradığını anlatan cümle değildir.** "Yüksek ateşi düşürmek için kullanılır" →
    yalnız `Yüksek ateşi` `HASTALIK`. `TEDAVI` yalnız ilaç grubu/işlevi ya da yöntem **adıdır**.
21. **Aşılar** `TEDAVI`: "canlı aşılar", "grip aşısı". "Aşı" tek başına da `TEDAVI`.
22. **Parantezin böldüğü öbek** parantezle birlikte tek varlıktır: "karaciğer enzimlerinde (AST, ALT) artış",
    "bronşlarda (…) daralma" (kural 6). Karar 1 yalnız öbek parantezden önce tamamsa geçerlidir.
23. **İlaç gibi kullanılan bitkiler** `ETKIN_MADDE`: "sarı kantaron". Yiyecek ve içecek ("greyfurt suyu", "alkol") → `O`;
    içerik listesindeki alkol `YARDIMCI_MADDE`, "alkol bağımlılığı" `HASTALIK`.
24. **Emzirme** `O`: "emzirme döneminde kullanmayınız". Gebelik ise `HASTALIK`.
25. **Madde işlevi bildiren ad** `TEDAVI`: "antimikrobiyal koruyucu", "bakteriyostatik ajan" (KT0092). Belirli bir yardımcı
    maddenin adı yine `YARDIMCI_MADDE`.
26. **İlacı anlatan "renksiz sıvıdır"** (KT0092) `FORM`. Tek başına renk, şekil ve boyut `O`.

## Zor örnekler

| Birim | Metin | Karar | Gerekçe |
| --- | --- | --- | --- |
| KT0001-s1-8576d6c2 | `MON . NaF ( 18F )` | tek `ILAC` (0-5) | Tescilli adın içindeki nokta/parantez/izotop ada dahil; `’ı` ayrı token `O` |
| KT0014-s0-a1685bc6 | `10.000 Uluslararası Ünite ( IU )` | tek `DOZ` | Birim ifadesinin parantezli kısaltması dozun parçası |
| KT0014-s0-a1685bc6 | `( anti Faktör Xa )` | `O` | Tanım/sınıf betimlemesi; eş anlam ad değil |
| KT0040-s1-f88ef9f5 | `... tinea ( Mantar ) ( Atlet ayağı ) enfeksiyonlarının` | baştan sona tek `HASTALIK` | Öbek parantezlerden sonra sürüyor (kural 6) |
| KT0052-s1-bd898ea3 | `vulvavajinal kandidiyazis ( Candida albicans ... kızarıklık , hassasiyet , ağrı ... genital bölge enfeksiyonu )` | `vulvavajinal kandidiyazis`, `kızarıklık`, `hassasiyet`, `ağrı`, `genital bölge enfeksiyonu` ayrı `HASTALIK`; `Candida albicans` `O` | Öbek parantezden önce tamam; içindeki belirtiler ayrı varlık |
| KT0076-s1-39aebadf | `IM / IV ( kas veya damar içine uygulanan ilaç ) yolla` | `IM / IV` ve `kas veya damar içine` ayrı `YOL` | Kısaltma ve parantez açılımı iki ayrı varlık (şema kararı 1); `yolla` edat `O` |
| KT0123-s1-5557b77e | `helicobacter pylori (...) enfeksiyonlarının` | baştan sona tek `HASTALIK` | Öbek parantezden sonra sürüyor (kural 6); organizma hastalık adının parçası (kural 11) |
| KT0123-s4-e617dea3 | `karaciğer enzimlerinde ( AST , ALT , alkalin fosfat ) artış` | baştan sona tek `YAN_ETKI` | Kural 6 |
| KT0136-s3-c7b51048 | bozuk metin (`belkgue 5ll0a70nsaacyıalığ...`) | tümü `O` | PDF metin katmanı bozuk |
| KT0159-s4-70b22242 | `Bronşlarda (...) daralma` | baştan sona tek `YAN_ETKI` | Kural 6 |

## Sürüm geçmişi

- v0 · ilk taslak, proje raporundan.
- v0.1 · 10 prospektüslük tek etiketleyici pilotu (180 birim): organizmalar, tanım
  parantezleri, sınıf adları, göndermeler, sıklık ifadeleri `O` kararı; 6 açık şema
  sorusuna karar taslağı; tür başına gerçek örnekler; zor örnekler tablosu.
- v0.2 (2026-12-22) · şema kararları kesinleşti: eş ad parantezi iki varlık; yeni türler `YARDIMCI_MADDE` ve
  `TEDAVI`; genel sorun başlıkları bağlama göre etiketlenir. Kural 10 ve KT0040 örneği buna göre değişti.
  İlk alıştırma KT'sinden sonra 8–10. kararlar eklendi (yan yana süre ve sıklık, doz parantezi, "8 saatte bir tablet"),
  sonraki üç KT'den sonra 11–13. kararlar ve "günde bir tablet" açıklaması,
  10 alıştırma KT'sinden sonra 14–16., ilk uyum ölçümünden sonra 17–20. kararlar eklendi.
- v1 (2026-12-22) · donduruldu. 21–23. kararlar (aşı, parantezin böldüğü öbek, bitkiler) ve 17. karara yardımcı madde
  miktarı eklendi. Kural 6 değişti: bölünen öbek artık parantezle birlikte tek varlık. Kararlarla çelişen örnekler düzeltildi
  (KT0001 emzirme süresi, KT0027 sodyum miktarı, KT0040, KT0052, KT0123, KT0147, KT0159).
- v1.1 (2026-12-23) · 24–26. kararlar eklendi (alıştırma farklarından, Barış). Eski kurallar değişmedi; asıl KT'lerin
  hiçbiri henüz bitmemişti.
