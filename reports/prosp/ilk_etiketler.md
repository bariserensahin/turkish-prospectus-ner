# Sonuçlar testin hangi etiketine bağlı?

Katı span mikro F1, tohum ortalaması ± std. `son`: yapay zekâ düzeltmesi ve hakemliğinden sonraki etiketler; `ilk A`, `ilk B`: kişilerin düzeltilmemiş etiketleri (`src/eval/first_labels.py`). `insan`: yalnız insan denetimli 13 havuz KT'siyle eğitim.

| Model | K | n | son | ilk A | ilk B |
| --- | --- | --- | --- | --- | --- |
| Turkish-Gemma-9b-T1-GGUF:Q4_K_M | 0 | 1 | 0.423 | 0.393 | 0.365 |
| bert-base-turkish-cased | 1 | 5 | 0.274 ± 0.021 | 0.267 ± 0.011 | 0.261 ± 0.008 |
| bert-base-turkish-cased | 5 | 5 | 0.355 ± 0.013 | 0.332 ± 0.019 | 0.322 ± 0.017 |
| bert-base-turkish-cased | 10 | 5 | 0.444 ± 0.040 | 0.401 ± 0.040 | 0.391 ± 0.038 |
| bert-base-turkish-cased | 20 | 5 | 0.515 ± 0.010 | 0.460 ± 0.016 | 0.441 ± 0.013 |
| bert-base-turkish-cased | insan | 5 | 0.576 ± 0.014 | 0.525 ± 0.011 | 0.497 ± 0.009 |
| bert-base-turkish-cased | full | 5 | 0.754 ± 0.007 | 0.668 ± 0.006 | 0.628 ± 0.005 |
| dictionary | 0 | 1 | 0.343 | 0.321 | 0.305 |
| gliner_multi-v2.1-en | 0 | 1 | 0.471 | 0.454 | 0.443 |
| gliner_multi-v2.1-tr | 0 | 1 | 0.472 | 0.455 | 0.445 |
| qwen3-vl:4b-instruct | 0 | 1 | 0.367 | 0.331 | 0.325 |
| qwen3-vl:4b-instruct | 1 | 5 | 0.517 ± 0.028 | 0.476 ± 0.026 | 0.443 ± 0.025 |
| qwen3-vl:4b-instruct | 5 | 5 | 0.545 ± 0.034 | 0.496 ± 0.032 | 0.464 ± 0.028 |
| qwen3-vl:4b-instruct | 10 | 5 | 0.557 ± 0.017 | 0.508 ± 0.014 | 0.473 ± 0.013 |
| qwen3-vl:4b-instruct | 20 | 5 | 0.567 ± 0.017 | 0.518 ± 0.012 | 0.484 ± 0.013 |
| xlm-roberta-base | 1 | 5 | 0.265 ± 0.021 | 0.253 ± 0.019 | 0.249 ± 0.015 |
| xlm-roberta-base | 5 | 5 | 0.349 ± 0.020 | 0.320 ± 0.018 | 0.307 ± 0.020 |
| xlm-roberta-base | 10 | 5 | 0.433 ± 0.047 | 0.386 ± 0.044 | 0.375 ± 0.036 |
| xlm-roberta-base | 20 | 5 | 0.478 ± 0.027 | 0.420 ± 0.034 | 0.405 ± 0.029 |
| xlm-roberta-base | insan | 5 | 0.436 ± 0.029 | 0.412 ± 0.021 | 0.408 ± 0.019 |
| xlm-roberta-base | full | 5 | 0.739 ± 0.009 | 0.649 ± 0.005 | 0.617 ± 0.008 |

Ortak 15 KT'de (267 birim) A ile B'nin ilk etiketleri arasında F1: 0.691.
