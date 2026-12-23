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
5. Barış, denetlenmiş alıştırma etiketleriyle karşılaştırır. F1 ≥ 0,80 ise asıl KT'lere geçersin.
6. Değilse sana bir fark listesi gelir. Listeyi ve kılavuzu oku; **alıştırma KT'lerini yeniden etiketleme**.
   Sonra 3 yeni KT'yi yine kimsenin etiketine bakmadan ve yapay zekâya sormadan etiketleyip gönder:
   `python src/annotate/server.py --kisi <kişi> --gorev olcum`. Eşik yine 0,80.

## 3. Asıl KT'ler

| İş | Komut |
| --- | --- |
| Test KT'leri | `python src/annotate/server.py --kisi <kişi> --gorev test` |
| Havuz KT'leri | `python src/annotate/server.py --kisi <kişi> --gorev havuz` |
| Ne kadar kaldı | Aynı komutun sonuna `--ozet` ekle |

- Sayfa yalnız sana atanan KT'leri gösterir. Önce test, sonra havuz.
- Her 10 KT'de bir klasörünü yeniden gönder; biçim kontrolü yapılır ve yedek olur.
- Aynı KT'yi etiketleyen diğer kişiyle o KT bitmeden etiketleri konuşma.

## 4. Her KT için

1. Parçayı baştan sona oku.
2. Varlığı fareyle seç, `1`–`9` ya da `0` ile türünü ver. **Her** geçişi etiketle.
3. Kararsız kaldığın yeri en alttaki nota yaz, en mantıklı geleni seç, devam et.
4. KT'yi bir kez daha tara: atlanan hastalık, gebelik, emzirme, ilaç grubu var mı?
5. **Bitti**'ye bas.

## 5. İlk ölçümde en sık görülen hatalar

- Adı değil cümleyi seçmek: "yüksek ateşi düşürmek için kullanılır" → yalnız "yüksek ateşi", `HASTALIK`.
- `TEDAVI`'yi ilacın ne işe yaradığını anlatan cümleye vermek. Yalnız ilaç grubu ya da yöntem adıdır.
- "Hamileyseniz", "emzirme", "böbrek yetmezliği" gibi durumları atlamak: `HASTALIK`.
- Parantezdeki eş adı birleştirmek: ayrı etikettir. İki istisna: doz ("1 tablet (5 mg)") ve parantezden sonra süren
  ifade ("karaciğer enzimlerinde (AST, ALT) artış") baştan sona tek etikettir.
- Sodyum, laktoz gibi yardımcı maddenin miktarına `DOZ` vermek: miktar boş kalır.
- Şişe, kutu, kapak gibi ambalajı `FORM` yapmak: boş kalır.

## 6. Farkları çözme

İki kişinin etiketlediği KT'lerde uyum `src/eval/agreement.py` ile ölçülür. Farkı, o KT'yi etiketlemeyen kişi
(`hakem` sütunu) kılavuza göre çözer. Ölçülen uyum, düzeltmeden **önceki** sayıdır.
