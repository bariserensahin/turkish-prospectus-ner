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

## Etiket şeması (taslak, pilotla kesinleşir)

`ILAC`, `ETKIN_MADDE`, `HASTALIK`, `YAN_ETKI`, `DOZ`, `SIKLIK_SURE`, `YOL`, `FORM` — tanımlar ve sınır kuralları `guidelines/kilavuz.md`.

### Açık şema soruları — B'nin pilot karar taslakları (2026-12-21, açılış toplantısında kesinleşecek)

Kaynak: 10 havuz prospektüsünde (KT0001, KT0014, KT0027, KT0040, KT0052, KT0076, KT0123,
KT0136, KT0147, KT0159; 180 birim) tek etiketleyici pilotu; etiketler yerel, depoya girmiyor.

1. Yardımcı maddeler (sorbitol, gliserol, parabenler…) → `O` (yalnız etkin madde `ETKIN_MADDE`).
2. Laboratuvar bulguları ("karaciğer enzimlerinde artış") yan etki bağlamında → `YAN_ETKI`; izlem talimatında → `O`.
3. Kısaltma ve açılımı ("KOAH (kronik tıkayıcı akciğer hastalığı)") → iki ayrı varlık, aynı tür.
4. Genel organ/alan başlıkları ("Kalp sorunları:") → `O`; somut etki başlıkları → `YAN_ETKI`.
5. Göndermeler ("bu ilaç", "ilacınız") → `O` (v0 kuralı korunuyor).
6. Yan etki sıklığı ifadeleri ("10 hastanın 1'inde", "yaygın") → `O`; `SIKLIK_SURE` yalnız kullanım sıklığı/süresi.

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
