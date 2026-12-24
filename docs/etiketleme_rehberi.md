# Etiketleme rehberi: baştan sona

Etiketlemeye yeni başlayan herkes için. Hangi ifadenin hangi etiketi alacağını [kılavuz](../guidelines/kilavuz.md),
kimin hangi KT'yi etiketleyeceğini `data/annotation/assignments.csv` belirler. Sayfanın ayrıntıları
[etiketleme_sayfasi.md](etiketleme_sayfasi.md) dosyasında. INCEpTION gerekmez.

`<kişi>`: Barış Ercan `A`, KaniCan `B`, Barış `C`.

## 1. Hazırlık (bir kez)

```powershell
git checkout main
git pull
python run_data_pipeline.py --from extract
```

Bilgisayarında ham PDF'ler yoksa son komut yerine `python run_data_pipeline.py --from download` çalıştır.

## 2. Alıştırma: 10 KT

1. Kılavuzu baştan sona oku; "Şema kararları" bölümüne özellikle bak.
2. Sayfayı aç: `python src/annotate/server.py --kisi <kişi>`
3. 10 KT'yi **kimsenin etiketine bakmadan** etiketle. Yapay zekâ aracına "bu ne etiketi?" diye sorma.
4. `data/annotation/exports/<kişi>` klasörünü zip'leyip Barış'a doğrudan gönder. Metin içerir, **repoya koyma**.
5. Sana bir fark listesi gelir. Listeyi ve kılavuzu oku; **alıştırma KT'lerini yeniden etiketleme**. Sonra asıl KT'lere
   geç. Geçme eşiği yoktur.

## 3. Asıl KT'ler

| İş | Komut |
| --- | --- |
| Test KT'leri | `python src/annotate/server.py --kisi <kişi> --gorev test` |
| Havuz KT'leri (yalnız A) | `python src/annotate/server.py --kisi <kişi> --gorev havuz` |
| Ne kadar kaldı | Aynı komutun sonuna `--ozet` ekle |

- Sayfa yalnız sana atanan KT'leri gösterir. Önce test.
- **Test** KT'lerinde yapay zekâya etiket sorma. 15 KT bitince klasörünü gönder. İlk sürüm yedeklenir; sonra sana
  "burada atlanmış olabilir" listesi gelebilir. Ekleyip eklememeye sen karar verirsin.
- **Havuz** KT'lerine kendi 15 test KT'n bitmeden başlama. Barış'ın gönderdiği zip'i önce yükle:
  `python src/annotate/on_etiket.py --kisi A --kaynak <zip>`. Başladığın KT'lere dokunmaz.
  Sonra her cümleyi baştan oku, yanlışı düzelt, eksiği ekle; ön etiketi doğru varsayma. "Bitti" demeden KT denetlenmiş sayılmaz.
- Aynı KT'yi etiketleyen diğer kişiyle o KT bitmeden etiketleri konuşma.

## 4. Her KT için

1. Parçayı baştan sona oku.
2. Varlığı fareyle seç, `1`–`9` ya da `0` ile türünü ver. **Her** geçişi etiketle.
3. Kararsız kaldığın yeri en alttaki nota yaz, en mantıklı geleni seç, devam et.
4. KT'yi bir kez daha tara: atlanan hastalık, yan etki, doz, gebelik, ilaç grubu var mı?
5. **Bitti**'ye bas.

## 5. İlk ölçümde en sık görülen hatalar

- Adı değil cümleyi seçmek: "yüksek ateşi düşürmek için kullanılır" → yalnız "yüksek ateşi", `HASTALIK`.
- `TEDAVI`'yi ilacın ne işe yaradığını anlatan cümleye vermek. Yalnız ilaç grubu ya da yöntem adıdır.
- "Hamileyseniz", "böbrek yetmezliği" gibi durumları atlamak: `HASTALIK`. Emzirme ise boş kalır (karar 24).
- Parantezdeki eş adı birleştirmek: ayrı etikettir. İki istisna: doz ("1 tablet (5 mg)") ve parantezden sonra süren
  ifade ("karaciğer enzimlerinde (AST, ALT) artış") baştan sona tek etikettir.
- Sodyum, laktoz gibi yardımcı maddenin miktarına `DOZ` vermek: miktar boş kalır.
- Şişe, kutu, kapak gibi ambalajı `FORM` yapmak: boş kalır.

## 6. Farkları çözme

İki kişinin etiketlediği KT'lerde uyum `src/eval/agreement.py` ile ölçülür. Farkı `hakem` sütunundaki
(test setinde `koc` = yapay zekâ, Barış'ın kararı) kılavuza göre çözer. Ölçülen uyum, atlama kontrolünden ve düzeltmeden **önceki** sayıdır.
