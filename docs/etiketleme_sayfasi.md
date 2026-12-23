# Etiketleme sayfası

Tek kişinin kendi bilgisayarında etiketlemesi için; INCEpTION, veritabanı ya da hesap gerekmez. Ek paket kurmaz,
internete bağlanmaz, yalnız bu bilgisayardan açılır.

## Başlatma

Depo klasöründe:

```powershell
py -3 src/annotate/server.py --kisi C
```

Tarayıcı kendiliğinden açılır. Etiketlerken terminal açık kalır; kapatmak için `Ctrl+C`.

| Komut eki | İşlevi |
| --- | --- |
| (yok) | 10 alıştırma KT'si |
| `--gorev olcum` | Alıştırmadan sonraki ölçümün 3 KT'si |
| `--gorev test` | Sana atanan test KT'leri |
| `--gorev havuz` | Sana atanan havuz KT'leri |
| `--ozet` | Kaç KT bitti, KT başına kaç dakika |
| `--kisi A`, `--kisi B` | Sonradan katılanlar; yalnız kendilerine atanan KT'ler gelir |

## Kullanma

1. Soldan KT'yi seç, parçayı baştan sona oku.
2. Varlığı fareyle seç (tek kelime için tıkla), `1`–`9` ve `0` ile türünü ver.
3. Değiştirmek için etikete tıkla ve yeni rakama bas; silmek için `Del`.
4. Seçimin sonunu kaydırmak için `Shift+←/→`, geri almak için `Ctrl+Z`.
5. Kararsız kaldığın yeri en alttaki nota yaz. KT bitince **Bitti**'ye bas.

Seçimin başındaki ve sonundaki noktalama kendiliğinden atılır. Kesik çizgili etiket parantez içeriyor ya da çok
uzundur; yanlış olduğu anlamına gelmez, bir daha bakılır.

| 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 0 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| İlaç | Etkin madde | Hastalık | Yan etki | Doz | Sıklık / süre | Yol | Form | Yardımcı madde | İlaç grubu / yöntem (`TEDAVI`) |

Soluk görünen parçalar etiketlenmez (`skip_units.json`). Süre, 60 saniye hareket olmayınca ve başka sekmeye geçince
durur.

## Kayıt

Her değişiklik anında `data/annotation/exports/<kişi>/` altına yazılır: KT başına `.conll`, durum ve süre için
`_durum.json`, bütün kayıtların geçmişi için `_gecmis.jsonl`. Metin içerir, repoya girmez. Sayfa "KAYDEDİLMEDİ" derse
sekmeyi kapatmadan programı yeniden başlat; bekleyen etiketler kendiliğinden kaydedilir.

Uyum: `python src/eval/agreement.py --a data/annotation/exports/C --b data/annotation/exports/A`

Sayfa etiket önermez ve başkasının etiketini göstermez.
