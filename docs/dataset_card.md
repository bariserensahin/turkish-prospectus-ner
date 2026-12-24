# Veri kartı — TrProspNER (TASLAK, v1.0 öncesi)

> Durum: TASLAK. Etiketleme ve `data-v1.0` dondurma tamamlanınca güncellenecek.
> Yayın biçimi TİTCK lisans kararına bağlı: `docs/yayin_secenekleri.md`.
> Bu kart Datasheets for Datasets (Gebru ve ark., 2018) yapısını izler.

## Motivasyon

Türkçe ilaç (kullanma talimatı) metninde açık, elle etiketlenmiş NER veri seti
yoktur. Proje, az veriyle (few-shot) varlık tanıma için küçük ama kaliteli bir
türkçe tıbbi NER veri seti ve aynı protokolün hukuk alanında (TLNER) tekrarlandığı
bir benchmark üretir.

## Bileşimi

- **Kaynak:** TİTCK onaylı Kullanma Talimatı (KT) PDF'leri, titck.gov.tr/kubkt
  portalından. 170 aday KT'den 165'inde metin katmanı var (5'i taranmış,
  elendi). Her KT tek etkin maddeli üründür; 14 ATC ana grubundan dengeli,
  tohum 42 ile seçilmiştir (`data/selection/selected_kt.csv`).
- **Birim:** cümle ya da madde işaretli öğe; KT'lerin standart 5 bölümü
  (nedir/ne için, dikkat, nasıl kullanılır, yan etkiler, saklama) birimlere
  `section` alanı olarak eklenmiştir.
- **Örnekleme:** her KT'den bölüm kotalarına göre 18 birim
  (`annotation_units_v2.json`): ~936 test / ~2.034 havuz birimi. Test/havuz
  bölmesi KT düzeyindedir (`split_v2.json`), dondurulmuştur.
- **Etiketler:** 10 tür, BIO (IOB2): `ILAC`, `ETKIN_MADDE`, `HASTALIK`,
  `YAN_ETKI`, `DOZ`, `SIKLIK_SURE`, `YOL`, `FORM`,
  `YARDIMCI_MADDE`, `TEDAVI`. Kılavuz:
  `guidelines/kilavuz.md` (sürümlü).
- **Boyut:** 80 KT, ~1.440 birim etiketlenir: 30 test KT'si (540 birim) ve 50 havuz KT'si (900 birim).
  `v1`'de etiketlenmeyen birimler ve metni bozuk KT0130 çıkınca test 537 birim / 930 varlık, havuz 49 KT / 881 birim /
  1.733 varlık (`data/splits/data_v1.json`).
  Kalan 22 test ve 63 havuz KT'si yedektir. Tam korpus ~24.800 birim.

## Toplama süreci

Etiketleme yerel bir sayfada yapılır (`src/annotate/`). 30 test KT'sinin 15'ini iki kişi bağımsız etiketler;
farkları bir LLM (Claude Opus 5.6) kılavuza göre çözdü; iki kişinin aynı verdiği etiketlere dokunmadı. Kalan 15'i tek kişinin etiketidir. Test KT'leri LLM ön
etiketlemesi **olmadan** elle etiketlendi; ilk etiketler yedeklendikten sonra aynı LLM tek kişinin 15 KT'sinde 108
değişiklik yaptı. LLM'in kararlarını insan denetlemedi; 30 KT'nin hepsi `elle_yz`tir. Kişilerin ilk sürümleri saklanır ve
sonuçlar onlarla da verilir. Havuzun 13 KT'si `denetlenmis`, 36'sı `model`dir (`assignments.csv`): bu 36 KT'yi aynı LLM etiketledi. Bir kişi taslağa
baktı, ama KT başına ortalama 28 saniye ayırdı ve eklediği 99 etiketin çoğu kılavuza uymuyordu; değişiklikleri kullanılmadı ve bu
KT'ler insan denetiminden geçmiş sayılmaz.
Uyum: çiftler arası katı span F1, atlama kontrolünden önceki etiketlerle (`reports/agreement.md`).

## Ön işleme / temizlik

`pdftotext` ile metin çıkarımı; sayfa numaraları, satır sonu tireleri ve
sayfa üst/alt bilgileri temizlenir; tekrar eden kalıp cümleler derlemde en çok
3 kez kalır. Tokenizasyon: boşluk + noktalama; kesme işaretli ek ayrı token
ve her zaman `O`.

## Kullanım alanları

Akademik araştırma: az veriyle NER benchmark'ı, Türkçe biyomedikal NLP,
etiketleme kılavuzu örneği. **Ticari kullanım yok** (TİTCK metinlerinin
yeniden dağıtım koşulu yazılı teyit bekliyor; varsayılan biçim etiketler +
indirme betiği).

## Dağıtım

- **Biçim (b) — varsayılan:** etiketler (`{"id","tags"}`), birim kimlikleri,
  seçim listesi ve metni indirip hizalayan betik (`run_data_pipeline.py` +
  `import_annotations.py`). Metin depoya girmez.
- **Biçim (a) — yalnız yazılı onayla:** tam metinli `corpus.jsonl`.
- Hugging Face veri kartı ve Zenodo DOI yayınlanınca linkler buraya eklenecek.

## Sınırlamalar

- Düz BIO süreksiz varlıkları gösteremez (kılavuzda kural, makalede kısıt).
- Tek alt tür metin (hasta dili KT); hekim dili KÜB ayrıca değerlendirilebilir.
- ~7 KT'de bölüm tespiti kısmen eksik (kaynak belge hatası/bozuk kodlama);
  `section` alanı bu KT'lerde güvenilmez, metin etiketlenebilir.
- LLM değerlendirmelerinde veri kirlenmesi riski (testin bir alt kümesi
  yeni ruhsatlı ilaçlardan seçilir — B'nin `contamination_v1.json`'u).
- `date_ruhsat` sütunu yaklaşık eşleşmeyle doludur (106/170); kesin alan
  `date_kt`'dir.

## Etik değerlendirme

Hasta verisi yok; kamuya açık ilaç belgeleri. Kişisel veri içermez.
Etiketleyiciler akademik gönüllülerdir; hakem (LLM) kararları kayıtlıdır.
