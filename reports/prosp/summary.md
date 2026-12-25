# PROSP sonuçları

Katı span mikro F1, ortalama ± std (koşu sayısı).

| Model | 0 | 1 | 5 | 10 | 20 | tam |
| --- | --- | --- | --- | --- | --- | --- |
| Turkish-Gemma-9b-T1-GGUF:Q4_K_M | 0.423 ± 0.000 (1) |  |  |  |  |  |
| bert-base-turkish-cased |  | 0.274 ± 0.021 (5) | 0.355 ± 0.013 (5) | 0.444 ± 0.040 (5) | 0.515 ± 0.010 (5) | 0.754 ± 0.007 (5) |
| dictionary | 0.343 ± 0.000 (1) |  |  |  |  |  |
| gliner_multi-v2.1-en | 0.471 ± 0.000 (1) |  |  |  |  |  |
| gliner_multi-v2.1-tr | 0.472 ± 0.000 (1) |  |  |  |  |  |
| qwen3-vl:4b-instruct | 0.367 ± 0.000 (1) | 0.517 ± 0.029 (5) | 0.545 ± 0.034 (5) | 0.556 ± 0.017 (5) | 0.567 ± 0.017 (5) |  |
| xlm-roberta-base |  | 0.265 ± 0.021 (5) | 0.349 ± 0.020 (5) | 0.433 ± 0.047 (5) | 0.478 ± 0.027 (5) | 0.739 ± 0.009 (5) |

## Kesişme K'si

Encoder'ın diğer modeli ortalamada ilk geçtiği K (diğer modelin o K'da sonucu yoksa en iyi sonucuyla kıyaslanır).

| Encoder | Diğer model | Kesişme K'si |
| --- | --- | --- |
| bert-base-turkish-cased | Turkish-Gemma-9b-T1-GGUF:Q4_K_M | 10 |
| bert-base-turkish-cased | dictionary | 5 |
| bert-base-turkish-cased | gliner_multi-v2.1-en | 20 |
| bert-base-turkish-cased | gliner_multi-v2.1-tr | 20 |
| bert-base-turkish-cased | qwen3-vl:4b-instruct | tam |
| xlm-roberta-base | Turkish-Gemma-9b-T1-GGUF:Q4_K_M | 10 |
| xlm-roberta-base | dictionary | 5 |
| xlm-roberta-base | gliner_multi-v2.1-en | 20 |
| xlm-roberta-base | gliner_multi-v2.1-tr | 20 |
| xlm-roberta-base | qwen3-vl:4b-instruct | tam |
