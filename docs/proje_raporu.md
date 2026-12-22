# Türkçe ilaç prospektüslerinde az veriyle NER: proje raporu

20 Aralık 2026 · Barış

> **Tarihsel belge.** Etiketleme aracı (INCEpTION), 8 tür ve kişi görevleri artık geçerli değil: etiketleme yerel
> sayfayla ve 10 türle yapılıyor. Güncel: [plan](pr_plani.md), [kılavuz](../guidelines/kilavuz.md).
>
> Bu dosya Claude Docs'taki canlı raporun 21 Aralık 2026 tarihli dışa aktarımıdır (rapor + kişi planları sekmeleri). Güncel sürüm: https://claude.ai/artifact/YaRKELMjTwmFCnXudjRjJP

## Özet ve kapsam

Proje, TİTCK onaylı Türkçe ilaç kullanma talimatlarından (prospektüs) yaklaşık 3.000 cümlelik, BIO formatında, iki kişi tarafından kontrol edilmiş bir NER veri seti üretir. Ardından bu veri setinde ve hazır hukuk veri seti TLNER’da aynı az-veri protokolüyle dört model ailesini karşılaştırır.

**Kapsam kararı.** İlk fikirdeki iki kaynak ayrı alanlara ait: Yargıtay kararları hukuk, prospektüs tıp metnidir. Türkçe hukuk NER’inde etiketli veri zaten var (TLNER, Çetindağ ve ark. 2023). Tıbbi tarafta ilaç ve yan etki etiketleyen açık bir Türkçe veri seti bulunamadı. Bu yüzden yeni etiketleme yalnız prospektüste yapılır; Yargıtay kararları yeniden etiketlenmez, TLNER ikinci alan olarak hazır kullanılır.

**Proje sonunda çıkacaklar:**

1. **TrProspNER** (çalışma adı): \~150 kullanma talimatından \~3.000 cümle, 8 varlık türü, BIO etiketli, etiketleme kılavuzu ve veri kartıyla birlikte açık lisanslı.
2. **Benchmark:** tür başına K = 0 (zero-shot), 1, 5, 10, 20, 50, 100 örnek ve tam eğitim için, 5 tekrarla, iki alanda (ilaç ve hukuk) öğrenme eğrileri.
3. **Kod deposu:** veri toplama, ön işleme, eğitim ve değerlendirme betikleri; tek komutla yeniden üretilebilir.
4. **Makale taslağı:** bir Türkçe NLP / biyomedikal NLP atölyesine ya da dergisine uygun biçimde.

**Ana araştırma sorusu:** Türkçe ilaç metninde kaç etiketli örnekten sonra ince ayarlı küçük modeller büyük dil modellerini geçiyor, ve bu eşik hukuk metninde de aynı mı?

## Literatür ve boşluk

Türkçe tıbbi NER’de çalışmalar radyoloji raporlarında yoğunlaşıyor; ilaç metninde, özellikle kullanma talimatında, açık ve elle etiketlenmiş bir veri seti yok. Az veriyle encoder–LLM karşılaştırması Türkçe tıbbi metinde yapılmamış.

| Çalışma | Alan / dil | Veri | Yöntem ve sonuç | Bu projeye etkisi |
| --- | --- | --- | --- | --- |
| [TLNER](https://huggingface.co/datasets/incidelen/TLNER) (Incidelen & Aydoğan, 2026) | Hukuk / TR | Yargıtay + Danıştay; 1.509 / 189 / 189 cümle, BIO, 7 tür (dava no, mahkeme, tarih, karar, mevzuat, kişi, rol); CC BY-NC 4.0 | Transformer tabanlı NER | Hazır ikinci alan; Yargıtay’ı yeniden etiketlemeye gerek yok |
| [Çetindağ ve ark., NLE 2023](https://cambridge.org/core/journals/natural-language-engineering/article/namedentity-recognition-in-turkish-legal-texts/012269AA2BBD10E546F8E5043426349A) | Hukuk / TR | Özel derlem | CRF, BiLSTM | Türkçe hukuk NER’inde ilk çalışma |
| [Radyoloji raporlarında NER, DIR 2025](https://dirjournal.org/articles/doi/dir.2025.243100) | Tıp / TR | 1.056 sentetik BT toraks raporu, 9 tür | BioBERTurk 80,1 mikro F1; BERTurk 79,1; XLM-R 78,3 | En yakın Türkçe tıbbi NER; ilaç yok, gerçek hasta verisi değil |
| [Mamografi raporları, Bioengineering 2025](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC11852152/) | Tıp / TR | Mamografi raporları | Gemini 1.5 Pro, 165 örnekli \~26 bin tokenlik prompt; tam eşleşme makro F1 0,84 (85 test raporu) | Türkçede LLM ile tıbbi varlık çıkarımına emsal; many-shot, few-shot değil |
| [Türkmen ve ark., ClinicalNLP 2023](https://aclanthology.org/2023.clinicalnlp-1.22) | Tıp / TR | Radyoloji | Türkçe klinik BERT ön eğitimi (sınıflandırma) | Kullanılabilecek alan-özel encoder’lar |
| [BioBERTurk](https://huggingface.co/hazal/BioBERTurkcased-con-trM-trR) | Tıp / TR | Türkçe biyomedikal metin | BERTurk’ten sürekli ön eğitim | Ana encoder adaylarından biri |
| [COVID-19 Türkçe NER](https://core.ac.uk/download/327152282.pdf) | Tıp / TR | 100 makale | Hastalık, ilaç, tedavi | Küçük; verinin açık olduğu doğrulanamadı |
| [SPL-ADR-200db](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC5789866/) ve [TAC 2017 ADR](https://bionlp.nlm.nih.gov/tac2017adversereactions) | İlaç etiketi / EN | 200 FDA etiketi | Mention düzeyinde yan etki; etiketleyiciler arası F1 %74,9’dan %85,5’e | Yapılacak işin İngilizce karşılığı; yöntem modeli |
| [n2c2 2018 Track 2](https://huggingface.co/datasets/bigbio/n2c2_2018_track2) | Klinik / EN | \~500 taburcu özeti | Drug, Strength, Dosage, Frequency, Route, Form, Duration, Reason, ADE | Etiket şemasının temeli |
| [CADEC](https://researchdata.edu.au/cadec/3378330) (Karimi ve ark., 2015) | Hasta forumu / EN | \~1.250 gönderi | Drug, ADR, Disease, Symptom, Finding; süreksiz varlıklar | Kılavuz ve süreksiz varlık kararı için örnek |
| [Few-NERD](https://arxiv.org/abs/2105.07464v6) | Genel / EN | 188 bin cümle | Episodik N-way K-shot | Protokol farkını tartışmak için |
| [Few-shot klinik NER, EN/FR/ES](https://arxiv.org/html/2402.12801v2) | Klinik / 3 dil | — | Masked LM’ler LLM prompting’i geçiyor | Sınanacak hipotez |
| [Do LLMs surpass encoders for biomedical NER?](https://arxiv.org/html/2504.00664v1) ve [nadir hastalık NER](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC12900354/) | Biyomedikal / EN | — | Az örnekle LLM’ler ince ayarlı BERT’e yaklaşıyor | Karşı hipotez |
| [RAG ile dinamik prompting](https://arxiv.org/pdf/2508.06504) | Biyomedikal / EN | — | Benzer örnekleri getiren few-shot prompt | LLM koşullarından biri |
| [GLiNER](https://aclanthology.org/2024.naacl-long.300) | Genel / çok dilli | — | Etiket adıyla sıfır atış span çıkarımı | Türkçe tıbbi metinde değerlendirilmemiş |

**Boşluk üç parçalı:**

1. Türkçe ilaç metninde açık, elle etiketlenmiş NER veri seti yok.
2. Encoder, GLiNER ve LLM’in Türkçe tıbbi metinde aynı az-veri protokolüyle karşılaştırması yok.
3. Aynı protokolün iki Türkçe uzman alanda (tıp, hukuk) tekrarlandığı bir benchmark yok.

## Araştırma soruları ve katkılar

Proje dört soruya cevap verir; her soru bir tablo ya da grafikle sonuçlanır.

| No | Soru | Nasıl ölçülür | Beklenen çıktı |
| --- | --- | --- | --- |
| AS1 | K etiketli cümleyle hangi model ailesi en yüksek F1’i veriyor? | Tür başına K = 0–100 ve tam veri, 5 tekrar, sabit test seti | Öğrenme eğrisi (K’ya karşı F1, güven aralığıyla) |
| AS2 | İnce ayarlı encoder hangi K’dan sonra LLM prompting’i geçiyor? | Eğrilerin kesişme noktası | “Kesişme K’si” tablosu, alan bazında |
| AS3 | Bu eşik ilaç metninde ve hukuk metninde (TLNER) aynı mı? | Aynı protokol iki veri setinde | İki alanın karşılaştırması |
| AS4 | Hangi varlık türleri az veriyle öğreniliyor, hangileri zor? | Tür bazında F1 ve hata analizi | Tür × K ısı haritası, hata kategorileri |

**Hipotezler** (literatüre dayalı, sonuç değil):

- H1: K ≤ 10’da LLM prompting önde olur; K ≥ 50–100’de ince ayarlı encoder geçer ([Naguib ve ark.](https://arxiv.org/html/2402.12801v2) klinik metinde encoder’ı önde buldu).
- H2: Alan-özel encoder (BioBERTurk) düşük K’da genel BERTurk’ten iyidir; fark K büyüdükçe kapanır.
- H3: İlaç adı ve doz gibi kalıplı türler az veriyle öğrenilir; yan etki ve hastalık ayırımı en zor kısımdır (aynı ifade bir ilaçta endikasyon, başkasında yan etki olabilir).

**Makalede iddia edilecek katkılar:**

1. İlk açık, elle etiketlenmiş Türkçe ilaç prospektüsü NER veri seti ve etiketleme kılavuzu.
2. Türkçe tıbbi metinde encoder, GLiNER ve LLM’in aynı az-veri protokolüyle ilk karşılaştırması.
3. Aynı protokolün Türkçe hukuk metninde (TLNER) tekrarıyla iki alanlı benchmark.
4. Yeniden üretilebilir kod ve sabit K-örneklemleri (başkaları aynı alt kümelerle karşılaştırabilsin).

## Veri kaynakları ve modeller

Etiketlenecek tek yeni veri TİTCK onaylı Kullanma Talimatı (KT) PDF’leridir; geri kalan her şey hazır veri seti ya da hazır modeldir.

### Veri

| Kaynak | Ne için | Erişim ve lisans | Not |
| --- | --- | --- | --- |
| TİTCK KT PDF’leri ([örnek: Tamol Plus KT](https://titck.gov.tr/storage/kubKtAttachments/1ae1539944281.pdf)) | Ana derlem, etiketlenecek | titck.gov.tr üzerinden açık PDF; yeniden dağıtım koşulu doğrulanacak | Hasta dili, standart 5 bölüm; hasta verisi yok, etik kurul gerekmez |
| TİTCK KÜB PDF’leri | İsteğe bağlı küçük “hekim dili” test seti | Aynı kaynak | Uzman diliyle hasta dili arasındaki farkı ölçmek için |
| [TLNER](https://huggingface.co/datasets/incidelen/TLNER) | İkinci alan (hukuk), etiketleme yok | Hugging Face, CC BY-NC 4.0 | Yalnız araştırmada kullanılır, yeniden dağıtılmaz |
| [n2c2 2018 Track 2](https://huggingface.co/datasets/bigbio/n2c2_2018_track2) | Yalnız şema referansı | Kapalı, n2c2 portalı üzerinden | Veri kullanılmaz, makalesi kaynak gösterilir |
| [SPL-ADR-200db](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC5789866/), [CADEC](https://researchdata.edu.au/cadec/3378330) | Kılavuz ve uyum ölçümü için örnek | Açık / araştırma lisansı | Veri kullanılmaz |

**Prospektüsün yapısı.** Her KT aynı beş başlığı taşır: (1) nedir ve ne için kullanılır, (2) kullanmadan önce dikkat edilmesi gerekenler, (3) nasıl kullanılır, (4) olası yan etkiler nelerdir, (5) saklanması. Yan etkiler “çok yaygın”, “yaygın”, “yaygın olmayan”, “seyrek”, “çok seyrek”, “bilinmiyor” başlıkları altında madde madde sıralanır. Bu yapı hem örnekleme hem hata analizi için kullanılır.

**Hedef boyut.** \~150 KT → \~3.000 cümle (ya da madde). Test seti \~900 cümle (\~45 KT) sabit kalır; geri kalan \~2.100 cümle az-veri havuzudur. Aynı etkin maddenin farklı firmalara ait KT’leri neredeyse aynı metni taşıdığı için bölme **etkin madde düzeyinde** yapılır; aynı etkin madde hem havuzda hem testte olamaz.

### Modeller

| Aile | Model | Lisans | Rol |
| --- | --- | --- | --- |
| İnce ayarlı encoder | [BERTurk (dbmdz/bert-base-turkish-cased)](https://huggingface.co/dbmdz/bert-base-turkish-cased) | MIT | Genel Türkçe taban |
| İnce ayarlı encoder | [BioBERTurk](https://huggingface.co/hazal/BioBERTurkcased-con-trM-trR) | Sayfada yok, yazarlara sorulacak | Alan-özel encoder |
| İnce ayarlı encoder | XLM-RoBERTa base | MIT | Çok dilli karşılaştırma |
| Sıfır/az atışlı span modeli | [GLiNER multi v2.1](https://huggingface.co/urchade/gliner_multi-v2.1) | Apache-2.0 | Etiket adıyla zero-shot; K örnekle ince ayar |
| Açık LLM | [Turkish-Gemma-9b (YTÜ Cosmos)](https://huggingface.co/ytu-ce-cosmos/Turkish-Gemma-9b-v0.1), [Trendyol-LLM-8B-T1](https://featherless.ai/models/Trendyol/Trendyol-LLM-8B-T1/readme) | Model kartına göre | Türkçe uyarlanmış açık model |
| Kapalı LLM | Bir API modeli (ör. GPT-4o sınıfı ya da Claude) | Ticari API | Üst sınır referansı |
| Taban çizgisi | Sözlük eşleştirme (etkin madde ve marka listesi) | — | Modellerin sözlükten ne kadar fazlasını yaptığını gösterir |

Açık LLM seçimi deney başlarken güncel Türkçe sıralamalara göre son kez gözden geçirilir; skorlar model kartlarından geliyor, bağımsız doğrulanmadı.

## Aşamalar

Proje dokuz aşamadan oluşur. Her aşamanın sonunda somut bir çıktı ve geçme ölçütü vardır; ölçüt sağlanmadan sonraki aşamaya geçilmez. Takvim bilerek verilmemiştir: süre, ekibin haftalık zamanına göre sonradan konur.

### Aşama 0 · Hazırlık ve ortak kararlar

**Amaç:** Herkesin aynı araçla, aynı kurallarla çalışması.

- GitHub deposu: `data/`, `guidelines/`, `src/`, `experiments/`, `paper/` klasörleri; ham PDF'ler depoya girmez, yalnız indirme betiği girer.
- Ortam: Python, `transformers`, `datasets`, `seqeval`, `gliner`; GPU erişimi (yerel ya da Colab/Kaggle) netleştirilir.
- Lisans kontrolü: TİTCK metinlerinin yeniden dağıtım koşulu, BioBERTurk lisansı (yazarlara e-posta), TLNER'ın CC BY-NC koşulu.
- Kararlar yazılı hale getirilir: alan (kullanma talimatı), varlık türleri (taslak), bölme kuralı (etkin madde düzeyinde), değerlendirme ölçütü (katı span F1).

**Çıktı:** depo iskeleti, `DECISIONS.md`, lisans notu. **Geçme ölçütü:** üç kişi de ortamı kurup örnek bir BERTurk NER eğitimini çalıştırmış olur.

### Aşama 1 · Veri toplama ve ön işleme

**Amaç:** \~150 KT'den temiz, cümle/madde düzeyinde bölünmüş, tokenlara ayrılmış derlem.

1. **İlaç seçimi.** Liste WHO ATC ana gruplarına (A–V) göre dengeli seçilir; her gruptan yakın sayıda etkin madde. Tablet, şurup, krem, enjeksiyon gibi farklı formlar karışık olur. Aynı etkin maddeden en çok bir KT alınır (jenerik kopyalar elenir).
2. **İndirme.** TİTCK KT PDF'leri betikle indirilir; her dosya için ilaç adı, etkin madde, ATC kodu, URL, indirme tarihi kaydedilir (`metadata.csv`).
3. **Metin çıkarma.** `pdftotext` ile metin alınır. Taranmış (görüntü) PDF'ler atlanır ya da ayrı işaretlenir.
4. **Temizleme.** Sayfa üst/alt bilgileri, satır sonu tireleri, bozuk Türkçe karakterler düzeltilir. Madde işaretleri satır başı olarak korunur.
5. **Bölme.** KT'lerde yan etkiler noktalama olmadan madde madde yazıldığı için birim "cümle ya da madde"dir. Bölüm başlıkları (1–5) her birime etiket olarak eklenir; böylece sonradan bölüm bazlı analiz yapılabilir.
6. **Tokenizasyon.** Boşluk + noktalama; kesme işaretli ekler ayrılır (`TAMOL PLUS'ı` → `TAMOL PLUS` + `'ı`). Ek tokenı her zaman `O` alır.
7. **Tekrar temizliği.** Neredeyse aynı birimler (standart uyarı cümleleri, "Bu ilacı çocukların erişemeyeceği yerde saklayınız" gibi) MinHash ya da basit benzerlikle tespit edilir; her kalıp cümleden yalnız birkaç örnek kalır.
8. **Bölme.** Etkin madde düzeyinde: \~%30 test (sabit), \~%70 havuz. Test seti bir kez dondurulur ve bir daha değiştirilmez.

**Çıktı:** `corpus.jsonl` (id, ilaç, ATC, bölüm, tokenlar), `split.json`, derlem istatistikleri. **Geçme ölçütü:** rastgele 50 birimde metin çıkarma hatası < %2.

### Aşama 2 · Etiket şeması ve etiketleme kılavuzu

**Amaç:** İki kişinin aynı metni aynı biçimde etiketlemesini sağlayan yazılı kurallar.

Şema [n2c2 2018](https://huggingface.co/datasets/bigbio/n2c2_2018_track2) ilaç varlıklarından uyarlanır, prospektüse göre sadeleştirilir:

| Tür | Tanım | Örnek (Tamol Plus KT'sinden) |
| --- | --- | --- |
| ILAC | Ticari ürün adı | TAMOL PLUS |
| ETKIN\_MADDE | Etken madde adı | parasetamol |
| HASTALIK | Tedavi edilen ya da dikkat gerektiren hastalık, durum, belirti | hafif ve orta şiddetli ağrılar, ateş |
| YAN\_ETKI | İlaca bağlı istenmeyen etki | deri döküntüsü, kaşıntı, anjiyoödem |
| DOZ | Miktar ve güç | 250 mg, bir ölçek (5 ml) |
| SIKLIK\_SURE | Kullanım sıklığı ve süresi | günde 4 kez, 3 günden fazla |
| YOL | Uygulama yolu | ağızdan |
| FORM | Farmasötik form | süspansiyon, film kaplı tablet |

Kılavuzda açıkça yazılacak kurallar:

- **Sınır:** En uzun anlamlı öbek etiketlenir ("hafif ve orta şiddetli ağrılar" tek HASTALIK).
- **Ekler:** Kelimenin içindeki ek varlığa dahildir ("ateşin" tümüyle HASTALIK); kesme işaretiyle ayrılan ek `O` olur.
- **Parantez açıklamaları:** Halk dili ve tıbbi terim ayrı ayrı etiketlenir: "yüzde, dilde ve boğazda şişlik (anjiyoödem)" → iki YAN\_ETKI.
- **Koordinasyon ve süreksiz varlıklar:** Düz BIO süreksiz varlığı gösteremez. Bitişik öbek tek varlık olarak etiketlenir; kural ve örnekleri kılavuzda listelenir, makalede kısıt olarak yazılır ([CADEC](https://researchdata.edu.au/cadec/3378330) aynı sorunu tartışır).
- **YAN\_ETKI ile HASTALIK ayrımı:** Bölüm 4'te geçen etki YAN\_ETKI'dir; bölüm 1'de tedavi edilen durum HASTALIK'tır; bölüm 2'deki "karaciğer hastalığınız varsa" gibi durumlar HASTALIK'tır.
- **Sıklık kelimeleri** ("yaygın", "seyrek") etiketlenmez; bunlar bölüm yapısından zaten çıkarılabilir.

BIO gösterimi örneği:

```csv
token,etiket
TAMOL,B-ILAC
PLUS,I-ILAC
",",O
hafif,B-HASTALIK
ve,I-HASTALIK
orta,I-HASTALIK
şiddetli,I-HASTALIK
ağrılar,I-HASTALIK
ile,O
ateşin,B-HASTALIK
semptomatik,O
tedavisinde,O
kullanılır,O
```

**Pilot:** İki kişi aynı 20 KT'yi (\~300 birim) bağımsız etiketler; uyum ölçülür, anlaşmazlıklar konuşulur, kılavuz güncellenir. Uyum hedefi tutana kadar en çok iki pilot turu yapılır.

**Çıktı:** `guidelines/kilavuz_v1.md` (her tür için tanım, 5+ olumlu ve 3+ olumsuz örnek, sınır kuralları). **Geçme ölçütü:** pilotta etiketleyiciler arası katı span F1 ≥ 0,80.

### Aşama 3 · Ana etiketleme

**Amaç:** Tüm derlemin kılavuza uygun etiketlenmesi.

- Araç: [INCEpTION](https://aclanthology.org/2024.emnlp-demo.12.pdf) (açık kaynak, birden çok etiketleyiciyi karşılaştırıp birleştiren "curation" aşaması var). Label Studio da olur, ama uyum ve birleştirme özelliklerinin bir kısmı ücretli sürümde.
- Dağılım: Her KT bir kişiye atanır; KT'lerin **%20'si iki kişiye** birden atanır (uyum ölçümü için).
- Anlaşmazlık: Çift etiketli KT'lerde farklar üçüncü kişi tarafından karara bağlanır (hakem).
- **Test seti kuralı:** Test KT'leri tamamen elle, LLM ön etiketlemesi olmadan etiketlenir. Havuz KT'lerinde hız için LLM ön etiketlemesi kullanılabilir, ama bu makalede açıkça yazılır. Aksi halde benchmark ön etiketlemede kullanılan LLM'in lehine taraflı olur.
- Haftalık 30 dakikalık toplantıda yeni zor örnekler kılavuza eklenir; kılavuz sürüm numarası taşır.

**Çıktı:** INCEpTION projesi + dışa aktarılmış CoNLL dosyaları. **Geçme ölçütü:** tüm birimler etiketli, çift etiketli kısmın hakem kararları tamam.

### Aşama 4 · Kalite kontrolü ve veri setinin dondurulması

**Amaç:** "Küçük ama kaliteli" iddiasını sayıyla kanıtlamak.

- **Uyum:** NER'de negatif örnek sayısı tanımsız olduğu için kappa yerine çiftler arası F1 raporlanır ([Hripcsak & Rothschild, 2005](https://pmc.ncbi.nlm.nih.gov/articles/PMC1090460)). Tür bazında ayrı verilir. Karşılaştırma: SPL-ADR-200db'de bu değer %74,9'dan %85,5'e çıkmıştı.
- **Tutarlılık taraması:** Aynı ifadenin farklı yerlerde farklı etiket alması otomatik listelenir ve düzeltilir.
- **İstatistik:** Tür başına varlık sayısı, ortalama varlık uzunluğu, bölüm başına dağılım.
- **Dondurma:** `v1.0` etiketi, sabit test seti, sabit havuz; sonradan bulunan hatalar `v1.1` olarak ayrı yayınlanır.

**Çıktı:** `TrProspNER v1.0` (CoNLL + JSON), uyum raporu. **Geçme ölçütü:** test setinde çift etiketli kısımda F1 ≥ 0,80; her türde en az 100 varlık.

### Aşama 5 · Az-veri deney protokolü

**Amaç:** Tüm modellerin tam olarak aynı örneklerle, aynı test setinde karşılaştırılması.

- **K tanımı:** Tür başına K varlık örneği. Örnekler [Yang & Katiyar (2020)](https://aclanthology.org/2020.emnlp-main.516) açgözlü örnekleme algoritmasıyla havuzdan seçilir: en seyrek türden başlayarak her türe en az K örnek düşene kadar cümle eklenir.
- **K değerleri:** 0 (zero-shot), 1, 5, 10, 20, 50, 100 ve tam havuz.
- **Tekrar:** Her K için 5 farklı tohumla 5 farklı alt küme. Alt kümeler bir kez üretilir, dosya olarak kaydedilir ve tüm modeller aynılarını kullanır; bu dosyalar veri setiyle yayınlanır.
- **Geliştirme seti yok:** Gerçek az-veri ortamında büyük bir doğrulama seti olmaz. [Perez ve ark. (2021)](https://arxiv.org/abs/2105.11447) bunun model seçimini zorlaştırdığını gösterdi. Bu yüzden hiperparametreler deneyden önce sabitlenir, test setine bakarak ayar yapılmaz.
- **Değerlendirme protokolü:** Few-NERD'deki episodik değerlendirme yerine "az veriyle eğit, tam test setinde ölç" protokolü kullanılır; ikisi arasındaki fark makalede belirtilir.
- **TLNER:** Aynı K değerleri ve tohumlar TLNER eğitim kümesinden üretilir, TLNER test kümesinde ölçülür.

**Çıktı:** `experiments/splits/` (her K ve tohum için örnek listesi), `PROTOCOL.md`. **Geçme ölçütü:** alt küme dosyaları üretildi ve her türde gerçekten ≥ K örnek olduğu otomatik doğrulandı.

### Aşama 6 · Modellerin kurulması ve deneyler

**Amaç:** Dört model ailesini protokole göre çalıştırmak.

1. **Sözlük taban çizgisi:** Etkin madde ve marka listesiyle birebir eşleşme. Yalnız ILAC ve ETKIN\_MADDE için anlamlıdır.
2. **İnce ayarlı encoder'lar (BERTurk, BioBERTurk, XLM-R):** Token sınıflandırma başlığı; öğrenme oranı, epoch sayısı ve batch boyutu önceden sabitlenir. Küçük K'da epoch sayısı adım sayısına göre ölçeklenir.
3. **GLiNER:** (a) zero-shot, Türkçe etiket adlarıyla ("yan etki", "etken madde"); (b) zero-shot, İngilizce etiket adlarıyla; (c) K örnekle ince ayar.
4. **LLM prompting:** Sıcaklık 0. Çıktı biçimi JSON listesi: `[{"metin": ..., "tur": ...}]`. Çıktıdaki metin kaynak cümlede aranarak token sınırlarına geri eşlenir; bulunamayan çıktı "uydurma" sayılır. K ≤ 10'da tüm örnekler prompta girer; K ≥ 20'de her test cümlesi için havuzdan en benzer birkaç örnek getirilir ([RAG ile dinamik prompting](https://arxiv.org/pdf/2508.06504)).
5. **Kayıt:** Her çalıştırma için model, K, tohum, süre, GPU/API maliyeti, tahmin dosyası saklanır.

**Çıktı:** `experiments/results/*.jsonl`. **Geçme ölçütü:** tüm model × K × tohum kombinasyonları tamamlandı; eksik çalıştırma yok.

### Aşama 7 · Değerlendirme

**Amaç:** Sonuçları adil ve tekrarlanabilir biçimde sayıya dökmek.

- **Ana ölçüt:** Katı span mikro F1 ([seqeval](https://pypi.org/project/seqeval), `mode='strict'`, IOB2). Ek olarak makro F1 ve tür bazında F1.
- **İkincil ölçüt:** Kısmi eşleşme F1 (sınır hatalarını ayrıca görmek için).
- **Belirsizlik:** 5 tohumun ortalaması ± standart sapma; model karşılaştırmaları için eşleştirilmiş bootstrap testi.
- **Maliyet tablosu:** Model başına çıkarım süresi ve maliyet; "F1 başına maliyet" yorumu.
- **Kirlenme kontrolü:** LLM'lerin KT metnini eğitimde görmüş olabileceği varsayılır. Mümkünse test setinin bir kısmı LLM'lerin eğitim kesim tarihinden sonra ruhsat alan ilaçlardan seçilir ve sonuçlar ayrıca raporlanır.

**Çıktı:** sonuç tabloları, öğrenme eğrisi grafikleri. **Geçme ölçütü:** tüm sayılar tek bir betikle ham tahminlerden yeniden üretilebiliyor.

### Aşama 8 · Hata analizi, yayın ve makale

**Amaç:** Sonuçları açıklamak ve her şeyi açık hale getirmek.

- **Hata analizi:** Her model ailesinden K = 10 ve tam veri için 100'er hata elle sınıflanır: sınır hatası, tür karışıklığı (özellikle YAN\_ETKI–HASTALIK), kaçırma, uydurma (LLM). KT bölümüne göre hata dağılımı çıkarılır.
- **Görseller:** K'ya karşı F1 öğrenme eğrisi (iki alan yan yana), tür × K ısı haritası, kesişme noktası tablosu.
- **Veri seti yayını:** Hugging Face'te veri kartı; [Datasheets for Datasets](https://arxiv.org/abs/1803.09010) sorularına cevaplar; lisans (metin yeniden dağıtılamıyorsa yalnız etiketler + metni indiren betik).
- **Kod:** GitHub, tek komutla yeniden üretim (`make all` ya da eşdeğeri).
- **Makale:** Giriş, ilgili çalışmalar, veri seti, protokol, sonuçlar, hata analizi, kısıtlar (düz BIO, tek alt tür metin, kirlenme riski). Hedef: Türkçe/düşük kaynaklı dil NLP atölyesi ya da biyomedikal NLP dergisi.

**Çıktı:** yayınlanmış veri seti, kod deposu, makale taslağı.

## Araçlar ve altyapı

Tüm araçlar ücretsiz ya da açık kaynaktır; tek ücretli kalem kapalı LLM API’sidir.

| İş | Araç | Not |
| --- | --- | --- |
| PDF’ten metin | `pdftotext` (poppler) | TİTCK KT’lerinde metin katmanı var; örnek dosyada sorunsuz çalıştı |
| Etiketleme | [INCEpTION](https://aclanthology.org/2024.emnlp-demo.12.pdf) | Açık kaynak; çoklu etiketleyici ve curation aşaması |
| Model eğitimi | Hugging Face `transformers`, `datasets` | Encoder ince ayarı |
| Span modeli | `gliner` kütüphanesi | Zero-shot ve ince ayar |
| Açık LLM çalıştırma | vLLM ya da Ollama | 8–9B modeller tek GPU’da |
| Değerlendirme | [seqeval](https://pypi.org/project/seqeval) | `mode='strict'`, IOB2 |
| Deney takibi | Weights & Biases ya da düz JSONL + git | Her çalıştırmanın ayarı ve sonucu |
| Yayın | Hugging Face Hub, GitHub, Zenodo (DOI) | Veri, kod, kalıcı bağlantı |

**Hesaplama ihtiyacı (kaba tahmin):** Encoder deneyleri 3 model × 8 K × 5 tohum × 2 alan = 240 kısa eğitimdir; tek bir orta sınıf GPU yeterlidir. LLM deneylerinde maliyeti belirleyen test seti boyutudur (\~900 + 189 cümle × K değerleri × tohumlar). Kapalı API için bütçe Aşama 0’da belirlenir; gerekirse kapalı model yalnız 1 tohumla çalıştırılır.

## Riskler ve önlemler

En büyük risk etiketleme kalitesidir; ikinci sıradaki lisans belirsizliğidir.

| Risk | Etkisi | Önlem |
| --- | --- | --- |
| Etiketleyicilerin tıbbi bilgisi yetmez | Uyum düşük kalır, YAN\_ETKI–HASTALIK karışır | Pilotta zor örnekleri bir eczacılık ya da tıp öğrencisine danışmak; kılavuzu bölüm yapısına bağlamak |
| TİTCK metinleri yeniden dağıtılamaz | Veri seti açık yayınlanamaz | Yalnız etiketler + kaynak URL + metni indirip hizalayan betik yayınlanır |
| BioBERTurk lisansı belirsiz | Model kullanımı tartışmalı | Yazarlara sormak; cevap gelmezse yalnız araştırma amaçlı kullanıp belirtmek |
| TLNER CC BY-NC | Ticari kullanım yok | Yalnız akademik deney; TLNER yeniden yayınlanmaz |
| LLM veri kirlenmesi | LLM sonuçları şişer | Yeni ruhsatlı ilaçlardan ayrı alt test seti; kısıtlarda yazmak |
| Jenerik kopyalar | Test seti sızar, sonuçlar şişer | Etkin madde düzeyinde bölme, tekrar temizliği |
| Düz BIO süreksiz varlıkları gösteremez | Bazı yan etkiler eksik etiketlenir | Kuralı kılavuza yazmak, etkilenen örnek sayısını raporlamak |
| LLM çıktısı kaynak metne eşlenemez | LLM haksız yere cezalandırılır ya da ödüllendirilir | Eşleme kuralını önceden yazmak; eşlenemeyen çıktı oranını ayrı raporlamak |
| API maliyeti | Deney yarım kalır | Kapalı modeli az tohumla çalıştırmak; açık modeller ana sonuç |
| Benzer bir veri seti bu arada yayınlanır | Yenilik iddiası zayıflar | Başlarken ve makale yazımından önce literatürü yeniden taramak; iki alanlı protokol yine katkı olarak kalır |

## Üç kişilik görev dağılımı

İş üç sorumluluk alanına bölünür: veri ve altyapı (A), etiketleme ve kalite (B), modeller ve değerlendirme (C). Etiketleme yükü herkese eşit dağılır; her kişi KT’lerin yaklaşık üçte birini etiketler. Kişi adları ekip karar verince yazılır.

*Diagram: Üç kişi paralel çalışır; üç kapı aşamaları bağlar (üç kişinin aşamalara göre işleri · 3 kapı)*

Hazırlık, veri (0–2) · Etiketleme (3–4) · Deneyler (5–7) · Analiz, yayın (8)\
Kapı: pilot F1 ≥ 0,80\
Kapı: v1.0 donduruldu\
Kapı: tüm koşular bitti\
A · Veri ve altyapı\
B · Etiketleme ve kalite\
C · Modeller ve değerlendirme\
Depo ve ortam · KT seçimi, indirme · Temizleme, bölme · Etkin madde split\
Etiketleme (1/3) · Tutarlılık betiği · Derlem istatistik\
K alt kümeleri · Açgözlü örnekleme · Sözlük baseline\
Veri kartı · HF + GitHub yayını · Makale: veri\
Şema ve kılavuz · Pilot (20 KT) · Uyum ölçümü · Kılavuz v1\
Etiketleme (1/3) · Hakem kararları · Uyum raporu · v1.0 dondurma\
Kirlenme seti · LLM çıktı denetimi · Eşleme kuralı\
Hata analizi · Tür karışıklığı · Makale: kılavuz\
Encoder hattı · GLiNER, LLM hattı · TLNER'da deneme\
TLNER tam deney · Prompt şablonları · Maliyet ölçümü · Etiketleme (1/3)\
Tüm modeller × K · seqeval, bootstrap · Öğrenme eğrileri\
Grafikler · Kesişme K tablosu · Makale: deneyler

En önemli paralellik C’dedir: A ve B prospektüs verisini hazırlarken C tüm model hatlarını zaten etiketli olan TLNER üzerinde kurup dener. Böylece veri seti donduğunda deneyler hemen başlar.

Her kişinin aşama aşama görev listesi ve projenin güncel durumu: Kişi planları

| Kişi | Sorumluluk alanı | Sahibi olduğu aşamalar | Destek verdiği aşamalar | Teslim ettiği somut çıktılar |
| --- | --- | --- | --- | --- |
| A | Veri ve altyapı | 0, 1, 5 ve yayın kısmı | 3, 4 | Depo, `corpus.jsonl`, `split.json`, K alt kümeleri, sözlük taban çizgisi, veri kartı, HF/GitHub yayını |
| B | Etiketleme ve kalite | 2, 3, 4 ve hata analizi | 1, 7 | Etiketleme kılavuzu, pilot ve uyum raporu, hakem kararları, `v1.0`, kirlenme alt seti, hata analizi |
| C | Modeller ve değerlendirme | 6, 7 ve grafikler | 3, 5 | Encoder/GLiNER/LLM hatları, TLNER sonuçları, tüm deney sonuçları, öğrenme eğrileri, kesişme tablosu |

> **2026-12-22 güncellemesi:** A'nın kalan teknik ve yayın işleri B'ye geçti. Güncel dağılım ve sıra: [etiketleme planı](etiketleme_plani.md).

### Kişi A · Veri ve altyapı

- [ ] GitHub deposunu, klasör yapısını ve ortak ortamı kur (Aşama 0)
- [ ] TİTCK metinlerinin yeniden dağıtım koşullarını araştır, `DECISIONS.md`’ye yaz
- [ ] ATC gruplarına dengeli \~150 etkin madde listesini çıkar
- [ ] KT indirme betiğini ve `metadata.csv`’yi yaz
- [ ] `pdftotext` + temizleme + madde/cümle bölme + tokenizasyon hattını kur
- [ ] Tekrar temizliğini yap; etkin madde düzeyinde test/havuz bölmesini dondur
- [ ] INCEpTION’a veri yükleme ve dışa aktarma betiklerini yaz
- [ ] Kendi payına düşen KT’leri etiketle
- [ ] Tutarlılık taraması betiğini ve derlem istatistiklerini üret
- [ ] Yang & Katiyar açgözlü örneklemesiyle K alt kümelerini üret (iki alan, 5 tohum)
- [ ] Sözlük taban çizgisini çalıştır
- [ ] Veri kartını yaz; veri setini Hugging Face’e, kodu GitHub’a koy
- [ ] Makalenin veri seti bölümünü yaz

### Kişi B · Etiketleme ve kalite

- [ ] 8 varlık türünün tanımını ve sınır kurallarını yaz (Aşama 2)
- [ ] Her tür için olumlu ve olumsuz örnekleri gerçek KT’lerden seç
- [ ] Pilotu yönet: 20 KT, iki etiketleyici, uyum ölçümü, kılavuz revizyonu
- [ ] Gerekirse eczacılık/tıp öğrencisinden zor örnekler için görüş al
- [ ] Ana etiketlemede KT atamalarını ve %20 çift etiketi planla
- [ ] Kendi payına düşen KT’leri etiketle
- [ ] Hakem kararlarını koordine et, haftalık kılavuz güncellemesini yap
- [ ] Uyum raporunu yaz (çiftler arası F1, tür bazında); `v1.0`’ı dondur
- [ ] Yeni ruhsatlı ilaçlardan kirlenme alt setini hazırla
- [ ] LLM çıktısını kaynak metne eşleme kuralını C ile birlikte yaz ve örneklerle denetle
- [ ] Hata analizini yürüt: 100’er hatayı kategorilere ayır
- [ ] Makalenin etiketleme ve hata analizi bölümlerini yaz

### Kişi C · Modeller ve değerlendirme

- [ ] BERTurk, BioBERTurk, XLM-R için token sınıflandırma hattını kur (sabit hiperparametreler)
- [ ] GLiNER zero-shot (Türkçe ve İngilizce etiket adları) ve ince ayar hattını kur
- [ ] LLM prompt şablonunu, JSON çıktı çözümleyiciyi ve benzer örnek getirme modülünü yaz
- [ ] Tüm hatları TLNER üzerinde uçtan uca çalıştır (prospektüs verisi gelmeden)
- [ ] Kendi payına düşen KT’leri etiketle
- [ ] API bütçesini ve çalıştırma sürelerini ölç, kapalı model için tohum sayısını belirle
- [ ] `v1.0` gelince tüm model × K × tohum çalıştırmalarını tamamla
- [ ] seqeval katı F1, kısmi F1, bootstrap testlerini tek betikte topla
- [ ] Öğrenme eğrilerini, tür × K ısı haritasını ve kesişme K tablosunu üret
- [ ] Makalenin deney ve sonuç bölümlerini yaz

### Ortak kurallar

- **Hakem rotasyonu:** A–B çiftinin anlaşmazlıklarını C, B–C çiftininkini A, A–C çiftininkini B çözer. Kimse kendi etiketlediği metnin hakemi olmaz.
- **Test seti:** Üç kişinin hiçbiri test setine bakarak model ayarı yapmaz; test sonuçları yalnız Aşama 6–7’de, tek seferde alınır.
- **Haftalık toplantı:** 30 dakika; her kişi kendi listesinden ilerlemeyi ve takıldığı yeri söyler, zor örnekler kılavuza eklenir.
- **Makale:** Giriş ve ilgili çalışmalar birlikte; her kişi kendi alanının bölümünü yazar, son okuma çapraz yapılır.

## Kaynakça

TLNER, radyoloji ve mamografi çalışmaları, BioBERTurk, BERTurk, GLiNER multi, SPL-ADR-200db, Naguib ve ark. ve örnek KT sayfaları açılıp okundu. Diğerleri arama sonuçlarından alındı; makale yazılırken tam metinden kontrol edilmeli.

**Türkçe veri setleri ve çalışmalar**

- [TLNER: Turkish Legal NER veri seti](https://huggingface.co/datasets/incidelen/TLNER) · [ilgili makale (arXiv)](https://arxiv.org/pdf/2604.04790.pdf)
- [Çetindağ, Yazıcıoğlu, Koç: Named-entity recognition in Turkish legal texts (NLE 2023)](https://cambridge.org/core/journals/natural-language-engineering/article/namedentity-recognition-in-turkish-legal-texts/012269AA2BBD10E546F8E5043426349A)
- [TurkishLegalBench (Zenodo)](https://zenodo.org/records/19798795)
- [Deep learning for NER in Turkish radiology reports (DIR 2025)](https://dirjournal.org/articles/doi/dir.2025.243100)
- [Automated extraction of key entities from non-English mammography reports (Bioengineering 2025)](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC11852152/)
- [Türkmen ve ark.: Harnessing the Power of BERT in the Turkish Clinical Domain (ClinicalNLP 2023)](https://aclanthology.org/2023.clinicalnlp-1.22)
- [COVID-19 temalı Türkçe tıbbi NER](https://core.ac.uk/download/327152282.pdf)
- [TurkMedNLI](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC11888880/)

**Modeller**

- [BERTurk (dbmdz/bert-base-turkish-cased)](https://huggingface.co/dbmdz/bert-base-turkish-cased)
- [BioBERTurk](https://huggingface.co/hazal/BioBERTurkcased-con-trM-trR)
- [GLiNER multi v2.1](https://huggingface.co/urchade/gliner_multi-v2.1) · [GLiNER makalesi (NAACL 2024)](https://aclanthology.org/2024.naacl-long.300)
- [Turkish-Gemma-9b (YTÜ Cosmos)](https://huggingface.co/ytu-ce-cosmos/Turkish-Gemma-9b-v0.1) · [Trendyol-LLM-8B-T1](https://featherless.ai/models/Trendyol/Trendyol-LLM-8B-T1/readme)

**İlaç etiketi ve klinik NER (İngilizce)**

- [SPL-ADR-200db: 200 FDA ilaç etiketi (Sci Data 2018)](https://pmc.ncbi.nlm.nih.gov/articles/PMC5789866)
- [TAC 2017 Adverse Drug Reaction Extraction](https://bionlp.nlm.nih.gov/tac2017adversereactions)
- [n2c2 2018 Track 2](https://huggingface.co/datasets/bigbio/n2c2_2018_track2)
- [CADEC (Karimi ve ark., 2015)](https://researchdata.edu.au/cadec/3378330)

**Az veriyle NER ve LLM karşılaştırmaları**

- [Few-NERD (Ding ve ark., 2021)](https://arxiv.org/abs/2105.07464v6)
- [Yang & Katiyar: Simple and Effective Few-Shot NER (EMNLP 2020)](https://aclanthology.org/2020.emnlp-main.516)
- [Perez, Kiela, Cho: True Few-Shot Learning with Language Models (NeurIPS 2021)](https://arxiv.org/abs/2105.11447)
- [Naguib ve ark.: Few-shot clinical entity recognition in English, French and Spanish](https://arxiv.org/html/2402.12801v2)
- [Do LLMs surpass encoders for biomedical NER?](https://arxiv.org/html/2504.00664v1)
- [Leveraging LLMs for rare disease NER](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC12900354/)
- [RAG tabanlı dinamik prompting ile few-shot biyomedikal NER](https://arxiv.org/pdf/2508.06504)

**Yöntem ve araçlar**

- [Hripcsak & Rothschild: Agreement, the F-measure, and reliability (JAMIA 2005)](https://pmc.ncbi.nlm.nih.gov/articles/PMC1090460)
- [Gebru ve ark.: Datasheets for Datasets](https://arxiv.org/abs/1803.09010)
- [seqeval](https://pypi.org/project/seqeval)
- [Etiketleme araçları karşılaştırması (EMNLP 2024 demo)](https://aclanthology.org/2024.emnlp-demo.12.pdf)

**Veri kaynağı**

- [TİTCK örnek kullanma talimatı (Tamol Plus)](https://titck.gov.tr/storage/kubKtAttachments/1ae1539944281.pdf)
- [TİTCK KÜB/KT kılavuzu](https://titck.gov.tr/storage/Archive/2019/contentFile/KuB-k%C4%B1lavuz_ad333c45-5eec-423d-b239-32814e02814a.pdf)

# Kişi planları

Depo kuruldu ve veri hazırlığı bitti; üç kişi bugün paralel başlayabilir. A, B ve C’nin aşama aşama görevleri alt sekmelerde. Durum tarihi: Dec 21, 2026.

## Şu an hazır olanlar

Aşama 0’ın teknik kısmı ve Aşama 1’in tamamı yapıldı. Raporda \~150 prospektüs ve \~3.000 birim planlanmıştı; sonuç 165 prospektüs ve 2.970 birim.

| İş | Sonuç | Nerede |
| --- | --- | --- |
| GitHub deposu | Özel depo, 2 commit | [bariserensahin/turkish-prospectus-ner](https://github.com/bariserensahin/turkish-prospectus-ner) |
| TİTCK prospektüs kataloğu | 15.975 kayıt; ATC kodları ruhsat listesinden etkin madde adıyla eşlendi | `src/data/fetch_catalog.py` |
| İlaç seçimi | 170 prospektüs; 14 ATC grubundan 12–13’er; tek etkin madde; etkin madde başına tek prospektüs | `data/selection/selected_kt.csv` |
| PDF indirme ve metin | 170 PDF indi; 165’inde metin var, 5’i taranmış görüntü (elendi) | `data/interim/extract_report.csv` (yerel) |
| Derlem | 24.833 birim, 372 bin token; 156 prospektüste 5 bölüm eksiksiz bulundu | `data/processed/corpus.jsonl` (yerel) |
| Test / havuz bölmesi | 52 / 113 prospektüs, ATC’ye göre tabakalı, donduruldu | `data/splits/split_v1.json` |
| Etiketleme örneklemi | Prospektüs başına 18 birim (bölüm kotalı): 936 test, 2.034 havuz birimi | `data/splits/annotation_units_v1.json` |
| INCEpTION dosyaları | 165 CoNLL dosyası, test ve havuz ayrı klasörde | `data/annotation/inception_import/` (yerel) |
| TLNER | 1.509 / 189 / 189 cümle indirildi; ortalama 54, en uzun 396 kelime | `data/external/tlner/` (yerel) |
| Eğitim betiği | BERTurk token sınıflandırma + katı span F1; CPU’da uçtan uca denendi | `src/models/train_encoder.py` |
| Kılavuz | v0 taslak, 8 tür ve sınır kuralları | `guidelines/kilavuz.md` |

PDF’ler, metin ve TLNER kopyası depoya girmiyor; herkes `python run_data_pipeline.py --from download` ile aynı veriyi kendi bilgisayarında üretir. Etiketlenecek birimlerin listesi depoda dondurulduğu için herkes aynı birimleri görür.

## Rol önerisi

Barış = C. Gerekçe: Hybrid-RAG tezinde LLM, erişim ve değerlendirme; CENG418’de çok tekrarlı ölçüm; TIPTEKNO’da yöntem karşılaştırması. C’nin ilk işi TLNER üzerinde kimseyi bekletmeden yürüdüğü için Ocak’taki tez teslimiyle de en az çakışan rol bu. A ve B diğer iki kişiye verilir; metinle titizlikle çalışmayı seven ya da tıbbi terminolojiye yakın olan kişi B’ye.

## Ekibin ilk günü

1. Barış diğer iki kişiyi depoya ekler: GitHub’da depo → Settings → Collaborators → Add people.
2. Herkes depoyu klonlar ve `python -m pip install -r requirements.txt` çalıştırır.
3. Herkes `python run_data_pipeline.py --from download` ile veriyi üretir (\~5 dakika). `pdftotext` kurulu olmalı; yoksa çıkan metin farklı olur ve birim kimlikleri tutmaz.
4. 30 dakikalık açılış toplantısı: rollerin kesinleşmesi, INCEpTION altyapısı kararı (A), pilot takvimi (B).

## Hemen başlanabilecek ilk işler

| Kişi | Bekleme olmadan yapılabilecek ilk üç iş |
| --- | --- |
| A | Veri hattını kendi bilgisayarında yeniden üretip birimlerin aynı çıktığını doğrulamak; INCEpTION’ı kurup 8 türlük etiket setiyle bir proje açmak; TİTCK yeniden dağıtım koşulunu araştırmak |
| B | Kılavuz v0 ile 10 havuz prospektüsünü tek başına etiketleyip kuralların yetmediği yerleri listelemek; açık şema sorularına karar taslağı; pilot için 20 prospektüs seçmek |
| C | CUDA’lı PyTorch kurmak; TLNER’da ilk tam BERTurk koşusu; GLiNER zero-shot’u TLNER’da denemek |

# A · Veri ve altyapı

A, verinin ve ortak altyapının sahibidir: herkesin aynı veriyle, aynı araçla çalışmasını sağlar. Veri hattı kuruldu (katalog, seçim, indirme, metin, derlem, bölme, örneklem, INCEpTION dosyaları); A’nın işi onu devralıp doğrulamak, etiketleme altyapısını kurmak, etiketleri modele hazır veriye çevirmek ve yayını yönetmektir.

Her iş paketi ayrı bir branch ve PR’dır (`a/<konu>`). PR açıklamasında: ne değişti, nasıl çalıştırılır, hangi çıktı üretildi. Metin içeren dosyalar (PDF, derlem, etiketli veri) PR’a girmez; yalnız kod, kimlik listeleri, sayısal raporlar ve belgeler girer. Her PR’ı ekipten biri okuyup onaylar.

## PR 1 · `a/kurulum` · Devralma ve tekrarlanabilirlik

- [ ] Depoyu klonla; Python 3.12 sanal ortamı OneDrive dışında; `python -m pip install -r requirements.txt`.
- [ ] `pdftotext` kurulumu: Windows’ta poppler-windows ya da Git for Windows ucrt64 sürümü. Sürümü `pdftotext -v` ile not et. Herkes aynı aracı kullanmazsa çıkan metin ve birim kimlikleri farklılaşır.
- [ ] `python run_data_pipeline.py --from download` çalıştır. Ardından `git status` temiz olmalı: `annotation_units_v1.json` ve `inception_manifest_v1.json` depodakiyle aynı çıkmalı.
- [ ] Aynı çıkmazsa: farkı bul (genelde pdftotext sürümü), çözümü README’ye yaz.
- [ ] README “Kurulum” bölümü: işletim sistemine göre pdftotext, Python sürümü, beklenen süre, sorun giderme.

**Geçme ölçütü:** A’nın bilgisayarında hat aynı kimlikleri üretiyor; README’yi izleyen biri 30 dakikada veriyi hazırlıyor.

## PR 2 · `a/kalite` · Veri hattının kalite kontrolü

- [ ] `src/data/audit_units.py`: rastgele 50 birim (tohum sabit) yazdırılır; elle işaretlenen hatalar `reports/unit_audit_v1.csv`’ye (yalnız birim kimliği ve hata türü; metin yok). Hata türleri: bozuk karakter, yanlış birleşen birim, kopan birim, yanlış bölüm numarası. Hedef hata < %2.
- [ ] Bölümü eksik 9 prospektüs (`data/interim/section_report.csv`): başlık kalıbını düzelt ya da prospektüsü çıkar. Düzeltme birim kimliklerini değiştirirse örneklem `v2` olarak yeniden üretilir; v1 donmuş kalır. Kararı `DECISIONS.md`’ye yaz.
- [ ] Taranmış 5 PDF’in (KT0037, KT0053, KT0066, KT0072, KT0131) OCR yerine elendiğini `DECISIONS.md`’ye yaz.
- [ ] `reports/corpus_stats.md` (`src/data/corpus_stats.py` ile üretilir): prospektüs, birim, token sayıları; ATC ve bölüm dağılımı; test/havuz karşılaştırması.
- [ ] `selected_kt.csv`’ye ruhsat tarihi sütunu (ruhsat listesinde var). B’nin kirlenme alt seti buna göre seçilir.

**Geçme ölçütü:** 50 birimlik kontrolde hata < %2; sorunlu prospektüsler için yazılı karar; istatistik raporu tek komutla üretiliyor.

## PR 3 · `a/lisans` · TİTCK yeniden dağıtım koşulu

- [ ] titck.gov.tr kullanım koşullarını oku; açık hüküm yoksa CİMER ya da bilgi edinme başvurusuyla yazılı soru gönder.
- [ ] İki yayın biçimini hazırla: (a) tam metinli veri seti; (b) yalnız etiketler + kaynak URL + metni indirip hizalayan betik.
- [ ] Karar `DECISIONS.md`’ye; cevap gelmezse varsayılan (b).

**Geçme ölçütü:** yayın biçimi yazılı olarak seçildi.

## PR 4 · `a/inception` · Etiketleme altyapısı

- [ ] Altyapı kararı. Ortak sunucu (önerilen): tek INCEpTION, üç kullanıcı; uyum ve curation ekranı hazır. Üniversite sunucusu ya da ücretsiz bir bulut makinesi yeterli; INCEpTION tek bir Java dosyasıyla çalışır. Alternatif: herkes yerelde, dışa aktarımlar ekip klasöründe.
- [ ] Proje: “Named entity” katmanı, 8 türlük etiket seti (`ILAC`, `ETKIN_MADDE`, `HASTALIK`, `YAN_ETKI`, `DOZ`, `SIKLIK_SURE`, `YOL`, `FORM`). Roller: herkes annotator, B curator, A manager.
- [ ] Bir dosyayı “CoNLL 2002” biçimiyle içe aktar, birkaç etiket koy, dışa aktar: biçim bozulmuyor mu?
- [ ] `docs/inception.md`: kurulum, giriş adresi, içe aktarma, dışa aktarma adımları ekran görüntüleriyle. Sunucu parolaları depoya girmez.

**Geçme ölçütü:** üç kişi INCEpTION’a girip aynı test dosyasını açıyor.

## PR 5 · `a/ice-alma` · Etiketleri modele hazır veriye çevirme

- [ ] `src/data/import_annotations.py`: dışa aktarılan CoNLL dosyalarını okur; `inception_manifest_v1.json` sırasıyla her bloğu birim kimliğine eşler; token sayısı tutmazsa hata verir.
- [ ] Çıktı: `data/annotated/{pool,test}.jsonl`, her satır `{"id", "tokens", "tags"}`. Eğitim betiği tam bu yolu ve biçimi bekliyor.
- [ ] BIO onarımı: `I-X` ile başlayan span’ı `B-X`’e çevir, sayısını raporla.
- [ ] Birim testleri: sahte bir dışa aktarım dosyasıyla eşleme, eksik blok, fazla token.
- [ ] Pilot dışa aktarımıyla uçtan uca deneme: `train_encoder.py --data prosp` çalışıyor mu?

**Geçme ölçütü:** pilot etiketleri tek komutla jsonl’e dönüşüyor ve eğitim betiği bunu okuyor.

## PR 6 · `a/uyum` · Uyum ve tutarlılık betikleri (B ile)

- [ ] `src/eval/agreement.py`: iki etiketleyicinin aynı prospektüse verdiği etiketlerden çiftler arası katı span F1, tür bazında; anlaşmazlık listesi (birim kimliği, span, iki etiket).
- [ ] `src/eval/consistency.py`: aynı yüzey biçimi (ör. “baş ağrısı”) farklı yerlerde farklı etiket aldıysa ya da bir yerde etiketli, başka yerde etiketsizse listeler.
- [ ] Çıktılar B’nin gözden geçireceği CSV’ler; metin içerdiği için depoya değil ekip klasörüne.

**Geçme ölçütü:** pilotta iki kişinin etiketlerinden F1 tablosu tek komutla çıkıyor.

## PR 7 · `a/kshot-prosp` · Prospektüs az-veri alt kümeleri

Alt küme betiği (`src/data/make_kshot.py`, Yang & Katiyar 2020) C tarafından TLNER için yazılıyor. A, prospektüs v1.0 donduktan sonra aynı betiği havuza uygular.

- [ ] K ∈ {1, 5, 10, 20, 50, 100} × tohum 1–5 → `experiments/splits/prosp_K{K}_seed{s}.json`.
- [ ] Doğrulama tablosu: her dosyada her tür ≥ K; seyrek türde K = 100 sağlanamıyorsa raporla.
- [ ] Alt küme dosyaları yalnız birim kimliği içerir, depoya girer.

**Geçme ölçütü:** 30 dosya, doğrulama tablosu temiz.

## PR 8 · `a/sozluk` · Sözlük taban çizgisi

- [ ] Katalogdaki 15.975 ürün adından `ILAC`, etkin madde adlarından `ETKIN_MADDE` sözlüğü (ruhsat listesi). Türkçe büyük/küçük harf ve ek ayrımı (`PLUS'ı` → `PLUS`) tokenizer zaten yapıyor.
- [ ] En uzun eşleşme; seqeval ile puan; sonuç `experiments/runs/sozluk/metrics.json` (C’nin tablosuna girer).
- [ ] Diğer türler için sözlük yok; tabloda boş kalır.

**Geçme ölçütü:** sözlük tabanı test setinde puanlandı.

## PR 9 · `a/yayin` · Yayın

- [ ] Hugging Face veri kartı (`docs/dataset_card.md`): amaç, kaynak, seçim yöntemi, etiket şeması, uyum, sınırlar, lisans. Datasheets for Datasets sorularını cevapla.
- [ ] Lisans kararına göre tam metin ya da etiketler + hizalama betiği.
- [ ] Depoyu açmadan önce `git log` taraması: metin içeren dosya ya da API anahtarı yok.
- [ ] `CITATION.cff`, `LICENSE` (kod ve veri ayrı), GitHub release + Zenodo DOI.
- [ ] Makale: veri seti bölümü (kaynak, seçim, ön işleme, istatistikler).

**Geçme ölçütü:** veri seti ve kod DOI ile atıf yapılabilir.

## Etiketleme payı

PR’lardan ayrı olarak A, pilotta ikinci etiketleyicidir (20 prospektüs, \~360 birim) ve ana etiketlemede kendi payını etiketler (\~48 prospektüs, \~870 birim).

## Kaynaklar

- [INCEpTION kullanıcı kılavuzu](https://inception-project.github.io/releases/40.0/docs/user-guide.html) · [INCEpTION ile CoNLL içe aktarma ve roller (ders notu)](https://new-languages-for-nlp.github.io/course-materials/w1/inception.html)
- [Yang & Katiyar, EMNLP 2020](https://aclanthology.org/2020.emnlp-main.516)
- [Datasheets for Datasets](https://arxiv.org/abs/1803.09010)
- [GitHub–Zenodo ile alıntılanabilir depo](https://data.research.cornell.edu/?p=2445)
- [TİTCK KÜB/KT tablosu](https://www.titck.gov.tr/kubkt) · [Ruhsatlı Beşeri Tıbbi Ürünler Listesi](https://www.titck.gov.tr/dinamikmodul/85)

# B · Etiketleme ve kalite

B, veri setinin kalitesinden sorumludur; makalenin asıl katkısı veri seti olduğu için bu rolün kararları projenin değerini belirler. B’nin işi çoğunlukla INCEpTION’da etiketleme ve toplantıdır; depoya giden çıktısı kılavuz, kararlar, listeler ve sayısal raporlardır.

**Yöntem.** Etiketleme literatüründeki MAMA döngüsü izlenir (Pustejovsky & Stubbs): şema → küçük bir örnek etiketle → uyumu ölç → şemayı ya da kılavuzu düzelt → tekrar. Döngü uyum hedefi tutana kadar sürer, ama en çok iki tur.

Her iş paketi ayrı bir branch ve PR’dır (`b/<konu>`). Kılavuzun her yeni sürümü ayrı PR’dır; PR açıklaması neyin neden değiştiğini anlatır, ekipten biri onaylar. Etiketli metin depoya girmez; yalnız birim kimliği ve sayılar girer.

## PR 1 · `b/kilavuz-v0.1` · Şema kararları ve ilk örnekler

- [ ] `guidelines/kilavuz.md` (v0) dosyasını oku. Havuzdan, her ATC grubundan birer tane olacak şekilde 10 prospektüs seçip tek başına etiketle (A’nın INCEpTION altyapısı hazır değilse düz metin üzerinde).
- [ ] Kuralların yetmediği her yeri “Zor örnekler” bölümüne yaz (birim kimliği + kısa açıklama).
- [ ] Açık şema sorularına karar taslağı; açılış toplantısında kesinleştir:
  1. Yardımcı maddeler (sorbitol, metil paraben) `ETKIN_MADDE` mi, etiketsiz mi?
  2. Laboratuvar bulguları (“karaciğer enzimlerinde artış”) `YAN_ETKI` mi?
  3. Kısaltma ve açılımı (“KOAH (kronik tıkayıcı akciğer hastalığı)”) iki ayrı varlık mı?
  4. Organ başlıkları (“Kalp sorunları:”) etiketlenir mi?
  5. “Bu ilaç”, “ilacınız” gibi göndermeler `ILAC` değil (v0 kuralı), korunuyor mu?
  6. Sıklık ifadeleri (“10 hastanın 1’inden fazla”) `SIKLIK_SURE` mi, etiketsiz mi?
- [ ] Her tür için en az 5 olumlu ve 3 olumsuz gerçek örnek; yalnız **havuz** prospektüslerinden.
- [ ] Kararlar `DECISIONS.md`’ye, kılavuz v0.1.

**Geçme ölçütü:** altı şema sorusu yazılı karara bağlandı; her türün örnekleri var.

## PR 2 · `b/pilot-plan` · Pilot seti ve atama

- [ ] Pilot seti: havuzdan, ATC gruplarına yayılmış 20 prospektüs (\~360 birim), PR 1’de kullanılan 10’u dışında. Liste `data/annotation/pilot_v1.txt`.
- [ ] A ve B pilotu bağımsız etiketler; C hakemdir. Birbirinizin etiketlerine bakmayın.
- [ ] Takip tablosu `data/annotation/progress.csv` (prospektüs, etiketleyici, durum).

**Geçme ölçütü:** pilot listesi ve atamalar depoda.

## PR 3 · `b/kilavuz-v1` · Pilot uyumu ve kılavuz v1

- [ ] A’nın uyum betiğiyle (`src/eval/agreement.py`) pilotta çiftler arası katı span F1, tür bazında. NER’de “etiketsiz token” sayısı tanımsız olduğu için kappa yerine F1 kullanılır (Hripcsak & Rothschild, 2005).
- [ ] Anlaşmazlıkları türlere ayır: sınır, tür, kaçırma. En sık 10 anlaşmazlık türü için kılavuza kural ya da örnek.
- [ ] Anlaşmazlık toplantısı (A, B, C): her kural değişikliği kılavuza sürüm notuyla girer.
- [ ] `reports/pilot_agreement.md`: tür bazında F1, anlaşmazlık türleri, yapılan değişiklikler.
- [ ] Hedef tutmazsa: 10 yeni prospektüsle ikinci pilot ve v1.1.
- [ ] **Alan desteği:** bir eczacılık ya da tıp öğrencisiyle bir saatlik oturum; zor örnekler listesi (özellikle `YAN_ETKI` – `HASTALIK`). Makalede teşekkür bölümüne yazılır.

**Geçme ölçütü:** pilotta katı span F1 ≥ 0,80; kılavuz v1 main’de.

## PR 4 · `b/atama` · Ana etiketleme planı

- [ ] `data/annotation/assignments.csv` (prospektüs, etiketleyici 1, etiketleyici 2, hakem). Pilot dışı 145 prospektüs; kişi başına \~48; %20’si (\~29 prospektüs) iki kişiye, ağırlık test setinde.
- [ ] Hakem rotasyonu: A–B çiftinin anlaşmazlığını C, B–C’ninkini A, A–C’ninkini B çözer. Kimse kendi etiketlediği metnin hakemi olmaz.
- [ ] **Önce test seti:** 52 test prospektüsü önce bitirilir; benchmark’ın çekirdeği odur.
- [ ] **LLM ön etiketleme kararı:** havuzda hız için kullanılacaksa hangi model, hangi prompt ve hangi prospektüsler olduğu `DECISIONS.md`’de. Test prospektüslerinde kesinlikle kullanılmaz.

**Geçme ölçütü:** atama tablosu main’de, herkes kendi listesini biliyor.

## Ana etiketleme (PR değil, haftalık iş)

- [ ] Kendi payını etiketle (\~48 prospektüs, \~870 birim).
- [ ] Haftalık 30 dakikalık toplantı: `progress.csv`, yeni zor örnekler, kılavuz sürümü. Kılavuz değişirse küçük PR (`b/kilavuz-v1.x`) ve etkilenen eski etiketler için düzeltme listesi.

## PR 5 · `b/kalite-v1` · Kalite ve dondurma

- [ ] `reports/agreement.md`: çift etiketli prospektüslerde genel ve tür bazında F1. Karşılaştırma için SPL-ADR-200db’de uyum %74,9’dan %85,5’e çıkmıştı.
- [ ] Tüm hakem kararları tamam (INCEpTION curation).
- [ ] A’nın tutarlılık listesini (`consistency.py`) gözden geçir, düzelt.
- [ ] Her türde en az 100 varlık var mı? Yoksa türleri birleştir (ör. `YOL` ile `FORM`) ya da o türe yönelik ek etiketleme; karar yazılı.
- [ ] `reports/label_stats.md`: tür başına varlık sayısı, ortalama uzunluk, bölüme göre dağılım.
- [ ] Dondurma: `data-v1.0` git etiketi, dışa aktarımların kopyası sabitlenir. Sonradan bulunan hata `v1.1` olarak ayrı yayımlanır.

**Geçme ölçütü:** test setinin çift etiketli kısmında F1 ≥ 0,80; her türde ≥ 100 varlık ya da yazılı birleştirme kararı; `data-v1.0` etiketi var.

## PR 6 · `b/kirlenme` · Kirlenme alt seti

- [ ] Test prospektüslerinden ruhsat tarihi, kullanılan LLM’lerin eğitim kesim tarihinden sonra olanlar (A’nın ruhsat tarihi sütunu). Liste `data/splits/contamination_v1.json`.
- [ ] Sayı küçük çıkabilir; sonuç “gösterge” olarak raporlanır.

## PR 7 · `b/hata-analizi` · Hata analizi

- [ ] **LLM çıktı denetimi (C ile):** 50 örnekte LLM çıktısının kaynak metne eşlenmesini elle kontrol et; eşleme kuralı adil mi?
- [ ] K = 10 ve tam veri için her model ailesinden 100’er hata (C’nin tahmin dosyalarından). Kategoriler: sınır hatası, tür karışıklığı, kaçırma, uydurma (LLM). Prospektüs bölümüne göre dağılım.
- [ ] `reports/error_analysis.md`: kategori tablosu, her kategoriden birkaç kısa örnek.
- [ ] Makale: etiketleme süreci, uyum ve hata analizi bölümleri.

**Geçme ölçütü:** her model ailesi için kategori tablosu; makale bölümleri taslak halinde.

## Kaynaklar

- [Pustejovsky & Stubbs, Natural Language Annotation for Machine Learning: MATTER döngüsü](https://oreilly.com/library/view/natural-language-annotation/9781449332693/pr01.html) · [MAMA alt döngüsü özeti](https://arxiv.org/pdf/1602.05753)
- [Hripcsak & Rothschild, JAMIA 2005](https://pmc.ncbi.nlm.nih.gov/articles/PMC1090460)
- [SPL-ADR-200db (İngilizce ilaç etiketi örneği)](https://pmc.ncbi.nlm.nih.gov/articles/PMC5789866) · [CADEC (süreksiz varlık tartışması)](https://researchdata.edu.au/cadec/3378330)
- [INCEpTION kullanıcı kılavuzu: curation ve uyum](https://inception-project.github.io/releases/40.0/docs/user-guide.html)

# C · Modeller ve değerlendirme (Barış)

C, dört model ailesini (encoder, GLiNER, LLM, sözlük) aynı az-veri protokolüyle çalıştırır ve sonuçları istatistiksel olarak karşılaştırır. Prospektüs verisi etiketlenirken bütün hat TLNER üzerinde kurulur ve sınanır; prospektüs v1.0 geldiğinde yalnız `--data prosp` değişir.

Her iş paketi ayrı bir branch ve PR’dır (`c/<konu>`). PR açıklamasında: ne değişti, nasıl çalıştırılır, hangi sonuç üretildi. main’e doğrudan kod girmez.

## Ortam

- Python 3.12 sanal ortamı OneDrive dışında: `C:\Users\baris\venvs\trprospner`. Python 3.14’te GLiNER gibi paketlerin hazır sürümü olmayabilir; OneDrive binlerce küçük dosyayı eşitlemeye çalışır.
- PyTorch CUDA sürümü (`--index-url https://download.pytorch.org/whl/cu130`). Doğrulama: `torch.cuda.is_available()` → `True`, cihaz RTX 4050 Laptop (6 GB).
- 6 GB bellek sınırı: encoder’larda fp16 + batch 8 + gradient accumulation; 8–9B LLM’ler yalnız 4-bit (Ollama) ya da Colab/Kaggle GPU’da.

## PR 1 · `c/gpu-egitim` · Eğitim betiği ve ilk tam koşu

- [ ] `train_encoder.py`’ye `--fp16`, `--grad-accum`, `--eval-batch` seçenekleri.
- [ ] Uzun cümle raporu: 512 alt-parçayı aşan cümle sayısı ve kesilen token oranı `metrics.json`’a yazılır. Oran %1’in altındaysa kesme kalır; üstündeyse kayan pencere eklenir.
- [ ] `requirements-gpu.txt` ve README’de ortam kurulumu.
- [ ] TLNER tam train üzerinde BERTurk, tohum 1. Mikro/makro F1, tür bazında F1, süre.

**Geçme ölçütü:** GPU’da tam koşu bitiyor; F1 literatürdeki TLNER BERTurk sonucuyla aynı bantta (aşırı düşükse hata aranır).

## PR 2 · `c/kshot` · Az-veri alt kümeleri

Bu iş raporda A’nın Aşama 5’inde. TLNER kısmı C’nin deneylerini beklettiği için C yapar; prospektüs alt kümeleri v1.0 sonrası aynı betikle A tarafından üretilir.

- [ ] `src/data/make_kshot.py`: Yang & Katiyar (2020) açgözlü örnekleme. Türler seyrekten sık olana; her tür ≥ K olana kadar o türü içeren rastgele cümle eklenir.
- [ ] K ∈ {1, 5, 10, 20, 50, 100} × tohum 1–5 → `experiments/splits/tlner_K{K}_seed{s}.json` (`{"ids": [...], "counts": {...}}`).
- [ ] Doğrulama tablosu (`experiments/splits/tlner_summary.csv`): her dosyada tür başına gerçek örnek sayısı, cümle sayısı. Her tür ≥ K değilse hata.
- [ ] Birim testi: küçük sahte veriyle her türün ≥ K olduğu ve tohumla tekrarlanabilirlik.

**Geçme ölçütü:** 30 TLNER dosyası, doğrulama tablosu temiz, test geçiyor.

## PR 3 · `c/gliner` · GLiNER zero-shot

- [ ] `src/models/run_gliner.py`: `urchade/gliner_multi-v2.1`, eşik 0,5 sabit, iki etiket adı seti (Türkçe / İngilizce) `configs/labels_tlner.json` içinde.
- [ ] Karakter aralığı → token BIO çevirici (`src/eval/spans.py`) ve birim testleri: tam hizalı, kısmi hizalı, çakışan aralık.
- [ ] TLNER test üzerinde zero-shot (K = 0) iki etiket setiyle; `metrics.json` aynı biçimde.
- [ ] Az-veri ince ayar (K > 0) ayrı PR’da; gliner sürümü sabitlenir.

**Geçme ölçütü:** iki etiket setiyle K = 0 sonuçları tabloya girdi.

## PR 4 · `c/llm` · LLM prompting

- [ ] `src/models/run_llm.py`: Ollama `/api/chat`, `format` = JSON şeması (`{"varliklar": [{"metin", "tur"}]}`, `tur` enum), sıcaklık 0.
- [ ] Prompt: görev + her türün bir satırlık tanımı (`configs/`) + K alt kümesinden örnekler (cümle → JSON) + test cümlesi. K = 0 da çalışır.
- [ ] K ≥ 20 için örnek seçimi: test cümlesine BM25 ile en benzer örnekler, yalnız o K alt kümesinden; bağlam sınırı için en çok 20 örnek.
- [ ] Kaynak metne eşleme (`src/eval/spans.py`): soldan sağa, çakışmasız, token sınırına hizalı. Bulunamayan çıktı “uydurma”; oranı `metrics.json`’a.
- [ ] Önbellek: her istek ve cevap `experiments/cache/` altında JSONL; aynı istek tekrar modele gitmez.
- [ ] Kapalı API modeli için aynı arayüz; anahtar `.env`’de, depoya girmez. Bütçe kararı sonrası.

**Geçme ölçütü:** yerel bir modelle TLNER testinin bir alt kümesinde K = 0 ve K = 5 koşusu; uydurma oranı raporlanıyor.

## PR 5 · `c/eval` · Toplama ve anlamlılık

- [ ] `src/eval/collect.py`: tüm `experiments/runs/*/metrics.json` → tek tablo (`reports/results_tlner.csv`); eksik model × K × tohum kombinasyonlarını listeler.
- [ ] `src/eval/significance.py`: iki koşunun tahminleri üzerinde cümle düzeyinde eşleştirilmiş bootstrap (10.000 örnek); fark, %95 güven aralığı, p.
- [ ] `src/eval/make_report.py`: K’ya karşı F1 öğrenme eğrisi (log eksen, ortalama ± std), tür × K ısı haritası, kesişme K’si tablosu.

**Geçme ölçütü:** tek komutla tablo ve çizimler ham tahminlerden yeniden üretiliyor.

## PR 6 · `c/tlner-matris` · TLNER protokol koşuları

- [ ] BERTurk × K ∈ {1, 5, 10, 20, 50, 100, tam} × 5 tohum (35 koşu). Sonra XLM-R ve BioBERTurk (lisans cevabından sonra).
- [ ] GLiNER ve LLM için K = 0, 5, 10 (bütçeye göre).
- [ ] Sonuç özeti PR açıklamasında ve `reports/`’ta.

**Geçme ölçütü:** BERTurk için 35 koşunun hepsi tamam, öğrenme eğrisi çizildi.

## Prospektüs v1.0 sonrası

- [ ] Aynı matris `--data prosp` ile; A’nın prospektüs alt kümeleri.
- [ ] Sözlük tabanı A’dan, kirlenme alt seti B’den gelir; C ikisini de sonuç tablosuna ekler.
- [ ] Hata analizi için B’ye K = 10 ve tam veri tahminleri verilir.
- [ ] Makale: deney düzeneği, sonuçlar, tartışma; H1–H3’ün durumu.

## Açık kararlar

- BioBERTurk lisansı: yazarlara e-posta (Barış gönderir).
- Kapalı API modeli ve bütçe.
- Hangi açık LLM: Turkish-Gemma-9b mi, Trendyol-LLM-8B-T1 mi (6 GB’ta 4-bit, yavaşsa Colab).

## Kaynaklar

- [BERTurk](https://huggingface.co/dbmdz/bert-base-turkish-cased) · [BioBERTurk](https://huggingface.co/hazal/BioBERTurkcased-con-trM-trR) · [GLiNER multi v2.1](https://huggingface.co/urchade/gliner_multi-v2.1) · [GLiNER eğitim kılavuzu](https://urchade.github.io/GLiNER/training.html)
- [Yang & Katiyar, EMNLP 2020](https://aclanthology.org/2020.emnlp-main.516) · [Perez ve ark., True Few-Shot Learning](https://arxiv.org/abs/2105.11447)
- [Ollama structured outputs](https://docs.ollama.com/capabilities/structured-outputs) · [RAG tabanlı dinamik prompting (biyomedikal NER)](https://arxiv.org/pdf/2508.06504)
- [Dror ve ark., ACL 2018](https://aclanthology.org/P18-1128/) · [seqeval](https://pypi.org/project/seqeval)
