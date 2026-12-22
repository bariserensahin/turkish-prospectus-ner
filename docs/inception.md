# INCEpTION kurulum ve kullanım notları

> **Eski yöntem.** Etiketleme artık yerel sayfayla ve 10 türle yapılıyor: [etiketleme rehberi](etiketleme_rehberi.md),
> [güncel plan](pr_plani.md). Bu dosya INCEpTION'a dönülürse diye duruyor.

Sahibi: B (2026-12-22'de A'dan devralındı; PR `b/inception-v2`). Ekran görüntüleri ilk kurulumda eklenecek;
parola ve sunucu adresi gibi bilgiler **depoya girmez**.

## Altyapı kararı

**Öneri: ortak sunucu.** Tek INCEpTION kurulumu, üç kullanıcı; INCEpTION'ın
hazır "curation" (uzlaşma) ekranı çift etiketli dokümanlarda farkları yan
yana gösterir ve üçüncü kişi (hakem) kararını uygulayabilir. Yerel kurulumda
bu özellik için dışa aktarımları elle birleştirmek gerekir.

- Sunucu: üniversite sanal makinesi ya da ücretsiz katmanlı bir bulut
  makinesi yeterli. INCEpTION tek bir Java arşiviyle çalışır; ayrı veritabanı
  gerektirmez (gömülü H2; üretimde PostgreSQL de desteklenir).
- Alternatif (sunucu çıkmazsa): herkes yerelde çalışır, dışa aktarılan
  dosyalar ekip klasöründe (`data/annotation/exports/`, git dışı) toplanır,
  `agreement.py` ile uyum ölçülür, hakem kararları INCEpTION dışında
  uygulanıp yeniden dışa aktarılır. Bu yol daha zahmetlidir ama çalışır.

Karar kesinleşince bu dosyanın başına işlenir (DECISIONS.md).

**Durum (2026-12-22):** Ortak sunucu kararı hâlâ açık; şimdilik tek bir
yerel kurulum B'nin makinesinde çalışıyor (PostgreSQL backend, aşağıya
bak). A ve C bu adrese erişemiyorsa dışa aktarım dosya alışverişiyle
devam edilir — `agreement.py` akışı bozulmaz.

## Kurulum (ortak sunucu ya da yerel)

Gereksinim: **Java 21 veya üstü** (42.6 paketi Java 21 bildiriyor; `java -version` ile kontrol).
Makinede Java 8 kuruluysa sistem Java'sına dokunmadan portable JRE kullanılabilir:

```bash
# Temurin JRE 21 (Windows x64, zip) — kurulum gerektirmez
curl -L -o OpenJDK21.zip "https://api.adoptium.net/v3/binary/latest/21/ga/windows/x64/jre/hotspot/normal/eclipse"
# zip'i aç -> jdk-21.x-jre\bin\java.exe
```

```bash
# INCEpTION sürümü sabitlenir; yükseltmede dışa aktarım biçimi değişebilir
curl -L -o inception-42.6.jar "https://github.com/inception-project/inception/releases/download/inception-42.6/inception-app-webapp-42.6-standalone.jar"
java -jar inception-42.6.jar
```

- Web arayüzü varsayılan `http://localhost:8080` (sunucuda port açılır).
- İlk açılışta yönetici hesabı oluşturulur; parolalar depoya yazılmaz,
  ekip içi kanaldan paylaşılır.

### Veritabanı: gömülü HSQLDB yerine PostgreSQL (42.6'da bilinen hata)

42.6'nın gömülü HSQLDB'si **sıfır veritabanında açılmıyor**: Liquibase'ın
`foreignKeyConstraintExists` ön koşulu, aynı migrasyon çalışmasında az önce
oluşturulan karmaşık harfli FK adını (örn. `FKhjuy9y4fd8v5m3klig05ktofg`)
göremiyor → eski FK düşürülemiyor → `FK_username_authorities` değişimi
"constraint already exists on the set of columns" ile çöküyor. Bu hata
her temiz kurulumda tekrarlanabilir; HSQLDB dosyalarını silmek çözmez.

Çözüm: PostgreSQL kullanmak (sürücü jar içinde mevcut, INCEpTION Postgres'i
resmi olarak destekliyor — admin kılavuzunda "experimental" notu var ama
kurulum ve migrasyonlar sorunsuz geçti).

```bash
# Örnek: makinede PostgreSQL 17 kurulu, ayrı bir küme 5433 portunda
"C:\Program Files\PostgreSQL\17\bin\initdb.exe" -D <pgdata> -U postgres --auth=trust
"C:\Program Files\PostgreSQL\17\bin\pg_ctl.exe" -D <pgdata> -o "-p 5433" start
"C:\Program Files\PostgreSQL\17\bin\psql.exe" -h localhost -p 5433 -U postgres -c "CREATE DATABASE inception;"
```

`%USERPROFILE%\.inception\settings.properties` (parola depoya girmez;
trust auth'lu yerel kümede parola boş bırakılabilir):

```properties
database.url=jdbc:postgresql://localhost:5433/inception
database.username=postgres
database.password=
database.driver=org.postgresql.Driver
```

Sonra `java -jar inception-42.6.jar` ile başlat. PostgreSQL süreci ayrı
tutulmalı; INCEpTION kapanınca veritabanı silinmez, proje verileri
`<pgdata>` içinde kalır.

### B'nin makinesindeki kurulum (2026-12-22 itibarıyla çalışıyor)

- Java: `C:\Users\Kani Can\tools\jdk21\jdk-21.0.13.1+2-jre\bin\java.exe`
- Jar: `C:\Users\Kani Can\tools\inception-42.6.jar`
- PostgreSQL kümesi: `C:\Users\Kani Can\tools\pgdata`, port **5433**,
  veritabanı `inception`, kullanıcı `postgres` (trust auth)
- Başlatma: `java.exe -jar inception-42.6.jar` (arka planda; ~45 sn'de hazır)
- Durdurma: konsol penceresini kapatmak ya da `pg_ctl -D <pgdata> stop`
  yalnız DB'yi durdurur — INCEpTION'ı önce kapat.

## Proje kurulumu

1. **Proje türü:** Named Entity Recognition (metin katmanı).
2. **Etiket seti (8 tür):** `ILAC`, `ETKIN_MADDE`, `HASTALIK`, `YAN_ETKI`,
   `DOZ`, `SIKLIK_SURE`, `YOL`, `FORM`. Etiket adları birebir bu yazımla;
   dışa aktarımda `B-`/`I-` önekleri eklenir.
3. **Kullanım kuralı (feature) önerisi:** tek etiketleme turu yeterlidir;
   çift etiketleme INCEpTION'da aynı dokümana iki annotator atamayla yapılır
   (aşağıya bak).
4. **Kullanıcılar ve roller:** herkes `annotator`; B `manager` ve `curator`
   (pilot uyumu ölçülene kadar A'nın etiketlerini açmaz).
5. **Çift etiketli KT'ler:** %20'lik kısım (B'nin `assignments.csv`'si)
   iki kişiye de atanır; INCEpTION curation ekranı farkları gösterir,
   hakem (rotasyon: A–B→C, B–C→A, A–C→B) kararını işler.
6. **Öneri modülleri (recommenders) kapalı tutulur.** INCEpTION etiketlerden
   öğrenip gri öneriler gösterebilir; bu bir çeşit ön etikettir ve
   `b/on-etiket` kararı verilmeden açılmaz. Test KT'lerinde hiçbir aşamada
   açılmaz.
7. **Atama statiktir** (`assignments.csv`'deki `etiketleyici1/2` sütunları):
   proje → **Assign** / workload yönetimiyle her doküman ilgili kişi(ler)e
   atanır; çift etiketlide iki annotator birden atanır. Bir doküman,
   atanan herkes bitirince ya da kilitleyince curation'a hazır olur.

## İçe aktarma

Kaynak dosyalar: `data/annotation/inception_import/{test,pool}/<kt_id>.conll`
(`export_inception.py` üretir; her satır `token O` — CoNLL 2002 standardı
tek boşluk ayıracı; INCEpTION/DKPro okuyucusu sekme ayıracını varsayılan
olarak tanımaz — bloklar boş satırla).

1. Proje → **Documents** → **Import** → kaynak: dosya yükle.
2. Biçim: **CoNLL 2002** (TXT). Dosya adındaki `KTxxxx` birimi doküman
   adına dönüşür.
3. `test/` ve `pool/` klasörleri ayrı ayrı içe aktarılabilir; birimlerin
   hangi kümeye ait olduğu `split_v2.json`'dan bellidir, INCEpTION'a
   ayrıca girilmesine gerek yok.
4. İçe aktarma sonrası doküman sayısı = KT sayısı (165; test 52 + havuz 113),
   her dokümandaki blok sayısı `inception_manifest_v2.json` ile tutmalı.

## Etiketleme ve dışa aktarma

1. Annotator kendi atandığı dokümanları etiketler; B curator olarak
   çelişkili belgeleri curation kuyruğunda çözer.
2. Dışa aktarma: proje → **Export** → biçim **CoNLL 2002** → çıktılar
   `data/annotation/exports/` altına (git dışı) kaydedilir.
   - Tek katmanlı projede her doküman için bir `<ad>.conll` çıkar;
     çok katmanlı kurulumda katman başına ayrı dosya çıkabilir — o durumda
     dosya adından katmanı ayırt etmek gerekir (kurulum tek katman olacak).
   - **Uyum ölçümü için** (`agreement.py --a/--b`) her etiketleyicinin
     katmanı ayrı klasöre dışa aktarılmalıdır: Export iletişim kutusunda
     yalnız ilgili annotator'ın layer'ı seçilir, çıktılar
     `exports/A/` ve `exports/B/` gibi iki ayrı klasöre kaydedilir.
     Curation sonrası birleşik sonuç değil, kişisel katmanlar gerekir.
3. `python src/data/import_annotations.py` dışa aktarımları
   `data/annotated/{pool,test}.jsonl`'e çevirir; token sayısı
   uyuşmazsa hata verir, BIO onarım sayısını raporlar.

## Doğrulama

- [ ] Üç kişi aynı test KT dosyasını açabiliyor.
- [ ] Bir dosyada birkaç etiket koyulup dışa aktarıldığında biçim bozulmuyor
      (token etiket — CoNLL 2002'de tek boşluk, boş satır = blok sınırı).
- [ ] Pilot dışa aktarımı `import_annotations.py`'den geçiyor.
