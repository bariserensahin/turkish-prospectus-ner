# Kaynaklar

Durum: **sayfa okundu** = yapay zekâ asistanı 2026-12-24'te sayfayı açıp kullandığımız bilgiyi kontrol etti. Bu, yazarın kaynağı okuması yerine geçmez.
Gönderimden önce her satırı bir yazar açıp doğrulayacak.

| No | Kaynak | Taslakta ne için | Durum |
| --- | --- | --- | --- |
| 1 | Naguib, Tannier, Névéol. *Few-shot clinical entity recognition in English, French and Spanish: masked language models outperform generative model prompting.* Findings of EMNLP 2024. [arXiv:2402.12801](https://arxiv.org/abs/2402.12801) | 14 veri setinde ince ayarlı maskeli modeller klinik alanda istemi geçiyor | sayfa okundu (özet) |
| 2 | Abdullahi ve ark. *Deep learning for named entity recognition in Turkish radiology reports.* Diagnostic and Interventional Radiology 31(5), 2025. [doi:10.4274/dir.2025.243100](https://dirjournal.org/articles/doi/dir.2025.243100) | 1.056 sentetik Türkçe rapor, 9 etiket, BioBERTurk F1 80,1 | sayfa okundu |
| 3 | Demner-Fushman ve ark. *A dataset of 200 structured product labels annotated for adverse drug reactions.* Scientific Data 5:180001, 2018. [PMC5789866](https://pmc.ncbi.nlm.nih.gov/articles/PMC5789866/) | İngilizce ilaç etiketi; ikili F: ilk 100 etikette %74,9, ikinci yarıda %85,5 | sayfa okundu |
| 4 | Yang, Katiyar. *Simple and Effective Few-Shot Named Entity Recognition with Structured Nearest Neighbor Learning.* EMNLP 2020. [2020.emnlp-main.516](https://aclanthology.org/2020.emnlp-main.516) | Açgözlü K örnekleme | PDF okundu (Algoritma 1: türler sıklığa göre artan sırada, destek kümesi açgözlü kurulur) |
| 5 | Zaratiana, Tomeh, Holat, Charnois. *GLiNER: Generalist Model for Named Entity Recognition using Bidirectional Transformer.* NAACL 2024. [2024.naacl-long.300](https://aclanthology.org/2024.naacl-long.300) | Etiket adıyla varlık çıkarımı | sayfa okundu |
| 6 | İncidelen, Aydoğan. TLNER, 2026. [Veri seti](https://huggingface.co/datasets/incidelen/TLNER) (CC BY-NC 4.0) | İkinci alan; 1.509 / 189 / 189 cümle, 7 tür | sayılar ve lisans okundu; **makale künyesi (J. King Saud Univ. Comput. Inf. Sci. 38, doi:10.1007/s44443-026-00915-z) doğrulanmadı** |
| 7 | Hripcsak, Rothschild. *Agreement, the F-Measure, and Reliability in Information Retrieval.* JAMIA 12(3), 2005. [PMC1090460](https://pmc.ncbi.nlm.nih.gov/articles/PMC1090460) | Kappa yerine F1; negatif örnek arttıkça kappa buna yaklaşır | sayfa okundu |
| 8 | Perez, Kiela, Cho. *True Few-Shot Learning with Language Models.* 2021. [arXiv:2105.11447](https://arxiv.org/abs/2105.11447) | Doğrulama setiyle ayar az örnekli başarıyı şişirir | sayfa okundu (özet); yayın yeri doğrulanmadı |
| 9 | Obeidat, Al Nahian, Kavuluru. *Do LLMs Surpass Encoders for Biomedical NER?* IEEE ICHI 2025. [arXiv:2504.00664](https://arxiv.org/abs/2504.00664) | 8B LLM'ler çoğu veri setinde kodlayıcıyı %2–8 geçiyor, çıkarımı çok daha pahalı | sayfa okundu (özet) |
| 10 | Akcali ve ark. *Automated Extraction of Key Entities from Non-English Mammography Reports Using NER with Prompt Engineering.* Bioengineering 12(2):168, 2025. [PMC11852152](https://pmc.ncbi.nlm.nih.gov/articles/PMC11852152/) | Gemini 1.5 Pro, 165 örnek, 85 test raporu, tam eşleşme makro F1 0,84 | sayfa okundu |

Künyesi eklenecekler: n2c2 2018 Track 2, BERTurk, XLM-R, seqeval, eşleştirilmiş bootstrap (Dror ve ark., 2018), Holm (1979),
Datasheets for Datasets, LLM'in kendisi.

"Açık bir Türkçe KT veri seti bulamadık" ifadesi: 2026-12-24'te bir web aramasıyla yenilendi, sonuç çıkmadı. Gönderimden önce arama tekrarlanmalı
(ACL Anthology, arXiv, Hugging Face, DergiPark).
