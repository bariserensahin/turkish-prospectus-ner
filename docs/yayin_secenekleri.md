# Yayın biçimi seçenekleri — TİTCK KT metinleri

Tarih: 2026-12-21 · Sorumlu: B (2026-12-22'den beri; ilk sürüm A, PR `a/lisans`)

## Araştırma özeti

- titck.gov.tr genel bir "kullanım koşulları" ya da telif sayfası yayınlamıyor;
  KÜB/KT portalında (titck.gov.tr/kubkt) metinlere erişim koşuluna dair açık
  hüküm bulunamadı.
- Buna karşılık TİTCK'nın Ürün Takip Sistemi (ÜTS) son kullanıcı lisans
  sözleşmesi, site içeriğinin "izinsiz olarak kısmen veya tümüyle
  kopyalanmasını" yaptırıma bağlanabilir ihlal sayıyor ve "TİTCK tarafından
  açıkça izin verilmeyen bilgi ve belgelerin alınmasını" yasaklıyor. Bu
  hüküm ÜTS'ye özgü ama kurumun korumacı yaklaşımını gösteriyor.
- KT metinleri hukuken kamuya açık olması gereken düzenleyici belgelerdir
  (Beşeri Tıbbi Ürünlerin Ambalaj Bilgileri, Kullanma Talimatı ve Takibi
  Yönetmeliği); ancak metnin yazarı ruhsat sahibidir (MAH), yani metin
  büyük olasılıkla eser niteliği taşır. "Resmî belge" istisnası tartışmalıdır.
- Sonuç: açık hüküm yok + kurumun genel tutumu kısıtlayıcı → varsayılan
  yayın biçimi **(b)**.

## Seçenekler

### (a) Tam metinli veri seti

`corpus.jsonl` + etiketler olduğu gibi yayınlanır (CC BY ya da benzeri).
Risk: TİTCK itiraz ederse veri seti yayından çekilmek zorunda kalır; bu,
makalenin ana katkısını riske atar.

### (b) Etiketler + indirme/hizalama betiği (varsayılan)

Yalnız bizim ürettiğimiz veriler yayınlanır:

- `selected_kt.csv` (ilaç listesi ve URL'ler — zaten depoda)
- `annotation_units_v*.json`, `split_v*.json` (birim kimlikleri)
- Etiketli çıktılar: `{"id", "tags"}` biçiminde BIO etiketleri (tokensuz;
  metin yok)
- `src/data/` hattı: herkes `run_data_pipeline.py` ile aynı metni üretir,
  `import_annotations.py` etiketleri birim kimliklerine eşler

Bu biçimde yayınlanan "veri seti" aslında etiketler + üretim tarifidir;
metin TİTCK'dan her kullanıcı tarafından indirilir. Etiketler bizim
eserimizdir, metin değil — risk en aza iner. Dezavantaj: kullanıcının
`pdftotext` sürümü bizimkiyle aynı metni üretmezse hizalama bozulabilir;
bu yüzden birim kimliği metin özeti (sha1) içerir ve betik uyuşmazlıkta
hata verir.

## Yazılı teyit (ekip işi)

Açık hüküm olmadığı için TİTCK'ya bilgi edinme (CİMER) ya da doğrudan
kurum yazışmasıyla sorulması planlandı. Sorulacak soru taslağı:

> "Beşeri tıbbi ürün Kullanma Talimatı PDF'lerinin metinlerinin akademik
> araştırma amaçlı bir NER veri setinde (BIO etiketleriyle) yeniden
> dağıtılmasına ya da yalnız etiketlerin ve metni indiren betiğin
> yayımlanmasına izin var mıdır?"

Cevap gelirse `DECISIONS.md`'ye işlenir; (a) onaylanırsa tam metinli sürüm
ek olarak çıkar, onaylanmazsa/gelmezse (b) ile devam edilir.
