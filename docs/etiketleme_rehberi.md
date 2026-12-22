# Etiketleme rehberi: baştan sona

Bu rehber, prospektüsleri **elle** etiketlemenin bütün adımlarını sırasıyla anlatır. Neyin hangi etiketi alacağını
[kılavuz](../guidelines/kilavuz.md), kimin neyi ne zaman yapacağını [plan](etiketleme_plani.md) belirler.

Ekran adları INCEpTION 42.6'nın resmi kılavuzundan alındı; adımlar bu projede henüz baştan sona denenmedi.
Farklı bir ekran görürseniz bu dosyayı düzeltin.

## Kısaca

1. **Kurucu** (KaniCan) INCEpTION'ı bir bilgisayarda çalıştırır ve projeyi açar.
2. **Etiketleyiciler** tarayıcıdan bağlanır, metni okur, varlıkları fareyle seçip türünü verir.
3. Kurucu projeyi zip olarak indirir; betikler uyumu hesaplar.
4. Ekip farkları konuşur, kılavuz kesinleşir, ana etiketleme başlar.

| Araç | Kim kurar | Ne için |
| --- | --- | --- |
| INCEpTION 42.6 | Yalnız kurucu ([kurulum](inception.md)) | Etiketleme ekranı |
| Tailscale (ya da benzeri özel ağ) | Herkes | Kurucunun bilgisayarındaki INCEpTION'a bağlanmak |
| Tarayıcı (Chrome ya da Edge) | Herkes | Etiketlemek |
| Kılavuz | Herkes açık tutar | Karar kuralları |

## Bölüm 1 · Kurucunun hazırlığı (bir kez)

1. INCEpTION'ı `docs/inception.md`'ye göre başlat; kendi bilgisayarında `http://localhost:8080` açılmalı.
2. Tailscale'i kur, diğer iki kişiyi kendi ağına davet et. Uygulamayı doğrudan internete **açma** (modemde port
   yönlendirme yapma). Windows Güvenlik Duvarı sorarsa 8080'e yalnız özel ağ için izin ver.
3. Yönetici hesabıyla **User management → Create**: her kişiye bir hesap. Kullanıcı adları kısa ve Türkçe
   karaktersiz olsun; dışa aktarımda klasör adı olurlar. Rol: `ROLE_USER`. Parolaları repoya yazma.
4. Yeni proje aç: `TrProspNER-pilot`. Pilot için ayrı proje açmak, 20 KT dışındakileri tek tek kilitlemekten kolaydır.
5. **Settings → Tagsets → Create tagset**: adı `TrProspNER`; 8 etiketi **birebir** ekle: `ILAC`, `ETKIN_MADDE`,
   `HASTALIK`, `YAN_ETKI`, `DOZ`, `SIKLIK_SURE`, `YOL`, `FORM`. Etiketleyicilerin yeni etiket eklemesine izin verme.
6. **Settings → Layers → Named entity → value**: Tagset olarak `TrProspNER`'i seç, kaydet. Yeni katman **açma**:
   CoNLL 2002 yalnız hazır *Named entity* katmanını dışa aktarır.
7. **Settings → Recommenders**: boş kalsın. Otomatik öneri etiketleyiciyi yönlendirir.
8. **Settings → Documents**: `data/annotation/inception_import/pool/` içinden `pilot_v1.txt`'deki 20 dosyayı seç,
   Format **CoNLL 2002**, **Import**. Dosyalar tek boşlukla ayrılmış biçimde olmalı (PR #29 sonrası
   `python run_data_pipeline.py --from corpus` ile yeniden üretilir).
9. **Settings → Users**: iki pilot etiketleyicisini *Annotator* olarak ekle.
10. **Settings → Workload**: *Static assignment*.
11. **Prova:** Bir KT'ye iki etiket koy, Bölüm 4'teki gibi dışa aktar ve betikten geçir. Hata yoksa o etiketleri
    sil ve ekibe "başlayabilirsiniz" de. Bu prova yapılmadan kimse 20 KT'yi etiketlemeye başlamasın.

## Bölüm 2 · Etiketleyicinin adımları

### İlk giriş

1. Tailscale'i aç, tarayıcıda kurucunun verdiği adrese git: `http://<tailscale-adresi>:8080`.
2. Hesabınla gir, `TrProspNER-pilot` projesini aç, **Annotation**'a tıkla ve listeden ilk KT'yi seç.
3. Sağ panelin üstünde seçim düzeyini **token sequences** yap (<kbd>Shift</kbd>+<kbd>3</kbd>). Seçim böylece hep
   tam kelimelere oturur.
4. Kılavuzu ikinci bir pencerede aç.

### Her KT için

Bir KT 18 kısa parçadır; her satır bir parçadır.

1. Saate bak, başlangıcı not et.
2. Parçayı **baştan sona oku**. Aynı ifade bağlama göre farklı etiket alabilir.
3. Varlığın ilk kelimesinden son kelimesine kadar fareyle sürükle.
4. Sağ panelde katman *Named entity* iken 8 türden birini seç. Kaydetme düğmesi yoktur, kendiliğinden kaydolur.
5. Yanlışsa etikete tıkla: türü sağdan değiştir ya da **Delete** ile silip yeniden seç.
6. `B-` ve `I-` eklerini yazma; program ekler. Varlık olmayan kelimelere hiçbir şey yapma.
7. Parça bitince türleri sırayla düşünerek bir kez daha bak: ilaç, madde, hastalık, yan etki, doz, sıklık, yol, form.
8. KT bitince belgeyi **finished** yap (kilit düğmesi ya da <kbd>Ctrl</kbd>+<kbd>End</kbd>). Yanlışlıkla kapattıysan
   kurucu yeniden açabilir.
9. Geçen dakikayı ve kararsız kaldığın ifadeleri kendi not dosyana yaz (`KT0002 · 14 dk · "…" HASTALIK mı YAN_ETKI mi?`).
   Dakikalar pilot bitince `data/annotation/progress.csv`'nin `dakika` sütununa işlenir.

### Karar sırası

| Sor | Evetse |
| --- | --- |
| İlacın ticari adı mı? ("bu ilaç" değil) | `ILAC` |
| Bir ilacın etkin maddesinin adı mı? (yardımcı madde ya da ilaç sınıfı değil) | `ETKIN_MADDE` |
| Tedavi edilen ya da hastada zaten var olan durum mu? | `HASTALIK` |
| İlacın yol açtığı ya da açabileceği etki mi? | `YAN_ETKI` |
| Rakamlı miktar ya da güç mü? | `DOZ` |
| İlacın ne sıklıkta, ne kadar süre kullanılacağı mı? | `SIKLIK_SURE` |
| Vücuda nereden verildiği mi? | `YOL` |
| Tablet, şurup, çözelti gibi form mu? (şişe, kutu, enjektör değil) | `FORM` |
| Hiçbiri | Boş bırak |

### Uydurma bir örnek

> DEMOPAR 500 mg film kaplı tablet , baş ağrısının tedavisinde günde 3 kez ağızdan alınır . Böbrek yetmezliğiniz
> varsa bu ilacı kullanmayınız . Yaygın : bulantı , deri döküntüsü .

| İfade | Etiket | Neden |
| --- | --- | --- |
| DEMOPAR | `ILAC` | Ticari ad; güç ve form dahil edilmez |
| 500 mg | `DOZ` | |
| film kaplı tablet | `FORM` | En uzun anlamlı öbek |
| baş ağrısının | `HASTALIK` | Tedavi edilen durum; kelimeye bitişik ek dahil |
| günde 3 kez | `SIKLIK_SURE` | |
| ağızdan | `YOL` | |
| Böbrek yetmezliğiniz | `HASTALIK` | Hastada önceden var olan durum |
| bulantı · deri döküntüsü | `YAN_ETKI`, `YAN_ETKI` | Virgülle ayrılan her etki ayrı varlık |
| bu ilacı · Yaygın | boş | Gönderme; yan etki sıklığı |

### Sık yapılan hatalar

- Sondaki noktayı, virgülü ya da baştaki "ve"yi seçime katmak.
- Listedeki birden çok yan etkiyi tek seçim yapmak.
- "10 hastanın 1'inde görülür"ü `SIKLIK_SURE` yapmak: boş kalır.
- Aynı varlığın sonraki geçişlerini atlamak: **her** geçiş etiketlenir.
- `data/splits/skip_units.json`'daki birimleri ve bozuk metni etiketlemek: boş kalır.

## Bölüm 3 · Pilotun kuralları

- Aynı 20 KT'yi iki kişi **ayrı ayrı** etiketler. İkisi de bitene kadar birbirinin etiketine bakmaz, örnek konuşmaz.
- Hiçbir yapay zekâ aracına "bu ne etiketi?" diye sorulmaz; model çıktısı kopyalanmaz.
- Bir kişi daha önce bu KT'lerin model etiketlerini incelediyse pilotu o değil, üçüncü kişi yapar.
- Kararsızlıkta tahmin yap, not al, devam et. Pilotun amacı kılavuzun açıklarını bulmaktır; farklılık başarısızlık değildir.
- Önce 2 KT etiketle ve süreyi ölç; kalan 18'i buna göre günlere böl.

## Bölüm 4 · Pilot bitince (kurucu)

1. İki etiketleyicinin 20 KT'si de *finished* olmalı (**Workload** sayfasında görünür).
2. **Settings → Export → Export backup archive**, *Secondary format*: **CoNLL 2002**. Zip'i indir, **açma**.
3. Zip'i kişi klasörlerine ayır (kullanıcı adları burada `a` ve `b`):

   ```powershell
   python src/data/unpack_inception.py pilot.zip --out data/annotation/exports/pilot
   ```

4. Uyumu hesapla:

   ```powershell
   python src/eval/agreement.py --a data/annotation/exports/pilot/a --b data/annotation/exports/pilot/b
   ```

   Çıktılar `data/annotation/agreement/` altında: özet ve Excel'de açılan `disagreements.csv`.
5. Zip ve `exports/` metin içerir; repoya girmez. Zip'i yedek olarak sakla.

## Bölüm 5 · Farkları konuşma

1. Üç kişi `disagreements.csv`'yi birlikte açar; en sık karışan türlerden başlar.
2. Her farkta sorulan "kim haklı?" değil, "**kılavuz ne diyor?**" olur. Kılavuz söylemiyorsa kural eklenir.
3. Kılavuz v1 yayımlanır (`b/kilavuz-v1`). Pilot KT'lerinin son etiketleri v1'e göre düzeltilir; ölçülen uyum
   düzeltmeden **önceki** sayıdır.
4. F1 ≥ 0,80 ise ana etiketlemeye geçilir. Değilse 10 yeni KT'yle ikinci pilot yapılır.

## Bölüm 6 · Ana etiketleme

1. Kurucu ikinci bir proje açar (`TrProspNER`): aynı ayarlar, 52 test KT'si; test bitince pilot dışındaki 93 havuz KT'si.
2. **Workload** sayfasında her KT, `assignments.csv`'de adı olmayan kişilere **Locked** yapılır (*Bulk change* ile toplu).
3. Herkes yalnız kendi KT'lerini Bölüm 2'deki gibi etiketler.
4. Çift etiketli 29 test KT'sinde iki kişi de bitirince hakem **Curation** sayfasını açar: uyuşan etiketler hazır
   gelir, farklı olanlarda doğru olana tıklar, gerekirse düzeltir. Hakem o KT'yi etiketlememiş kişidir.
5. Haftada bir zip yedeği alınır, dakikalar ve durum `progress.csv`'ye işlenir, 30 dakika zor örnekler konuşulur.
6. Hepsi bitince tutarlılık taraması yapılır ve veri `data-v1.0` olarak dondurulur (plan, aşama 4).

## Kaynaklar

INCEpTION 42.6 kullanıcı kılavuzunun kaynağı: [repo, `inception-42.6` etiketi](https://github.com/inception-project/inception/tree/inception-42.6)
(*CoNLL 2002*, *Spans*, *Static assignment*, *Curation*, *Export* bölümleri).
