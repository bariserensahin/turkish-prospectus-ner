# Kararlar

Projede alınan kararlar ve gerekçeleri. Bir karar değişirse eski satır silinmez, altına tarihli yeni satır eklenir.

## Kapsam

- **Alan:** TİTCK onaylı ilaç Kullanma Talimatları (KT, hasta dili). Yargıtay kararları yeniden etiketlenmez; hukuk alanı için hazır [TLNER](https://huggingface.co/datasets/incidelen/TLNER) kullanılır. Gerekçe: Türkçe hukuk NER'inde etiketli veri zaten var, ilaç metninde açık veri seti yok.
- **Proje raporu:** https://claude.ai/artifact/YaRKELMjTwmFCnXudjRjJP

## Veri

- **Kaynak:** KT listesi https://www.titck.gov.tr/kubkt tablosundan, ATC kodları "Ruhsatlı Beşeri Tıbbi Ürünler Listesi"nden (https://www.titck.gov.tr/dinamikmodul/85) alınır.
- **Seçim:** Yalnız tek etkin maddeli ürünler; her etkin maddeden tek KT (en güncel onaylı); 14 ATC ana grubundan dengeli; tohum 42; 170 aday (bozuk PDF payı). Betik: `src/data/select_drugs.py`.
- **Bölme:** KT (= etkin madde) düzeyinde, ATC grubuna göre tabakalı, %30 test. Bölme bir kez dondurulur (`data/splits/split_v1.json`), sonra değiştirilmez.
- **Birim:** Cümle ya da madde işaretli öğe. Yan etki listeleri noktalama olmadan yazıldığı için madde işareti birim sınırıdır.
- **Tekrar:** Aynı kalıp cümle (rakamlar ve büyük/küçük harf yok sayılarak) derlemde en çok 3 kez kalır.
- **Tokenizasyon:** Boşluk + noktalama; kesme işaretli ek ayrı token (`PLUS'ı` → `PLUS` `'ı`) ve her zaman `O`.
- **Depoya girmeyen:** PDF'ler, çıkarılan metin, `corpus.jsonl`, TLNER kopyası. TİTCK metinlerinin yeniden dağıtım koşulu doğrulanana kadar depoda yalnız kimlik listeleri ve betikler tutulur. Herkes veriyi `python run_data_pipeline.py` ile kendi bilgisayarında üretir.

## Alıştırma uyumu ve ön etiket (2026-12-22)

- Barış ve Koç (Claude Opus 5.6) 4 alıştırma KT'sini (KT0006, KT0023, KT0038, KT0047) birbirinden habersiz etiketledi:
  katı span F1 **0,56** (72 birim, 113 ve 135 varlık). Hedef 0,80 idi. Sınır ve eksik etiketler farkın çoğu;
  bazı kurallar etiketlemeden sonra yazıldı.
- Kalan 6 KT'yi Barış'ın isteğiyle Koç ön etiketledi, Barış denetledi. Sonra Barış'ın onayıyla Koç 10 KT'de
  kılavuza aykırı kalan parçaları düzeltti. 10 KT'nin hepsi `kaynak = denetlenmis`; uyum ölçümünde kullanılmaz.
- Uyum 3 yeni havuz KT'siyle (`gorev = olcum`) yeniden ölçülür: iki kişi birbirini görmeden etiketler.
  F1 ≥ 0,80 değilse havuza ön etiket konmaz.
- 1. ölçüm (KT0048, KT0151, KT0167): F1 **0,73** (54 birim, 99 ve 104 varlık; `ILAC` dışında 0,59). Kapı geçilmedi.
  Kararlar 17–20 eklendi. 2. ölçüm yapılmadı (Barış, 2026-12-22). Havuza ön etiket konmaz.
- **Yeni iş dağılımı (Barış, 2026-12-22):** ana etiketleyici Barış Ercan (A): 37 test + 37 havuz KT'si, elle.
  Barış (C): 15 test KT'si. KaniCan (B): 29 test KT'sinin ikinci etiketi. Kalan 63 havuz KT'si yedekte.
  A ve B önce 10 alıştırma KT'sini görmeden etiketler (F1 ≥ 0,80).
- **Eşik kalktı, plan küçüldü (Barış, 2026-12-23):** alıştırmada A 0,75, B 0,68; A'nın kör ölçümü 0,75. Yukarıdaki
  0,80 kapısı, 52 KT'lik test ve "havuza ön etiket konmaz" kararı geçersizdir. Yeni düzen: 30 test KT'si (C 15,
  A 15; A'nınkileri B de etiketler), 37 havuz KT'sini Koç ön etiketler, A düzeltir. Testte ilk etiketler yedeklenip
  uyum ölçüldükten sonra Koç olası atlamaları işaretler, kararı insan verir. 22 test KT'si yedekte (`test_yedek`),
  bölme aynı.
- **C'nin 15 test KT'sinde kararları Koç verdi (Barış, 2026-12-24):** Barış 15 KT'yi elle etiketledi, ilk sürüm
  yedeklendi. Koç (Claude Opus 5.6) kılavuza göre 111 öneri çıkardı (63 atlama, 48 düzeltme); Barış kararı Koç'a bıraktı.
  106'sı olduğu gibi, 2'si sınırı değiştirilerek uygulandı, 3'ü uygulanmadı. Varlık sayısı 453'ten 504'e çıktı; ilk ve son
  sürüm arasında katı F1 0,80. Bu değişiklikler **insan denetiminden geçmedi**. Bu KT'ler `kaynak = elle_yz`; yukarıdaki
  "kararı insan verir" kuralı onlar için geçerli değildir. Test sonuçları ilk sürümle ve yalnız A–B KT'leriyle de verilir.
- **A–B hakemliğini Koç yaptı (Barış, 2026-12-24):** hakem Barış olacaktı, işi Koç'a (Claude Opus 5.6) bıraktı. İki
  etiketleyicinin aynı verdiği 292 etikete dokunulmadı. Ayrıldıkları 113 birimde 261 adaydan 117'si seçildi, 17 yeni etiket
  (çoğu sınır ya da tür düzeltmesi) eklendi: son sürüm 426 varlık, %96'sı en az bir insanın verdiği etiket. Son sürüme göre
  katı F1: A 0,88, B 0,78. Kararları insan denetlemedi; `kaynak = elle_yz`, `hakem = koc`. Böylece 30 test KT'sinin hiçbirinde
  son karar insanda değildir. Test sonuçları A'nın, B'nin ve C'nin ilk sürümleriyle de verilir. İkisinin birden atladığı yerler aranmadı.
- **Havuz ön etiketleri (2026-12-23):** Claude Opus 5.6, kılavuz v1.1'e göre 37 KT'ye tek geçişte etiket verdi. Test
  etiketlerini kullanmadı; alıştırma ve ölçüm KT'lerindeki farkları önceden görmüştü. KT0130'un metni bozuk (taranmış PDF), boş bırakıldı. Dosyalar metin
  içerdiği için depoda değil; `src/annotate/on_etiket.py` ile yüklenir.
- Ön etiketleyen model (Claude Opus 5.6) karşılaştırılan modeller arasında yer almaz.

## Etiket şeması (10 tür, 2026-12-22)

`ILAC`, `ETKIN_MADDE`, `HASTALIK`, `YAN_ETKI`, `DOZ`, `SIKLIK_SURE`, `YOL`, `FORM`, `YARDIMCI_MADDE`, `TEDAVI` — tanımlar ve sınır kuralları `guidelines/kilavuz.md`.

### Kılavuz v1 donduruldu (Barış, 2026-12-22)

- Yardımcı maddenin miktarı `O`. Aşılar `TEDAVI`. İlaç gibi kullanılan bitkiler `ETKIN_MADDE`.
- Parantezin böldüğü öbek parantezle birlikte tek varlık ("karaciğer enzimlerinde (AST, ALT) artış").
- İki alıştırma KT'si (KT0038, KT0073) birer yerde bu kararlara göre düzeltildi.

### Şema kararları (Barış, 2026-12-22; B'nin 2026-12-21 taslaklarının yerine)

1. Parantezdeki eş ad ve kısaltma açılımı iki ayrı varlık.
2. Yardımcı maddeler → yeni tür `YARDIMCI_MADDE`.
3. İlaç işlevi ve sınıfı ("ağrı kesici", "antibiyotik") → yeni tür `TEDAVI`; tedavi yöntemleri (ameliyat, diyaliz) de buraya.
4. Laboratuvar bulguları yan etki bağlamında `YAN_ETKI`, izlem talimatında `O`.
5. Genel sorun başlıkları ("Kalp sorunları:") bağlama göre `HASTALIK` ya da `YAN_ETKI`.
6. Göndermeler ve yan etki sıklığı ifadeleri → `O`.
7. Yan yana süre ve sıklık tek `SIKLIK_SURE`; dozun parantezli karşılığı tek `DOZ`; "8 saatte bir tablet" → "8 saatte bir" `SIKLIK_SURE`, "tablet" `FORM`.
8. "Günde bir tablet" → "günde" `SIKLIK_SURE`, "bir tablet" `DOZ`; "… içeren ilaçlar"da yalnız madde adı; ilaç sınıfının sıfatı dahil; ortak sözcüklü sıralama ("kas ağrısı veya güçsüzlüğü") tek varlık.
9. Yemeğe göre alma zamanı `SIKLIK_SURE`; ilaç olmayan ürünler `O`; tedavi gerektiren temas durumu `HASTALIK`.
10. `DOZ` yalnız ilacın miktarı ("tek/çift doz" dahil); kullanıma ait olmayan süre `O`; uygulama yeri `YOL`; `TEDAVI` cümle değil ad.

Ek: hastalık yapıcı organizmalar (Candida, Giardia, H. pylori) → `O`; tanım parantezleri → `O`;
eş anlam parantezleri ayrı varlık; ®/™ → `O`; varlık içi noktalama → `I-TUR`.

## Veri hattı düzeltmeleri (2026-12-21, A)

- **Bölüm kalıbı düzeltmesi:** İki başlık varyantı eklendi — "nedir ve niçin"
  (KT0146) ve "nasıl kullanır" (KT0003, ek eksik). Derlem yeniden üretildi;
  birim sayısı aynı (24.833) ama KT0003 ve KT0146'nın birim kimlikleri
  değişti. Örneklem `annotation_units_v2.json` + `split_v2.json` +
  `inception_manifest_v2.json` olarak yeniden üretildi; **v1 dosyaları
  donmuş kalır**. Pilot ve atama KT düzeyinde olduğu için etkilenmez.
- **Kalan eksik bölümler (7 KT):** KT0048, KT0051, KT0106, KT0117, KT0130,
  KT0134, KT0143. Nedenler: kaynak belgedeki numaralandırma hatası
  (KT0134: bölümler 1,1,2,4,5 diye numaralanmış), başlıksız/gezinme metni
  biçimi (KT0048, KT0106), bozuk karakter kodlaması (KT0117, KT0130,
  KT0143), OCR hatası (KT0051). Karar: bu KT'ler v2'de kalır; birimlerin
  metni etiketlenebilir, yalnız `section` alanı kısmen yanlış olabilir.
  `audit_units.py` denetiminde bu KT'lerde yoğun hata çıkarsa v3 ile
  çıkarılırlar. Gerekçe: 7 KT'nin örneklemde toplam ~7 birimi var; yeniden
  örnekleme maliyeti faydasından büyük.
- **E-imza altbilgisi (2026-12-21):** PDF'lerin "Bu belge güvenli elektronik imza ile
  imzalanmıştır … ebs.titck.gov.tr … kontrol edilebilir" altbilgisi 42 korpus birimine,
  bunların 8'i örnekleme girmiş (6'sı test). Korpus yeniden üretilmez (birim kimlikleri
  değişirdi). Yalnız altbilgiden oluşan 5 birim `data/splits/skip_units.json`'da: INCEpTION
  dosyasında kalır, etiketlenmez, içe aktarmada atlanır (test 936 → 932 birim). Altbilgisi
  gerçek bir cümleye yapışmış 3 birimde gerçek kısım etiketlenir, altbilgi token'ları `O`.
- **Taranmış PDF'ler:** KT0037, KT0053, KT0066, KT0072, KT0131 metin katmanı
  taşımıyor (5–14 karakter); OCR uygulanmadı, derlem dışı bırakıldılar.
  `extract_report.csv`'de `short` olarak işaretliler.
- **Ruhsat tarihi:** `selected_kt.csv`'ye `date_ruhsat` sütunu eklendi
  (`src/data/license_dates.py`). Ürün adı birebir eşleşmediği için ruhsat
  listesinde etkin madde + ATC ile aday bulunup ürün adı token örtüşmesine
  göre en iyi eşleşme seçildi; 106/170 dolu, 64 boş. Kesin alan `date_kt`
  (KT onay tarihi); B kirlenme alt setini ikisini birlikte kullanmalı.

## Deney

- **K:** Tür başına K varlık örneği; Yang & Katiyar (2020) açgözlü örnekleme. K ∈ {0, 1, 5, 10, 20, 50, 100} + tam havuz; her K için 5 tohum.
  Prospektüste K ∈ {0, 1, 5, 10, 20} + tam havuz (2026-12-24): havuzda `YOL` 41, `SIKLIK_SURE` 42 varlık olduğu için 50 ve 100 dolmaz.
- **Geliştirme seti yok:** Hiperparametreler deneyden önce sabitlenir; test setine bakarak ayar yapılmaz.
- **Ölçüt:** seqeval katı span mikro F1 (`mode='strict'`, IOB2); ikincil olarak makro F1, tür bazında F1, kısmi eşleşme F1.

## Etiketleme altyapısı

- **Öneri (2026-12-21, A):** ortak sunucuda tek INCEpTION; üç kullanıcı, B curator, A manager. Gerekçe: hazır curation/uyum ekranı. Alternatif: yerel kurulum + dışa aktarımların ekip klasöründe birleştirilmesi. Sunucu erişimi netleşince kesinleşir. Kurulum ve içe/dışa aktarma adımları: `docs/inception.md`.

- **Görev devri (2026-12-22):** INCEpTION yönetimi, ön etiket betiği, K alt kümeleri, yayın, TİTCK yazışması ve makalenin veri seti bölümü A'dan B'ye geçti; B hem manager hem curator. A pilotta ikinci etiketleyici, ana etiketlemede kendi payı ve B–C hakemliğiyle devam eder (pilotta A yapamazsa C). Pilotun iki kopyası aynı kişiye verilmez: uyum ölçümü iki bağımsız etiketleyici ister.

- **INCEpTION sürümü ve ara kurulum (2026-12-22, B):** Sürüm **42.6** sabitlendi
  (`inception-app-webapp-42.6-standalone.jar`); yükseltme yalnızca
  `docs/inception.md`'deki dışa aktarım adımları yeniden doğrulanarak yapılır.
  Ortak sunucu kararı beklerken B'nin makinesinde **yerel kurulum** çalışıyor:
  portable Temurin JDK 21 + PostgreSQL 17 (port 5433, `inception` veritabanı).
  Gerekçe: 42.6'nın gömülü HSQLDB'si sıfır veritabanında Liquibase FK
  hatasıyla açılmıyor; ayrıntı `docs/inception.md`. Ortak sunucu
  çıkarsa aynı sürüm ve proje dışa aktarımlarıyla taşınır.

- **INCEpTION bırakıldı (Barış, 2026-12-22):** etiketleme `src/annotate/` altındaki yerel sayfayla yapılır; kurulum, ortak
  sunucu ve hesap gerekmez. INCEpTION belgeleri ve betikleri yedek olarak durur.

## Açık sorular

- [ ] TİTCK KT metinlerinin yeniden dağıtım koşulu (B; 2026-12-22'de A'dan devralındı) — araştırma yapıldı, yazılı teyit bekleniyor (aşağıya bak)
- [ ] BioBERTurk lisansı: model sayfasında yok, yazarlara sorulacak (C)
- [ ] Kapalı LLM API bütçesi (C)
- [ ] Kod lisansı (öneri: MIT) ve veri lisansı (ekip kararı)

## Lisans — TİTCK yeniden dağıtım (2026-12-21, A)

- titck.gov.tr'de genel kullanım koşulu/telif sayfası yok; KÜB/KT portalında açık hüküm bulunamadı.
- ÜTS lisans sözleşmesi içeriğin izinsiz kopyalanmasını yasaklıyor → kurumun tutumu kısıtlayıcı.
- KT metni MAH (ruhsat sahibi) tarafından yazılır; kamuya açık olması yasal zorunluluk ama telif durumu gri.
- **Karar:** Yazılı teyit gelene kadar varsayılan yayın biçimi (b): yalnız etiketler + URL + metni indirip hizalayan betik. Tam metinli biçim (a) yalnız yazılı onayla. Ayrıntı ve CİMER soru taslağı: `docs/yayin_secenekleri.md`.

## Çalışma düzeni (2026-12-22)

- **Yeni çalışma düzeni (2026-12-22, C):** A ve B şu an çalışamıyor; işi Barış ve yapay zekâ asistanı Koç (Claude) yürütüyor, A ve B KT aşamasına sonradan katılacak. Test seti yalnız insan eliyle etiketlenir. Koç yalnız havuza ön etiket koyar; KT başına kaynak (`elle`, `denetlenmis`, `model`) tutulur, ana deneyler `model` KT'lerini kullanmaz. Sıra: `docs/pr_plani.md`.
- **Havuz taslağı insan denetimi olmadan kullanılıyor (Barış, 2026-12-24):** A'nın gönderdiği 37 KT'de KT başına ortalama
  28 saniye harcanmış; 1.279 taslak etiketten 1'i silinmiş, 99 etiket eklenmiş ve bunların çoğu kılavuza aykırı ("yan etkiler",
  "yardımcı maddeler", "doz" gibi). Barış yeniden denetim yerine taslakla devam etmeyi seçti. A'nın değişiklikleri kullanılmadı,
  37 KT'nin kaynağı `model` oldu. Bu karar "ana deneyler `model` KT'lerini kullanmaz" kuralının (2026-12-22) yerine geçer.
  Veri kartında ve makalede açıkça yazılır.
- **Veri sürümü v1 (2026-12-24):** `src/data/build_dataset.py`; test 30 KT / 930 varlık, havuz 49 KT / 1.733 varlık. KT0130 metni
  bozuk olduğu için dışarıda. Tutarlılık taraması yalnız her kümenin kendi içinde yapıldı (havuz 31, test 21 yüzey); havuzdakilerin çoğu
  bağlamdan geldiği için etiket değiştirilmedi.
