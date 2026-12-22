# TLNER sonuçları

Katı span mikro F1, ortalama ± std (koşu sayısı).

| Model | 0 | 1 | 5 | 10 | 20 | 50 | 100 | tam |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| bert-base-turkish-cased |  | 0.595 ± 0.046 (5) | 0.728 ± 0.030 (5) | 0.787 ± 0.021 (5) | 0.829 ± 0.022 (5) | 0.874 ± 0.012 (5) | 0.897 ± 0.008 (5) | 0.950 ± 0.003 (5) |
| gliner_multi-v2.1-en | 0.369 ± 0.000 (1) |  |  |  |  |  |  |  |
| gliner_multi-v2.1-tr | 0.378 ± 0.000 (1) |  |  |  |  |  |  |  |
| qwen3-vl:4b-instruct | 0.330 ± 0.000 (1) † |  | 0.650 ± 0.000 (1) † |  |  |  |  |  |
| xlm-roberta-base |  | 0.577 ± 0.054 (5) | 0.687 ± 0.039 (5) | 0.763 ± 0.019 (5) | 0.808 ± 0.021 (5) | 0.861 ± 0.016 (5) | 0.892 ± 0.006 (5) | 0.951 ± 0.003 (5) |

† Test setinin yalnız bir kısmında (ilk 60 / 189 cümle) koşturuldu; diğer satırlarla doğrudan karşılaştırma için significance.py ortak cümleleri kullanır.

## Kesişme K'si

Encoder'ın diğer modeli ortalamada ilk geçtiği K (diğer modelin o K'da sonucu yoksa en iyi sonucuyla kıyaslanır).

| Encoder | Diğer model | Kesişme K'si |
| --- | --- | --- |
| bert-base-turkish-cased | gliner_multi-v2.1-en | 1 |
| bert-base-turkish-cased | gliner_multi-v2.1-tr | 1 |
| bert-base-turkish-cased | qwen3-vl:4b-instruct | 5 |
| xlm-roberta-base | gliner_multi-v2.1-en | 1 |
| xlm-roberta-base | gliner_multi-v2.1-tr | 1 |
| xlm-roberta-base | qwen3-vl:4b-instruct | 5 |
