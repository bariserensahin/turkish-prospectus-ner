# PROSP: model farkları

Eşleştirilmiş bootstrap, 10000 örnek, 30 KT; tohum ortalaması. p: iki yönlü, Holm düzeltmeli (38 karşılaştırma). Üretim: `src/eval/compare_models.py`.

| A | K | B | K | F1 A | F1 B | Fark | %95 GA | p (Holm) |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| dictionary | 0 | gliner_multi-v2.1-en | 0 | 0.343 | 0.471 | -0.127 | -0.188 – -0.073 | 0.008 |
| dictionary | 0 | gliner_multi-v2.1-tr | 0 | 0.343 | 0.472 | -0.129 | -0.201 – -0.061 | 0.008 |
| gliner_multi-v2.1-en | 0 | gliner_multi-v2.1-tr | 0 | 0.471 | 0.472 | -0.001 | -0.030 – +0.026 | 1.000 |
| bert-base-turkish-cased | 1 | xlm-roberta-base | 1 | 0.274 | 0.265 | +0.009 | -0.003 – +0.022 | 1.000 |
| bert-base-turkish-cased | 1 | dictionary | 0 | 0.274 | 0.343 | -0.069 | -0.123 – -0.016 | 0.198 |
| bert-base-turkish-cased | 1 | gliner_multi-v2.1-en | 0 | 0.274 | 0.471 | -0.197 | -0.256 – -0.141 | 0.008 |
| bert-base-turkish-cased | 1 | gliner_multi-v2.1-tr | 0 | 0.274 | 0.472 | -0.198 | -0.262 – -0.141 | 0.008 |
| xlm-roberta-base | 1 | dictionary | 0 | 0.265 | 0.343 | -0.078 | -0.129 – -0.027 | 0.050 |
| xlm-roberta-base | 1 | gliner_multi-v2.1-en | 0 | 0.265 | 0.471 | -0.206 | -0.261 – -0.154 | 0.008 |
| xlm-roberta-base | 1 | gliner_multi-v2.1-tr | 0 | 0.265 | 0.472 | -0.207 | -0.268 – -0.152 | 0.008 |
| bert-base-turkish-cased | 5 | xlm-roberta-base | 5 | 0.355 | 0.349 | +0.006 | -0.010 – +0.022 | 1.000 |
| bert-base-turkish-cased | 5 | dictionary | 0 | 0.355 | 0.343 | +0.012 | -0.047 – +0.071 | 1.000 |
| bert-base-turkish-cased | 5 | gliner_multi-v2.1-en | 0 | 0.355 | 0.471 | -0.116 | -0.176 – -0.061 | 0.008 |
| bert-base-turkish-cased | 5 | gliner_multi-v2.1-tr | 0 | 0.355 | 0.472 | -0.117 | -0.183 – -0.061 | 0.008 |
| xlm-roberta-base | 5 | dictionary | 0 | 0.349 | 0.343 | +0.006 | -0.052 – +0.065 | 1.000 |
| xlm-roberta-base | 5 | gliner_multi-v2.1-en | 0 | 0.349 | 0.471 | -0.122 | -0.183 – -0.064 | 0.008 |
| xlm-roberta-base | 5 | gliner_multi-v2.1-tr | 0 | 0.349 | 0.472 | -0.123 | -0.191 – -0.062 | 0.008 |
| bert-base-turkish-cased | 10 | xlm-roberta-base | 10 | 0.444 | 0.433 | +0.012 | -0.006 – +0.030 | 1.000 |
| bert-base-turkish-cased | 10 | dictionary | 0 | 0.444 | 0.343 | +0.101 | +0.043 – +0.160 | 0.015 |
| bert-base-turkish-cased | 10 | gliner_multi-v2.1-en | 0 | 0.444 | 0.471 | -0.027 | -0.089 – +0.030 | 1.000 |
| bert-base-turkish-cased | 10 | gliner_multi-v2.1-tr | 0 | 0.444 | 0.472 | -0.028 | -0.097 – +0.034 | 1.000 |
| xlm-roberta-base | 10 | dictionary | 0 | 0.433 | 0.343 | +0.089 | +0.030 – +0.150 | 0.058 |
| xlm-roberta-base | 10 | gliner_multi-v2.1-en | 0 | 0.433 | 0.471 | -0.038 | -0.099 – +0.018 | 1.000 |
| xlm-roberta-base | 10 | gliner_multi-v2.1-tr | 0 | 0.433 | 0.472 | -0.040 | -0.108 – +0.022 | 1.000 |
| bert-base-turkish-cased | 20 | xlm-roberta-base | 20 | 0.515 | 0.478 | +0.037 | +0.018 – +0.059 | 0.008 |
| bert-base-turkish-cased | 20 | dictionary | 0 | 0.515 | 0.343 | +0.172 | +0.112 – +0.234 | 0.008 |
| bert-base-turkish-cased | 20 | gliner_multi-v2.1-en | 0 | 0.515 | 0.471 | +0.044 | -0.022 – +0.105 | 1.000 |
| bert-base-turkish-cased | 20 | gliner_multi-v2.1-tr | 0 | 0.515 | 0.472 | +0.043 | -0.030 – +0.107 | 1.000 |
| xlm-roberta-base | 20 | dictionary | 0 | 0.478 | 0.343 | +0.134 | +0.077 – +0.192 | 0.008 |
| xlm-roberta-base | 20 | gliner_multi-v2.1-en | 0 | 0.478 | 0.471 | +0.007 | -0.058 – +0.063 | 1.000 |
| xlm-roberta-base | 20 | gliner_multi-v2.1-tr | 0 | 0.478 | 0.472 | +0.006 | -0.065 – +0.069 | 1.000 |
| bert-base-turkish-cased | full | xlm-roberta-base | full | 0.754 | 0.739 | +0.015 | -0.003 – +0.034 | 1.000 |
| bert-base-turkish-cased | full | dictionary | 0 | 0.754 | 0.343 | +0.410 | +0.338 – +0.488 | 0.008 |
| bert-base-turkish-cased | full | gliner_multi-v2.1-en | 0 | 0.754 | 0.471 | +0.283 | +0.234 – +0.331 | 0.008 |
| bert-base-turkish-cased | full | gliner_multi-v2.1-tr | 0 | 0.754 | 0.472 | +0.281 | +0.229 – +0.330 | 0.008 |
| xlm-roberta-base | full | dictionary | 0 | 0.739 | 0.343 | +0.395 | +0.328 – +0.467 | 0.008 |
| xlm-roberta-base | full | gliner_multi-v2.1-en | 0 | 0.739 | 0.471 | +0.268 | +0.216 – +0.317 | 0.008 |
| xlm-roberta-base | full | gliner_multi-v2.1-tr | 0 | 0.739 | 0.472 | +0.266 | +0.211 – +0.317 | 0.008 |
