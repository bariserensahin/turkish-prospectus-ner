# Etiketleme ve yol haritası

Tarih: 2026-12-22 · main `228a370` · Hazırlayan: C (Barış)

Kod tarafı etiketlemeye hazır: veri hattı, INCEpTION dosyaları, içe aktarma, uyum ölçümü ve dört model
ailesinin deney hattı main'de; 31 test geçiyor. Sıradaki iş **insan eliyle etiketleme**. Bu dosya, etiketlemenin
nasıl yapılacağını ve bundan sonraki bütün işleri sırasıyla branch ve PR olarak verir.

Sıra altı aşamadır; her aşama bir öncekinin kapısı geçilmeden başlamaz:

| Aşama | İş | Kapı (geçme ölçütü) |
| --- | --- | --- |
| 1 | Hazırlık: ortam, INCEpTION, açık PR'lar | Herkesin korpusu depoyla aynı; INCEpTION'da 165 KT, roller ve atamalar hazır |
| 2 | Pilot uyumu (20 KT, A ve B) | Pilotta katı span F1 ≥ 0,80; kılavuz v1 main'de |
| 3 | Ana etiketleme: önce 52 test KT'si, sonra havuz | Test seti bitti, hakem kararları tamam |
| 4 | Kalite ve dondurma | Çift etiketli testte F1 ≥ 0,80; her türde ≥ 100 varlık ya da yazılı birleştirme kararı; `data-v1.0` etiketi |
| 5 | Prospektüs deneyleri ve hata analizi | Dört ailenin sonuç tablosu, anlamlılık testleri, hata kategorileri |
| 6 | Yayın | Veri seti ve kod DOI ile atıf yapılabilir; makale taslağı tam |

C'nin TLNER işleri (açık Türkçe LLM, XLM-R, GLiNER ince ayarı) etiketlemeyi beklemez; 2–4. aşamalarla paralel yürür.

**Görev dağılımı (2026-12-22):** A'nın kalan teknik ve yayın işleri B'ye geçti: INCEpTION kurulumu ve yönetimi,
ön etiket betiği, K alt kümeleri, yayın, TİTCK yazışması ve makalenin veri seti bölümü. A'da kalanlar: pilotta
ikinci etiketleyicilik, ana etiketlemedeki payı, B–C KT'lerinde hakemlik ve B'nin PR'larını gözden geçirme.
Pilotu iki ayrı kişi etiketlemek zorunda olduğu için A'nın pilotu B'ye geçemez; A yapamazsa C yapar. Atama tablosu
(`assignments.csv`) değişmedi.

---

## 1. Değişmez kurallar

1. **Altın etiket insan elinden çıkar.** Benchmark modelleri (LLM'ler dahil) insan etiketine karşı ölçer; model
   üretimi etiket altın olursa LLM karşılaştırması döngüsel olur. Model yalnız havuzda ön etiket olabilir
   (bölüm 2.6), test setinde hiçbir aşamada kullanılmaz.
2. **Bağımsızlık.** Çift etiketlenen KT'de iki etiketleyici birbirinin etiketini görmeden çalışır; uyum, hakem
   kararından **önce** ölçülür ve öyle raporlanır.
3. **Tek kaynak metin.** Herkes aynı korpusla çalışır: xpdf `pdftotext` 4.06 ve `annotation_units_v2.json`.
   Farklı çıkarıcı farklı birim kimliği üretir ve içe aktarma durur.
4. **Uyum ölçütü katı span F1'dir**, kappa değil: NER'de "etiketsiz token" sayısı tanımsızdır ve kappa
   dengesiz dağılımda şişer ([Hripcsak ve Rothschild 2005](https://pmc.ncbi.nlm.nih.gov/articles/PMC1090460);
   [Text Annotation Handbook](https://arxiv.org/pdf/2310.11780)). Tek sayı yerine güven aralığı ve anlaşmazlık
   türleri raporlanır ([2026 ölçüt rehberi](https://arxiv.org/html/2603.06865)).
5. **Metin depoya girmez.** Dışa aktarımlar, `data/annotated/`, anlaşmazlık CSV'leri git dışı; depoda yalnız
   kimlik listeleri, betikler ve özet raporlar.
6. **main'e doğrudan iş girmez.** Her iş bir branch ve PR; başka bir ekip üyesi gözden geçirir (bölüm 4).

---

## 2. Etiketleme nasıl yapılır

Ekran ekran anlatım: [etiketleme rehberi](etiketleme_rehberi.md).

### 2.1 Ortam (herkes, bir kez; sonra her `git pull`'dan sonra son adım)

```powershell
pdftotext -v                                   # 4.06 (xpdf) olmalı; değilse README'deki kurulum
python run_data_pipeline.py --from download    # ilk kez; sonra:
python run_data_pipeline.py --from corpus      # her pull'dan sonra (korpus + INCEpTION dosyaları)
git status                                     # temiz olmalı: data/splits/ altında değişiklik yok
```

Kontrol: `data/annotation/inception_import/` altında 165 dosya, her birinde 18 blok (`inception_manifest_v2.json`
ile aynı). B'nin korpusunda 57 kimlik uyuşmazlığı bildirildi; B bu adımı tamamlamadan etiketlemeye devam etmez.

### 2.2 INCEpTION kurulumu (B, manager)

- **Ortak sunucu** önerilir (`docs/inception.md`): curation ekranı iki etiketleyicinin aynı KT'deki etiketlerini
  yan yana gösterir; uyuşanları otomatik birleştirir, farklılıkları hakeme bırakır
  ([INCEpTION kullanıcı kılavuzu](https://inception-project.github.io/releases/32.1/docs/user-guide.html)).
  Sunucu çıkmazsa yerel kurulum + dışa aktarımları elle toplama (aynı belgede alternatif yol).
- **Sürüm sabitlenir** ve `DECISIONS.md`'ye yazılır; yükseltmede dışa aktarım biçimi değişebilir.
- **Proje:** tek katman (Named Entity), 8 etiket birebir şu yazımla: `ILAC`, `ETKIN_MADDE`, `HASTALIK`,
  `YAN_ETKI`, `DOZ`, `SIKLIK_SURE`, `YOL`, `FORM`.
- **Öneri modülleri (recommenders) kapalı.** INCEpTION etiketlerden öğrenip gri öneriler gösterebilir; bu bir
  çeşit ön etikettir ve bölüm 2.6'daki karar verilmeden açılmaz, test KT'lerinde hiç açılmaz.
- **Roller:** herkes annotator; B manager ve curator. B yönetici olarak A'nın etiketlerini açabilir; pilot
  bitip uyum ölçülene kadar **açmaz** (kural 2).
- **İçe aktarma:** `inception_import/test/` ve `pool/` klasörleri, biçim CoNLL 2002. Sonuç 165 doküman
  (52 test + 113 havuz).
- **Atama (statik):** `data/annotation/assignments.csv`'deki her KT, `etiketleyici1` ve varsa `etiketleyici2`
  sütunundaki kişiye atanır; pilot KT'leri (`pilot_v1.txt`) A ve B'ye. Statik atamada bir doküman, atanan
  herkes bitirdiğinde ya da kilitlediğinde curation'a hazır olur (kılavuz, *Workload management*).
- **Doğrulama:** üç kişi kendi listesini görüyor; bir test dosyasına birkaç etiket konup dışa aktarıldığında
  `python src/data/import_annotations.py` hatasız geçiyor.

### 2.3 Pilot (20 KT, A ve B)

1. A ve B, `pilot_v1.txt`'deki 20 havuz KT'sini (360 birim) **birbirinden habersiz** etiketler. A yapamazsa yerine C geçer; iki kopyayı aynı kişi etiketleyemez. Her KT için
   harcanan dakika `data/annotation/progress.csv`'ye yazılır; ana etiketleme takvimi bu ölçümle kurulur.
2. Proje zip'i `python src/data/unpack_inception.py pilot.zip --out data/annotation/exports/pilot` ile kişi
   klasörlerine ayrılır (git dışı).
3. Uyum: `python src/eval/agreement.py --a data/annotation/exports/pilot/a --b data/annotation/exports/pilot/b`
   → `agreement_summary.md` (F1, güven aralığı, anlaşmazlık kategorileri) ve `disagreements.csv`.
4. Anlaşmazlıklar üç türe ayrılır: **sınır** (aynı tür, farklı uçlar), **tür** (aynı uçlar, farklı tür),
   **kaçırma** (yalnız bir tarafta). En sık 10 anlaşmazlık için kılavuza kural ya da örnek eklenir.
5. Üç kişilik anlaşmazlık toplantısı; kararlar kılavuz v1'e sürüm notuyla. Kısaltma, gönderme, sınıf adları gibi
   kararlar zaten v0.1'de taslak; toplantı onları kesinleştirir.
6. **Kapı:** F1 ≥ 0,80. Tutmazsa 10 yeni havuz KT'siyle ikinci pilot ve kılavuz v1.1. Yayımlanmış çalışmalar
   pilot ve yinelemeli kılavuzu öneriyor ama çoğu yalnızca anıyor ([591 veri seti makalesi
   taraması](https://aclanthology.org/2024.cl-3.1.pdf)); bizim raporumuz pilotun sayısını da verir.

### 2.4 Ana etiketleme

- **Önce test seti:** 52 test KT'si (932 birim, ~14 bin token) bitmeden havuza geçilmez; benchmark'ın çekirdeği
  odur. Sonra havuz: 113 KT (2.033 birim, ~32 bin token).
- **Pay (atama tablosundan):** A 58 KT-etiketleme + 13 hakemlik, B 55 + 9, C 61 + 7. KT başına 18 birim; kişi
  başına ~1.000 birim.
- **Atlanan birimler:** `data/splits/skip_units.json`'daki 5 birim (e-imza altbilgisi, bozuk metin) boş bırakılır.
  Altbilgisi gerçek cümleye yapışmış birimlerde altbilgi token'ları `O`.
- **Haftalık döngü:** 30 dakikalık toplantı; `progress.csv` güncellenir (küçük PR, bölüm 3); yeni zor örnekler
  kılavuzun "Zor örnekler" tablosuna. Kılavuz değişirse küçük sürüm (v1.x) ve etkilenen eski etiketler için
  düzeltme listesi.
- **Haftalık kendi kendine tarama:** `python src/eval/consistency.py` aynı yüzeyin farklı etiketlenmesini listeler;
  bağlama bağlı farklar (endikasyonda `HASTALIK`, yan etki listesinde `YAN_ETKI`) hata değildir.

### 2.5 Çift etiketleme ve hakem

- Şu an 29/52 test KT'si çift etiketli (havuzda çift yok). Plan "test öncelikli %20"ydi; testin tamamının çift
  etiketlenmesi test etiket kalitesini doğrudan ölçmeyi sağlar. **Karar (B, `b/atama-v1.1`):** kalan 23 test KT'si
  de çift etiketlensin mi? Maliyet: kişi başına ~8 KT daha.
- Curation INCEpTION'da: uyuşan etiketler otomatik birleşir; farkları hakem çözer. Hakem rotasyonu: A–B → C,
  B–C → A, A–C → B; kimse kendi KT'sinin hakemi olmaz.
- Raporlanan uyum **hakemden önceki** kişisel dışa aktarımlardan hesaplanır (MasakhaNER'de de böyle:
  [Adelani ve ark. 2022](https://arxiv.org/pdf/2210.12391)).

### 2.6 Ön etiketleme kararı (yalnız havuz, isteğe bağlı)

Kanıt karışık; varsayılan ön etiketsiz başlamak:

| Seçenek | Kanıt | Risk |
| --- | --- | --- |
| Ön etiket yok | Altın standart; pilotta ölçülen hız referans olur | Yavaş |
| Sözlük ön etiketi (`run_dictionary.py`, yalnız `ILAC`/`ETKIN_MADDE`) | Klinik NER'de sözlük ön etiketi önyargı yaratmadan inceleme süresini %13,9–21,5 azalttı ([Lingren ve ark.](https://pmc.ncbi.nlm.nih.gov/articles/PMC3994857)) | Düşük: iki türle sınırlı, sözlük yüzey eşleşmesi |
| LLM ön etiketi | Bir çalışmada insan çabası belirgin azaldı ([Goel ve ark. 2023](https://arxiv.org/abs/2312.02296)); başka birinde uyum arttı ama süre azalmadı ([AnnoHID, ACL Demo 2026](https://aclanthology.org/2026.acl-demo.67.pdf)) | Çapalama önyargısı: insan öneriye fazla yaslanır ([Bias in the Loop](https://arxiv.org/html/2509.08514v1)); LLM'ler insandan %30–90 fazla varlık işaretliyor ([UNER v2](https://arxiv.org/pdf/2604.12744)) |

Öneri: test seti bittikten sonra hız yetmiyorsa **sözlük ön etiketi**, yalnız havuzda. Önce 5 havuz KT'sinde
deneme: aynı KT'yi biri ön etiketli, biri ön etiketsiz etiketler; F1 ve süre karşılaştırılır. Karar, model ve
hangi KT'ler `DECISIONS.md`'ye; makalede belirtilir.

### 2.7 Kalite ve dondurma

`reports/agreement.md` (çift etiketli KT'lerde genel ve tür bazında F1, güven aralığıyla), bütün hakem kararları,
`consistency.py` taraması, `reports/label_stats.md` (tür başına varlık sayısı, ortalama uzunluk, bölüm dağılımı).
Bir türde 100'den az varlık varsa birleştirme (ör. `YOL` + `FORM`) ya da hedefli ek etiketleme; karar yazılı.
Sonunda `data-v1.0` git etiketi; sonradan bulunan hata `v1.1` olarak ayrı yayımlanır.

---

## 3. Sıralı branch ve PR planı

"İş" yazan satırlar PR değildir; çıktıları ilgili PR'a girer. Branch adı `<kişi>/<konu>`.

### Aşama 1 · Hazırlık (şimdi)

| # | Branch | Sahibi | İçerik | Bekler | Geçme ölçütü |
| --- | --- | --- | --- | --- | --- |
| 1 | `b/kirlenme` (#19, düzeltme) | B | "şüpheli" alanları `temiz_ruhsat` / `temiz_sadece_kt_tarihi`: ruhsatı kesimden sonra olan KT'yi model görmemiştir, yani temizdir. Kesim tarihi C'nin seçtiği modele göre | C'nin LLM seçimi (#9) | Alan adları ve açıklama doğru; kesim tarihi kaynağıyla |
| 2 | İş: B'nin ortamı | B (C yardım) | Bölüm 2.1 | — | Manifest v2 ile 0 uyuşmazlık |
| 3 | `b/pilot-etiket` (#20, yeniden) | B | Etiketlerin kaynağı PR açıklamasında. Model üretimiyse kapatılır; insan eliyle etiketlenen pilot yeni PR'la gelir. Hacim tablosu içe aktarılmış dosyadan; etiketler `.py` içinde değil, yalnız CoNLL dışa aktarımında | 2 | Etiketler insan eliyle; tablo `import_annotations.py` çıktısıyla tutuyor |
| 4 | `b/inception-v2` | B | `docs/inception.md`: sunucu kararı, sabit sürüm, recommender'lar kapalı, statik atama adımları, kişisel dışa aktarımın nasıl alındığı (pilotta doğrulanır); `DECISIONS.md` | 2 | Üç kişi giriş yapıp kendi listesini görüyor; deneme dışa aktarımı içe aktarmadan geçiyor |
| 5 | `c/uyum-raporu` | C | `agreement.py`'ye KT düzeyinde bootstrap güven aralığı ve `disagreements.csv`'ye anlaşmazlık türü sütunu (sınır / tür / kaçırma) | — | Testler; örnek dışa aktarımda CI ve tür sayıları |
| 6 | `c/labels-prosp` | C | `configs/labels_prosp.json`: 8 türün Türkçe/İngilizce adı ve bir satırlık tanımı (önce v0.1'den, kılavuz v1'den sonra güncellenir) | — | GLiNER ve LLM `--data prosp` ile çalışıyor |

### Aşama 2 · Pilot uyumu

| # | Branch | Sahibi | İçerik | Bekler | Geçme ölçütü |
| --- | --- | --- | --- | --- | --- |
| 7 | İş: pilot etiketleme | A (yapamazsa C), B | Bölüm 2.3 adım 1–2, süre kaydıyla | 2, 4 | 2 × 360 birim, içe aktarma hatasız |
| 8 | `b/kilavuz-v1` | B | Bölüm 2.3 adım 3–5; `reports/pilot_agreement.md`; kılavuz v1; alan uzmanıyla bir saatlik oturum (`YAN_ETKI`–`HASTALIK`) | 7 | F1 ≥ 0,80 (yoksa ikinci pilot, v1.1) |
| 9 | Karar: açık LLM | C | Turkish-Gemma-9b mi, Trendyol-LLM-8B mi; eğitim kesim tarihi B'ye (#1) | — | `DECISIONS.md`'de |

### Aşama 3 · Ana etiketleme

| # | Branch | Sahibi | İçerik | Bekler | Geçme ölçütü |
| --- | --- | --- | --- | --- | --- |
| 10 | `b/atama-v1.1` | B | Kalan 23 test KT'sinin çift etiketi kararı (2.5); ön etiket kararı (2.6); `assignments.csv` güncel | 8 | Karar ve tablo main'de |
| 11 | İş: test seti | Herkes | 52 test KT'si; haftalık `b/ilerleme-<hafta>` PR'ı (`progress.csv`) | 10 | Test KT'lerinin hepsi "bitti", curation tamam |
| 12 | `b/kilavuz-v1.x` (gerektikçe) | B | Yeni kural + etkilenen etiketler için düzeltme listesi | — | Sürüm notu ve liste |
| 13 | `b/on-etiket` (yalnız karar çıkarsa) | B | Sözlük tahminlerini INCEpTION'a ön etiket olarak yüklenecek CoNLL'e çeviren betik; 5 KT'lik deneme sonucu | 10, 11 | Deneme raporu; yalnız havuz KT'leri |
| 14 | İş: havuz | Herkes | 113 havuz KT'si | 11 | Havuz KT'lerinin hepsi "bitti" |

### Aşama 4 · Kalite ve dondurma

| # | Branch | Sahibi | İçerik | Bekler | Geçme ölçütü |
| --- | --- | --- | --- | --- | --- |
| 15 | `b/kalite-v1` | B | Bölüm 2.7; `data-v1.0` etiketi | 14 | Aşama 4 kapısı |

### Aşama 5 · Deneyler ve hata analizi

| # | Branch | Sahibi | İçerik | Bekler | Geçme ölçütü |
| --- | --- | --- | --- | --- | --- |
| 16 | `b/kshot-prosp` | B | `python src/data/make_kshot.py --data prosp`: 30 alt küme + doğrulama tablosu | 15 | Her dosyada her tür ≥ K ya da raporda açıklama |
| 17 | `c/prosp-matris` | C | BERTurk, XLM-R (ve lisans çıkarsa BioBERTurk) 35'er koşu; GLiNER K = 0 ve ince ayar; LLM K = 0/5/10; sözlük; kirlenme alt kümesinde ayrı F1 | 6, 16 | Dört ailenin tablosu ve öğrenme eğrisi |
| 18 | `c/anlamlilik` | C | Aileler arası eşleştirilmiş bootstrap (Holm düzeltmesi), kesişen K tablosu; B'ye K = 10 ve tam veri tahminleri | 17 | Bütün karşılaştırmalar CI ve p ile `reports/`'ta |
| 19 | `b/hata-analizi` | B (C ile) | 50 LLM çıktısının eşlemesini elle denetle; her aileden 100 hata; `reports/error_analysis.md` | 18 | Her aile için kategori tablosu |

### Paralel · C'nin TLNER işleri (etiketlemeyi beklemez)

| # | Branch | İçerik | Geçme ölçütü |
| --- | --- | --- | --- |
| P1 | `c/llm-acik` | Seçilen açık LLM ile TLNER'in 189 cümlesinin tamamında K = 0/5/10; `num_ctx` bütün koşularda 4096 sabit | 3 koşu tam testte, bağlam taşması yok |
| P2 | `c/xlmr-matris` | XLM-R base ile 35 koşu (`run_matrix.py`) | Öğrenme eğrisi BERTurk ile birlikte |
| P3 | `c/gliner-ft` | GLiNER ince ayarı K = 5/10/20/50 × 5 tohum, sabit hiperparametre | Zero-shot ile anlamlılık testi |

### Aşama 6 · Yayın

| # | Branch | Sahibi | İçerik | Bekler | Geçme ölçütü |
| --- | --- | --- | --- | --- | --- |
| 20 | `b/yayin-v1` | B | Veri kartını gerçek sayılarla tamamla; lisans kararına göre etiket + hizalama betiği; `LICENSE` (kod ve veri ayrı); `git log` metin ve anahtar taraması; GitHub release + Zenodo DOI | 15, TİTCK cevabı | DOI ile atıf |
| 21 | `c/makale`, `b/makale` | C, B | C: deney düzeneği, sonuçlar, tartışma. B: veri seti, etiketleme süreci, uyum, hata analizi. A okur ve düzeltir | 18, 19 | Taslak tam |

---

## 4. Branch ve PR kuralları

- Her branch `main`'den açılır; uzun süren branch'e `git merge origin/main` ile güncellenir (rebase yok,
  geçmiş paylaşılıyor).
- Bir PR tek konu. Açıklama şablonu: **Ne değişti · Nasıl çalıştırılır · Hangi sonuç üretildi · Nasıl
  doğrulandı**.
- Kod değişikliği testsiz girmez: `python -m pytest -q tests` geçmeli.
- Metin içeren dosya, `.env` ya da API anahtarı commit'lenmez; `data/splits/` altındaki donmuş dosyalar
  değiştirilmez (gerekirse yeni sürüm `v3`).
- PR'ı yazanın dışında bir kişi gözden geçirir (B'ninkileri A ya da C, C'ninkileri B ya da A); birleştirme "merge commit" ile.
- Veri sürümleri git etiketidir (`data-v1.0`); deney sonuçları hangi etiketle üretildiğini `metrics.json`'da taşır.

## Kaynaklar

- [INCEpTION kullanıcı kılavuzu](https://inception-project.github.io/releases/32.1/docs/user-guide.html): curation, workload management, agreement, recommenders
- [Hripcsak ve Rothschild, JAMIA 2005](https://pmc.ncbi.nlm.nih.gov/articles/PMC1090460) · [Text Annotation Handbook](https://arxiv.org/pdf/2310.11780) · [Uyum ölçütü raporlama rehberi (2026)](https://arxiv.org/html/2603.06865)
- [Veri seti kalite yönetimi taraması (Computational Linguistics 2024)](https://aclanthology.org/2024.cl-3.1.pdf) · [MasakhaNER 2.0](https://arxiv.org/pdf/2210.12391)
- [Lingren ve ark., sözlük ön etiketi](https://pmc.ncbi.nlm.nih.gov/articles/PMC3994857) · [Goel ve ark., LLM ön etiketi](https://arxiv.org/abs/2312.02296) · [AnnoHID](https://aclanthology.org/2026.acl-demo.67.pdf) · [Bias in the Loop](https://arxiv.org/html/2509.08514v1) · [Universal NER v2](https://arxiv.org/pdf/2604.12744)
- Proje içi: [proje raporu](proje_raporu.md) · [DECISIONS.md](../DECISIONS.md) · [kılavuz](../guidelines/kilavuz.md) · [INCEpTION notları](inception.md)
