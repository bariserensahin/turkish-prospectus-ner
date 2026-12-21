# Etiketleme kılavuzu · v0 (taslak)

Sahibi: Kişi B. Pilot etiketlemeden sonra v1 olur. Her değişiklik en alttaki sürüm geçmişine yazılır.

## Genel kurallar

1. Format BIO (IOB2): varlığın ilk tokenı `B-TUR`, devamı `I-TUR`, diğer her şey `O`.
2. **En uzun anlamlı öbek** etiketlenir: "hafif ve orta şiddetli ağrılar" tek `HASTALIK`.
3. **Kelime içindeki ek varlığa dahildir:** "ateşin" tümüyle `HASTALIK`.
4. **Kesme işaretiyle ayrılan ek `O` olur:** `TAMOL PLUS` `B-ILAC I-ILAC`, `'ı` `O`.
5. **Parantez içi açıklama ayrı varlıktır:** "yüzde, dilde ve boğazda şişlik (anjiyoödem)" → iki `YAN_ETKI`.
6. **Süreksiz varlık yoktur:** Bitişik öbek tek varlık olarak etiketlenir. Kararsız kalınan örnekler "Zor örnekler" bölümüne eklenir.
7. Varlık başında/sonunda noktalama, bağlaç ve tanımlık (ve, ile, bir) yer almaz.
8. Sıklık kelimeleri ("yaygın", "seyrek", "çok seyrek") etiketlenmez.

## Varlık türleri

| Tür | Tanım | Örnekler | Etiketlenmez |
| --- | --- | --- | --- |
| `ILAC` | Ticari ürün adı (güç ve form hariç) | TAMOL PLUS | "bu ilaç", "ilacınız" |
| `ETKIN_MADDE` | Etkin (etken) madde adı | parasetamol, metformin hidroklorür | yardımcı maddeler (ör. sorbitol) — pilotta tartışılacak |
| `HASTALIK` | Tedavi edilen ya da dikkat gerektiren hastalık, durum, belirti | hafif ve orta şiddetli ağrılar, ateş, karaciğer hastalığı | ilaca bağlı istenmeyen etki (→ `YAN_ETKI`) |
| `YAN_ETKI` | İlaca bağlı istenmeyen etki | deri döküntüsü, kaşıntı, anjiyoödem | tedavi edilen durum (→ `HASTALIK`) |
| `DOZ` | Miktar ve güç | 250 mg, bir ölçek (5 ml), 2 tablet | |
| `SIKLIK_SURE` | Kullanım sıklığı ve süresi | günde 4 kez, 3 günden fazla, 4-6 saat arayla | yan etki sıklığı ("yaygın") |
| `YOL` | Uygulama yolu | ağızdan, damar içine, cilde | |
| `FORM` | Farmasötik form | süspansiyon, film kaplı tablet, krem | |

## YAN_ETKI ile HASTALIK ayrımı

- Bölüm 4'te (olası yan etkiler) geçen etki → `YAN_ETKI`.
- Bölüm 1'de tedavi edilen durum → `HASTALIK`.
- Bölüm 2'deki "karaciğer hastalığınız varsa" gibi önceden var olan durumlar → `HASTALIK`.
- Bölüm 2–3'te "aşırı doz alırsanız bulantı görülebilir" gibi ilacın yol açtığı etki → `YAN_ETKI`.

## Zor örnekler

(Pilotta ve haftalık toplantılarda bulunan örnekler buraya eklenir: metin, verilen etiket, gerekçe.)

## Sürüm geçmişi

- v0 · ilk taslak, proje raporundan.
