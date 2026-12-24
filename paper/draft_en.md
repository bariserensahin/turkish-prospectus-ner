# Few-Shot Named Entity Recognition in Turkish Patient Information Leaflets

> **Draft 1 (2026-12-24), translated from `taslak.md`.** Written by an AI assistant (Claude). The authors must read, correct and
> take responsibility for every sentence and reference. `[LLM]` = waiting for the running LLM experiments; `[AUTHORS]` = authors decide.

## Abstract

Patient information leaflets carry safety information such as side effects, dosage and frequency of use, but we found no public
named entity recognition (NER) dataset for Turkish leaflets. We introduce a dataset with 10 entity types: 30 test and 49 training
leaflets, with 2,663 entities in 1,418 units. We compare fine-tuned encoders (BERTurk, XLM-R), zero-shot GLiNER, a dictionary
baseline and large language models (LLMs) on the same few-shot subsets, and repeat the encoder and GLiNER experiments on Turkish
court decisions. In court decisions, encoders outperform GLiNER with a single example per type. In leaflets, GLiNER (F1 0.472) is
better than both encoders at K = 1 and 5, and even at K = 20 the encoders have no significant advantage; with the full training set
BERTurk reaches 0.754. `[LLM]` Most training labels and the final test decisions come from an LLM (Claude). Scored against the
annotators' original labels, the best result drops from 0.754 to 0.668 and 0.628, so we report both versions.

## 1. Introduction

Patient information leaflets (*kullanma talimatı*, KT) tell patients about the side effects, dosage and frequency of use of a
medicine. Extracting this information automatically is useful for drug safety monitoring and patient information tools. Annotated
datasets exist for English drug labels [3]; we found no public NER dataset for Turkish leaflets.

Annotation is expensive in a new domain. The practical question is therefore not how good a model is with plenty of data, but **how
far it can go with few examples**. We compare three model families under the same few-shot protocol: fine-tuned encoders, GLiNER
[5], which works zero-shot from label names, and LLMs that see the examples in the prompt.

Research questions:

- **RQ1.** Which model family gives the highest F1 with K examples per type?
- **RQ2.** From which K do fine-tuned encoders outperform zero-shot and prompt-based methods?
- **RQ3.** Is this threshold the same in leaflets and in legal text (TLNER [6])?
- **RQ4.** Which entity types can be learned from few examples, and which remain hard?

Contributions:

1. A NER dataset with 10 types and an annotation guideline for Turkish leaflets. Humans annotated the test texts and an LLM made the
   final decisions; the LLM annotated most of the training pool. The label source is recorded for each document (Section 3.4).
2. A comparison of model families on identical, fixed K-shot subsets.
3. A measurement of how much the reported scores change when the test labels are the annotators' original ones instead of the
   LLM-revised ones.

## 2. Related Work

**Turkish medical and legal NER.** Previous work covers NER on synthetic Turkish radiology reports [2] and LLM-based entity
extraction from mammography reports [10]. In the legal domain, TLNER [6] is a public dataset, which we use as a second domain. We
found no public Turkish dataset that focuses on medicine leaflets.

**Information extraction from drug labels.** SPL-ADR-200db [3] annotates adverse reactions in US drug labels. Our scheme adapts the
medication entities of n2c2 2018 (drug, dosage, frequency, route, form) and adds excipient and treatment types to suit
patient-directed text.

**Few-shot NER.** We select K examples per type with the greedy sampling of Yang and Katiyar [4]. Perez et al. [8] argue that tuning
on large validation sets overstates few-shot performance; we therefore use no validation set and fix the hyperparameters in advance.
Findings on LLMs versus encoders conflict [1, 9], and appear to depend on data size and domain.

## 3. Dataset

### 3.1 Corpus

The texts are approved leaflets from the public list of the Turkish Medicines and Medical Devices Agency (TİTCK). We kept only
products with one active ingredient, selected one leaflet per ingredient, and balanced the selection over the 14 main ATC groups. Of
170 selected leaflets, 5 had no text layer and were removed. The remaining 165 yield 24,833 units (sentences or bullet items) and
372,208 tokens. An identical boilerplate sentence is kept at most three times in the corpus.

Leaflets are split by active ingredient into 52 test and 113 pool documents, so no ingredient appears on both sides. We sampled 18
units per leaflet using section quotas. Of these leaflets, 30 test and 50 pool documents were set aside for annotation; one pool
leaflet with corrupted text was removed.

### 3.2 Annotation scheme

There are ten types: `ILAC` (drug), `ETKIN_MADDE` (active ingredient), `HASTALIK` (disease), `YAN_ETKI` (side effect), `DOZ`
(dosage), `SIKLIK_SURE` (frequency/duration), `YOL` (route), `FORM` (form), `YARDIMCI_MADDE` (excipient) and `TEDAVI` (treatment).
The same expression can be a disease or a side effect depending on context: "kalp krizi" (heart attack) is a disease in the
indications section and a side effect in the side-effect list. Labels are flat BIO (IOB2), so discontinuous entities cannot be
represented. Suffixes after an apostrophe are separate tokens and are not part of the entity.

### 3.3 Agreement

Two people independently annotated 15 of the test leaflets. The strict span F1 between their original labels is **0.691** (95% CI
0.628–0.752). It is 0.583 without `ILAC`, and 0.776 when boundary differences are tolerated. Agreement varies widely by type: `ILAC`
0.95 and `YAN_ETKI` 0.79, but `YOL` 0.27, `TEDAVI` 0.23 and `SIKLIK_SURE` 0.19. We report F1 instead of kappa because the number of
negative examples is undefined [7]. Of the 194 differences, 127 are entities that one annotator did not mark at all.

### 3.4 Label sources

**Table 1.** Who produced the labels.

| Set | Leaflets | Units | Entities | How it was annotated |
| --- | --- | --- | --- | --- |
| Test, double | 15 | 267 | 426 | Two people independently; an LLM resolved the differences |
| Test, single | 15 | 270 | 504 | One person; an LLM made 108 changes |
| Pool, reviewed | 13 | 234 | 454 | Human labels or LLM draft, reviewed by a human |
| Pool, model | 36 | 647 | 1,279 | LLM draft; not counted as human-reviewed |

The LLM is Claude Opus 5.6, which is therefore not among the compared models. It saw the test texts only after the annotators'
original labels had been backed up. **No human reviewed the decisions the LLM made on the test set.** We therefore do not describe
the dataset as manually annotated, and we report the main results against both the final and the original human labels.

One person did look at the drafts of 37 pool leaflets, but spent 28 seconds per document on average, and most of the labels added did
not follow the guideline. We did not use these changes and do not count these leaflets as reviewed.

## 4. Methods

### 4.1 Few-shot protocol

K is the minimum number of examples per type. Subsets are built greedily from the rarest type, stopping when every type reaches K
[4]; frequent types exceed K. For leaflets we use K ∈ {1, 5, 10, 20} and the full pool. K = 50 and 100 are not possible because
`YOL` occurs 41 times and `SIKLIK_SURE` 42 times in the pool. For TLNER we use K ∈ {1, 5, 10, 20, 50, 100} and the full training set.
There are 5 seeds per K, and all models use the same subsets.

### 4.2 Models

- **Encoders:** BERTurk (`dbmdz/bert-base-turkish-cased`) and XLM-R (`FacebookAI/xlm-roberta-base`). Learning rate 5e-5, effective
  batch size 16, 10 epochs with at least 200 steps. There is no validation set; settings were fixed before the experiments.
- **GLiNER:** `urchade/gliner_multi-v2.1`, zero-shot, with Turkish and English label names, threshold 0.5.
- **Dictionary:** longest match against brand and ingredient names in the TİTCK catalogue. It can only find `ILAC` and
  `ETKIN_MADDE`. The first version scored 0.075 on the test set because the catalogue stores brand names together with dose and form.
  After seeing this score we corrected the name parsing by inspecting the pool and scored the test set again. The catalogue also
  contains the names of the test products.
- **LLMs:** qwen3-vl 4B (`qwen3-vl:4b-instruct`), zero-shot and few-shot, and Turkish-Gemma-9b-T1 (4-bit), zero-shot only because
  of its running time. Both run locally. The sentences of the K-shot subset are given as examples in the prompt; when a subset has more than 20
  sentences, the 20 most similar to the test sentence (BM25) are used. Output is constrained by a JSON schema and temperature is 0.
  The models were tried on 30 pool sentences; nothing was tuned on the test set. Output not found in the sentence is counted as
  hallucination and reported separately. `[LLM]` number of seeds.

### 4.3 Evaluation

The main metric is strict span micro F1: both boundary and type must match. We also report F1 per type. Differences between models are
tested with a paired bootstrap (10,000 samples) with Holm correction. For leaflets we resample documents, because units within a leaflet are not
independent; TLNER has no document identifiers, so we resample sentences. The test captures only the uncertainty of the test sample;
variation due to subset selection is shown as ±.

We add two controls. Each prediction is also scored against the annotators' original test labels, and the encoders are also trained
only on the 13 human-reviewed pool leaflets.

## 5. Results

All numbers are strict span micro F1 unless stated otherwise; ± is the standard deviation over five seeds.

### 5.1 Leaflets

**Table 2.** Leaflet test set (30 leaflets, 930 entities), final labels. `[LLM]` rows to be added.

| Model | K = 0 | K = 1 | K = 5 | K = 10 | K = 20 | full |
| --- | --- | --- | --- | --- | --- | --- |
| BERTurk |  | 0.274 ± 0.021 | 0.355 ± 0.013 | 0.444 ± 0.040 | 0.515 ± 0.010 | 0.754 ± 0.007 |
| XLM-R |  | 0.265 ± 0.021 | 0.349 ± 0.020 | 0.433 ± 0.047 | 0.478 ± 0.027 | 0.739 ± 0.009 |
| GLiNER (tr) | 0.472 |  |  |  |  |  |
| GLiNER (en) | 0.471 |  |  |  |  |  |
| Dictionary | 0.343 |  |  |  |  |  |

Zero-shot GLiNER is better than both encoders at K = 1 and 5 (Holm p = 0.008). At K = 10 and 20 the differences are not significant:
at K = 20 BERTurk is ahead by 0.043 on average, but the confidence interval includes zero (−0.030 to +0.107). With the full pool the
encoders outperform GLiNER by at least 0.266 (p = 0.008). BERTurk and XLM-R differ significantly only at K = 20 (+0.037, p = 0.008).

**Figure 1.** Learning curve on leaflets (`reports/prosp/learning_curve.png`). `[LLM]` to be redrawn with English labels.

### 5.2 Comparison with legal text

**Table 3.** TLNER test set (189 sentences).

| Model | K = 0 | K = 1 | K = 5 | K = 10 | K = 20 | K = 50 | K = 100 | full |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| BERTurk |  | 0.595 ± 0.046 | 0.728 ± 0.030 | 0.787 ± 0.021 | 0.829 ± 0.022 | 0.874 ± 0.012 | 0.897 ± 0.008 | 0.950 ± 0.003 |
| XLM-R |  | 0.577 ± 0.054 | 0.687 ± 0.039 | 0.763 ± 0.019 | 0.808 ± 0.021 | 0.861 ± 0.016 | 0.892 ± 0.006 | 0.951 ± 0.003 |
| GLiNER (tr) | 0.378 |  |  |  |  |  |  |  |
| GLiNER (en) | 0.369 |  |  |  |  |  |  |  |

In legal text both encoders outperform GLiNER already at K = 1 (p = 0.007), while in leaflets they have no significant advantage up to
K = 20 (RQ2, RQ3). The threshold thus differs between the two datasets. The datasets also differ in the number of types, the density
of entities and the source of the labels, so we cannot attribute the difference to the domain alone.

### 5.3 Entity types

**Table 4.** F1 per type on leaflets, mean over seeds.

| Type | GLiNER (tr) | BERTurk K = 5 | BERTurk K = 20 | BERTurk full | XLM-R full |
| --- | --- | --- | --- | --- | --- |
| `ILAC` | 0.78 | 0.53 | 0.59 | 0.89 | 0.86 |
| `ETKIN_MADDE` | 0.49 | 0.44 | 0.50 | 0.71 | 0.72 |
| `HASTALIK` | 0.38 | 0.17 | 0.41 | 0.65 | 0.62 |
| `YAN_ETKI` | 0.30 | 0.28 | 0.58 | 0.82 | 0.76 |
| `DOZ` | 0.40 | 0.40 | 0.51 | 0.70 | 0.76 |
| `SIKLIK_SURE` | 0.00 | 0.34 | 0.55 | 0.54 | 0.59 |
| `YOL` | 0.13 | 0.10 | 0.35 | 0.43 | 0.47 |
| `FORM` | 0.00 | 0.28 | 0.46 | 0.65 | 0.61 |
| `YARDIMCI_MADDE` | 0.67 | 0.39 | 0.59 | 0.74 | 0.76 |
| `TEDAVI` | 0.00 | 0.13 | 0.34 | 0.54 | 0.63 |

With the full pool the best types for BERTurk are `ILAC` and `YAN_ETKI`, and the weakest is `YOL`. `YOL`, `TEDAVI` and `SIKLIK_SURE` are also
the types on which humans agree least (Section 3.3). We cannot separate how much of the low score comes from the model and how much
from label ambiguity (RQ4).

### 5.4 Effect of the test labels

**Table 5.** The same predictions scored against three versions of the test labels (all 30 leaflets). Annotators A and B differ only on
the 15 double-annotated leaflets; for the other 15, both versions contain the original labels of annotator C.

| Model | Final | Original A | Original B |
| --- | --- | --- | --- |
| GLiNER (tr) | 0.472 | 0.455 | 0.445 |
| Dictionary | 0.343 | 0.321 | 0.305 |
| BERTurk, K = 5 | 0.355 ± 0.013 | 0.332 ± 0.019 | 0.322 ± 0.017 |
| BERTurk, K = 20 | 0.515 ± 0.010 | 0.460 ± 0.016 | 0.441 ± 0.013 |
| BERTurk, reviewed pool only | 0.576 ± 0.014 | 0.525 ± 0.011 | 0.497 ± 0.009 |
| BERTurk, full pool | 0.754 ± 0.007 | 0.668 ± 0.006 | 0.628 ± 0.005 |
| XLM-R, reviewed pool only | 0.436 ± 0.029 | 0.412 ± 0.021 | 0.408 ± 0.019 |
| XLM-R, full pool | 0.739 ± 0.009 | 0.649 ± 0.005 | 0.617 ± 0.008 |

All scores drop against the original human labels. The absolute drop is largest with the full pool, where most training labels come from the LLM:
BERTurk goes from 0.754 to 0.668 and 0.628, whereas GLiNER goes from 0.472 to 0.455 and 0.445. This is consistent with the model
also learning the labelling habits of the LLM; omissions in the original labels that were later corrected act in the same direction.
The advantage of the full pool holds in all three versions. The order of BERTurk at K = 20 and GLiNER is reversed with the labels of B.

Encoders trained only on the 13 reviewed leaflets (234 units) score below those trained on the full pool (881 units). The two sets
differ in both size and label source, so this experiment cannot identify the cause.

## 6. Error Analysis

Errors were grouped automatically (mean count per run, 930 gold entities): boundary (right type, wrong span), type (right span), both,
missed and spurious.

**Table 6.** Error types on leaflets.

| Model | Correct | Boundary | Type | Both | Missed | Spurious |
| --- | --- | --- | --- | --- | --- | --- |
| GLiNER (tr) | 354 | 34 | 111 | 3 | 428 | 67 |
| Dictionary | 210 | 64 | 3 | 14 | 639 | 2 |
| BERTurk, K = 5 | 360 | 218 | 84 | 74 | 195 | 362 |
| BERTurk, K = 20 | 557 | 183 | 76 | 45 | 69 | 371 |
| BERTurk, full | 718 | 103 | 35 | 15 | 58 | 104 |
| XLM-R, full | 701 | 100 | 41 | 17 | 72 | 111 |

- At K = 1 BERTurk mostly misses entities (411); at K = 5 and 20 the main problems are spurious entities and wrong boundaries. With
  the full pool, spurious entities decrease, and boundary errors still make up about one third of all errors.
- GLiNER mainly misses entities, and the boundaries of those it finds are mostly correct. Its most frequent type error is labelling a
  side effect as a disease. This distinction depends on context (Section 3.2) and does not follow from the label name.
- Disease and side effect are also the most frequently confused pair for the encoders from K = 5 onwards.

`[AUTHORS]` Manual inspection of 100 errors per model family, if time allows; otherwise state that the grouping is automatic only.

## 7. Discussion and Limitations

- **Label source.** Most training labels and the final test decisions come from the same LLM. A model may look good on the test set
  because it learned the habits of that LLM. Scores on the original labels show the size of this effect but do not remove it.
- **Low human agreement.** Results for `YOL`, `TEDAVI` and `SIKLIK_SURE` should be read with caution.
- **Small test set.** With 30 leaflets and 537 units, confidence intervals are wide. A non-significant difference does not show that
  two models are equal.
- **One text type.** The leaflets are written for patients; the results may not generalize to texts for health professionals.
- **Data contamination.** The LLMs may have seen TİTCK texts during training.

## 8. Conclusion

In Turkish leaflets, a zero-shot model is the better choice when only a few examples per type are available; fine-tuned encoders need
considerably more data to pull ahead, unlike in legal text. `[LLM]` Results that rely on LLM-produced labels should also be reported against the original human labels, since the
difference was up to 0.126 F1 in our case.

## Data and Code Availability

`[AUTHORS]` The redistribution terms of the TİTCK texts have not been confirmed in writing. Until they are, only labels, unit
identifiers and a script that downloads and aligns the texts will be shared.

## Use of AI

Claude Opus 5.6 was used to revise and adjudicate the test labels, pre-annotate the pool, write code and draft and translate this text.
`[AUTHORS]` Adapt this statement to the rules of the venue.

## References

See [kaynaklar.md](kaynaklar.md). `[AUTHORS]` Verify every entry; the TLNER paper [6] is not verified yet.
