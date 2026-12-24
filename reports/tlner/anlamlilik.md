# TLNER: model farkları

Eşleştirilmiş bootstrap, 10000 örnek, 189 cümle; tohum ortalaması. p: iki yönlü, Holm düzeltmeli (36 karşılaştırma). Üretim: `src/eval/compare_models.py`.

| A | K | B | K | F1 A | F1 B | Fark | %95 GA | p (Holm) |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| gliner_multi-v2.1-en | 0 | gliner_multi-v2.1-tr | 0 | 0.369 | 0.378 | -0.009 | -0.028 – +0.009 | 0.707 |
| bert-base-turkish-cased | 1 | xlm-roberta-base | 1 | 0.595 | 0.577 | +0.018 | +0.002 – +0.033 | 0.128 |
| bert-base-turkish-cased | 1 | gliner_multi-v2.1-en | 0 | 0.595 | 0.369 | +0.225 | +0.191 – +0.258 | 0.007 |
| bert-base-turkish-cased | 1 | gliner_multi-v2.1-tr | 0 | 0.595 | 0.378 | +0.216 | +0.183 – +0.248 | 0.007 |
| xlm-roberta-base | 1 | gliner_multi-v2.1-en | 0 | 0.577 | 0.369 | +0.207 | +0.175 – +0.239 | 0.007 |
| xlm-roberta-base | 1 | gliner_multi-v2.1-tr | 0 | 0.577 | 0.378 | +0.198 | +0.166 – +0.230 | 0.007 |
| bert-base-turkish-cased | 5 | xlm-roberta-base | 5 | 0.728 | 0.687 | +0.041 | +0.024 – +0.058 | 0.007 |
| bert-base-turkish-cased | 5 | gliner_multi-v2.1-en | 0 | 0.728 | 0.369 | +0.358 | +0.323 – +0.394 | 0.007 |
| bert-base-turkish-cased | 5 | gliner_multi-v2.1-tr | 0 | 0.728 | 0.378 | +0.349 | +0.314 – +0.384 | 0.007 |
| xlm-roberta-base | 5 | gliner_multi-v2.1-en | 0 | 0.687 | 0.369 | +0.317 | +0.281 – +0.354 | 0.007 |
| xlm-roberta-base | 5 | gliner_multi-v2.1-tr | 0 | 0.687 | 0.378 | +0.309 | +0.272 – +0.344 | 0.007 |
| bert-base-turkish-cased | 10 | xlm-roberta-base | 10 | 0.787 | 0.763 | +0.025 | +0.011 – +0.039 | 0.007 |
| bert-base-turkish-cased | 10 | gliner_multi-v2.1-en | 0 | 0.787 | 0.369 | +0.418 | +0.381 – +0.453 | 0.007 |
| bert-base-turkish-cased | 10 | gliner_multi-v2.1-tr | 0 | 0.787 | 0.378 | +0.409 | +0.373 – +0.444 | 0.007 |
| xlm-roberta-base | 10 | gliner_multi-v2.1-en | 0 | 0.763 | 0.369 | +0.393 | +0.357 – +0.430 | 0.007 |
| xlm-roberta-base | 10 | gliner_multi-v2.1-tr | 0 | 0.763 | 0.378 | +0.384 | +0.348 – +0.419 | 0.007 |
| bert-base-turkish-cased | 20 | xlm-roberta-base | 20 | 0.829 | 0.808 | +0.021 | +0.009 – +0.033 | 0.007 |
| bert-base-turkish-cased | 20 | gliner_multi-v2.1-en | 0 | 0.829 | 0.369 | +0.459 | +0.423 – +0.495 | 0.007 |
| bert-base-turkish-cased | 20 | gliner_multi-v2.1-tr | 0 | 0.829 | 0.378 | +0.450 | +0.414 – +0.486 | 0.007 |
| xlm-roberta-base | 20 | gliner_multi-v2.1-en | 0 | 0.808 | 0.369 | +0.438 | +0.402 – +0.474 | 0.007 |
| xlm-roberta-base | 20 | gliner_multi-v2.1-tr | 0 | 0.808 | 0.378 | +0.429 | +0.393 – +0.465 | 0.007 |
| bert-base-turkish-cased | 50 | xlm-roberta-base | 50 | 0.874 | 0.861 | +0.013 | +0.002 – +0.023 | 0.128 |
| bert-base-turkish-cased | 50 | gliner_multi-v2.1-en | 0 | 0.874 | 0.369 | +0.504 | +0.467 – +0.542 | 0.007 |
| bert-base-turkish-cased | 50 | gliner_multi-v2.1-tr | 0 | 0.874 | 0.378 | +0.495 | +0.458 – +0.532 | 0.007 |
| xlm-roberta-base | 50 | gliner_multi-v2.1-en | 0 | 0.861 | 0.369 | +0.492 | +0.454 – +0.529 | 0.007 |
| xlm-roberta-base | 50 | gliner_multi-v2.1-tr | 0 | 0.861 | 0.378 | +0.483 | +0.446 – +0.519 | 0.007 |
| bert-base-turkish-cased | 100 | xlm-roberta-base | 100 | 0.897 | 0.892 | +0.005 | -0.003 – +0.013 | 0.707 |
| bert-base-turkish-cased | 100 | gliner_multi-v2.1-en | 0 | 0.897 | 0.369 | +0.527 | +0.489 – +0.565 | 0.007 |
| bert-base-turkish-cased | 100 | gliner_multi-v2.1-tr | 0 | 0.897 | 0.378 | +0.518 | +0.481 – +0.555 | 0.007 |
| xlm-roberta-base | 100 | gliner_multi-v2.1-en | 0 | 0.892 | 0.369 | +0.522 | +0.484 – +0.561 | 0.007 |
| xlm-roberta-base | 100 | gliner_multi-v2.1-tr | 0 | 0.892 | 0.378 | +0.513 | +0.476 – +0.550 | 0.007 |
| bert-base-turkish-cased | full | xlm-roberta-base | full | 0.950 | 0.951 | -0.002 | -0.009 – +0.005 | 0.707 |
| bert-base-turkish-cased | full | gliner_multi-v2.1-en | 0 | 0.950 | 0.369 | +0.580 | +0.542 – +0.619 | 0.007 |
| bert-base-turkish-cased | full | gliner_multi-v2.1-tr | 0 | 0.950 | 0.378 | +0.571 | +0.534 – +0.609 | 0.007 |
| xlm-roberta-base | full | gliner_multi-v2.1-en | 0 | 0.951 | 0.369 | +0.582 | +0.544 – +0.621 | 0.007 |
| xlm-roberta-base | full | gliner_multi-v2.1-tr | 0 | 0.951 | 0.378 | +0.573 | +0.536 – +0.610 | 0.007 |
