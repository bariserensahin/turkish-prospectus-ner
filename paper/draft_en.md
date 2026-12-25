# Few-Shot Named Entity Recognition in Turkish Patient Information Leaflets

**Barış Eren Şahin, Barış Ercan, Kani Can Köseoğlu**

> **Draft 4 (2026-12-25).** Written by an AI assistant (Claude). The authors must read, correct and take responsibility for every
> sentence and reference before submission.

## Abstract

Patient information leaflets carry safety information such as side effects, dosage and frequency of use, but we found no public
named entity recognition (NER) dataset for Turkish leaflets. We introduce a dataset with 10 entity types: 30 test and 49 training
leaflets, with 2,663 entities in 1,418 units. We compare fine-tuned encoders (BERTurk, XLM-R), zero-shot GLiNER, a dictionary
baseline and large language models (LLMs), giving the encoders and the few-shot LLM the same example subsets. With K = 1 to 10 examples per type, a 4B
LLM that sees the examples in its prompt (F1 0.517 to 0.557) is significantly better than both encoders, and its lead over BERTurk is no
longer significant at K = 20. Zero-shot GLiNER (0.472) also beats the encoders at K = 1 and 5. With the full training set BERTurk reaches 0.754,
the best result. On Turkish court decisions, in contrast, encoders outperform GLiNER with a single example per type. Most training
labels and the final test decisions come from an LLM (Claude), which is not among the compared models. Scored against the
annotators' original labels, the best result drops from 0.754 to 0.668 and 0.628, so we report both versions.

**Keywords:** named entity recognition, few-shot learning, Turkish, patient information leaflets, large language models

## 1. Introduction

Patient information leaflets (*kullanma talimatı*, KT) tell patients about the side effects, dosage and frequency of use of a
medicine. Extracting this information automatically is useful for drug safety monitoring and patient information tools. Annotated
datasets exist for English drug labels [1] and for Spanish and Italian product summaries [2, 3]; we found no public NER dataset
for Turkish leaflets.

Annotation is expensive in a new domain. The practical question is therefore not how good a model is with plenty of data, but **how
far it can go with few examples**. We compare three model families under the same few-shot protocol: fine-tuned encoders, GLiNER
[4], which works zero-shot from label names, and LLMs that see the examples in the prompt.

Research questions:

- **RQ1.** Which model family gives the highest F1 with K examples per type?
- **RQ2.** From which K do fine-tuned encoders outperform zero-shot and prompt-based methods?
- **RQ3.** Is this threshold the same in leaflets and in legal text (TLNER [5])?
- **RQ4.** Which entity types can be learned from few examples, and which remain hard?

Contributions:

1. A NER dataset with 10 types and an annotation guideline for Turkish leaflets. Humans annotated the test texts and an LLM made the
   final decisions; the LLM annotated most of the training pool. The label source is recorded for each document (Section 3.4).
2. A comparison of model families on identical, fixed K-shot subsets.
3. A measurement of how much the reported scores change when the test labels are the annotators' original ones instead of the
   LLM-revised ones.

## 2. Related Work

**NER on medicine texts.** Table 1 lists the corpora closest to ours. SPL-ADR-200db [1] annotates adverse reactions in US drug labels.
DrugSemantics [2] and PharmaER.IT [3] annotate Spanish and Italian summaries of product characteristics, which are written for health
professionals. LeMe-PT [6] collects Portuguese package leaflets, which are written for patients like ours, but it has no gold
entity annotation. Our dataset is close to DrugSemantics in size and number of types, and much smaller than PharmaER.IT.

**Table 1.** Corpora built from official medicine documents.

| Corpus | Language | Text | Documents | Types | Entities |
| --- | --- | --- | --- | --- | --- |
| SPL-ADR-200db [1] | English | Drug labels | 200 | Adverse reactions | 5,098 distinct reactions |
| DrugSemantics [2] | Spanish | Product summaries | 30 | 10 | More than 2,000 |
| PharmaER.IT, gold [3] | Italian | Product summaries | 57 | 4 | 16,833 |
| PharmaER.IT, silver [3] | Italian | Product summaries | 2,138 | 4 | 781,800 (automatic) |
| LeMe-PT [6] | Portuguese | Patient leaflets | 1,191 | None | None |
| Ours | Turkish | Patient leaflets | 79 | 10 | 2,663 |

Raithel et al. [7] annotate adverse reactions in German, French and Japanese patient forums, social media and clinical reports. Our
scheme adapts the medication entities of the 2018 n2c2 shared task [8] (drug, dosage, form, frequency, duration, route) and adds
excipients and treatments.

**Turkish medical NER.** Work on Turkish has focused on radiology: NER on synthetic radiology reports [9], LLM-based entity
extraction from mammography reports [10], and pretraining biomedical and clinical BERT models evaluated on radiology report classification
[11, 12].
Altinok [13] released a NER dataset of customer reviews of vitamins and supplements, whose types include disease, dosage and side
effect. MedNER-TR [14] uses about 2,000 sentences generated from templates. In our web searches (December 2026) we
found no public dataset of Turkish medicine leaflets.

**Turkish legal NER.** Çetindağ et al. [15] built a NER corpus of Turkish legal texts. We use the more recent TLNER [5] as
our second domain, which is publicly available.

**Few-shot NER.** We select K examples per type with the greedy sampling of Yang and Katiyar [16]. Perez et al. [17] argue that
tuning on large validation sets overstates few-shot performance; we therefore use no validation set and fix the hyperparameters in
advance. GLiNER [4] extracts entities from label names without training. Its biomedical variant, GLiNER-BioMed [18], reaches
a zero-shot micro F1 of 0.598 over eight biomedical datasets and 0.704 with 10 examples per type.

**LLMs versus fine-tuned encoders.** Earlier findings conflict. With 100 training examples, Jimenez Gutierrez et al. [19] find that GPT-3
performs worse than a fine-tuned BERT-sized model and gains less from additional data. Naguib et al. [20] also focus on 100 sentences and find that
fine-tuned masked language models outperform prompting on clinical text in three languages. Newer studies are more favourable to LLMs:
Obeidat et al. [21] find that they outperform encoders on most biomedical datasets at a much higher inference cost, and Ye and Mitchell
[22] report that they are closing the gap and are strongest in low-data settings. Choosing the prompt examples by similarity to the
input also helps [23]. LLM results in less-resourced languages can still be low, for example a micro F1 below 0.19 on Urdu health
headlines [24]. For Turkish, Pektezol et al. [25] study zero-shot and few-shot prompting for general NER with two LLMs.

**LLM-assisted labels.** Automatic pre-annotation followed by human validation reduces annotation effort [26], and the gold part of
PharmaER.IT was built this way [3]. LLM suggestions also influence annotators: Choi et al. [27] report anchoring in expert annotators, and Schroeder et
al. [28] show that suggestions shift the label distribution and raise the measured performance of LLMs evaluated on those labels.
Our annotators labelled the test set without suggestions, but an LLM revised the labels afterwards. We therefore keep the original labels
and measure the effect of the revision.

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

Table 2 lists the ten entity types. They cover the medicine (name, active ingredient, excipients, form), its use (dosage, frequency
and duration, route) and the medical content (diseases, side effects, treatments).

**Table 2.** Entity types, their frequency, and the agreement (F1) between two annotators on 15 test leaflets.

| Type | Meaning | Example | Test | Pool | Agreement |
| --- | --- | --- | --- | --- | --- |
| `ILAC` | Medicine name | İSOPTİN | 251 | 411 | 0.95 |
| `ETKIN_MADDE` | Active ingredient | digoksin (digoxin) | 68 | 96 | 0.76 |
| `HASTALIK` | Disease or condition | karaciğer yetmezliği (liver failure) | 126 | 302 | 0.58 |
| `YAN_ETKI` | Side effect | baş dönmesi (dizziness) | 240 | 444 | 0.79 |
| `DOZ` | Dosage | 40 mg | 59 | 105 | 0.46 |
| `SIKLIK_SURE` | Frequency or duration | günde bir kez (once a day) | 19 | 42 | 0.19 |
| `YOL` | Route of administration | ağızdan (by mouth) | 34 | 41 | 0.27 |
| `FORM` | Pharmaceutical form | film kaplı tablet (film-coated tablet) | 52 | 76 | 0.44 |
| `YARDIMCI_MADDE` | Excipient | sıvı vazelin (liquid paraffin) | 34 | 100 | 0.50 |
| `TEDAVI` | Treatment or drug class | ameliyat (surgery) | 47 | 116 | 0.23 |
| Total |  |  | 930 | 1,733 | 0.69 |

The same expression can be a disease or a side effect depending on context: "kalp krizi" (heart attack) is a disease in the
indications section and a side effect in the side-effect list. Labels are flat BIO (IOB2), so discontinuous entities cannot be
represented. Of the 537 test units, 128 contain no entity. Suffixes after an apostrophe are separate tokens and are not part of the entity.

### 3.3 Agreement

Two people independently annotated 15 of the test leaflets. The strict span F1 between their original labels is **0.691** (95% CI
0.628–0.752). It is 0.583 without `ILAC`, and 0.776 when boundary differences are tolerated. Agreement varies widely by type (Table 2), from 0.95 for
`ILAC` to 0.19 for `SIKLIK_SURE`; types with few examples have the least reliable values. We report F1 instead of kappa because the number of
negative examples is undefined [29]. Of the 194 differences, 127 are entities that one annotator did not mark at all.

### 3.4 Label sources

**Table 3.** Who produced the labels.

| Set | Leaflets | Units | Entities | How it was annotated |
| --- | --- | --- | --- | --- |
| Test, double | 15 | 267 | 426 | Two people independently; an LLM resolved the differences |
| Test, single | 15 | 270 | 504 | One person; an LLM made 108 changes |
| Pool, reviewed | 13 | 234 | 454 | Human labels or LLM draft, reviewed by a human |
| Pool, model | 36 | 647 | 1,279 | LLM draft; not counted as human-reviewed |

The LLM is Claude Opus 5.6, which is therefore not among the compared models. It saw the test texts only after the annotators'
original labels had been backed up. **No human reviewed the decisions the LLM made on the test set.** This differs from the usual
practice, in which people validate the automatic labels [3, 26]. We therefore do not describe
the dataset as manually annotated, and we report the main results against both the final and the original human labels.

One person did look at the drafts of 37 pool leaflets, but spent 28 seconds per document on average, and most of the labels added did
not follow the guideline. We did not use these changes and do not count these leaflets as reviewed.

## 4. Methods

### 4.1 Few-shot protocol

K is the minimum number of examples per type. Subsets are built greedily from the rarest type, stopping when every type reaches K
[16]; frequent types exceed K. For leaflets we use K ∈ {1, 5, 10, 20} and the full pool. K = 50 and 100 are not possible because
`YOL` occurs 41 times and `SIKLIK_SURE` 42 times in the pool. For TLNER we use K ∈ {1, 5, 10, 20, 50, 100} and the full training set.
There are 5 seeds per K, and all models use the same subsets.

The subsets are small. For leaflets they contain 4–6 units (17–29 entities) at K = 1, 16–20 at K = 5, 32–39 at K = 10 and 63–72 units
(237–263 entities) at K = 20. TLNER sentences are longer and denser, so the same K needs fewer sentences: 2 sentences (14–40 entities) at
K = 1 and 15–23 sentences (171–190 entities) at K = 20.

### 4.2 Models

- **Encoders:** BERTurk [30] (`dbmdz/bert-base-turkish-cased`) and XLM-R [31] (`FacebookAI/xlm-roberta-base`). Learning rate 5e-5, effective
  batch size 16, 10 epochs with at least 200 steps. There is no validation set; settings were fixed before the experiments.
- **GLiNER:** `urchade/gliner_multi-v2.1`, zero-shot, with Turkish and English label names, threshold 0.5.
- **Dictionary:** longest match against brand and ingredient names in the TİTCK catalogue. It can only find `ILAC` and
  `ETKIN_MADDE`. The first version scored 0.075 on the test set because the catalogue stores brand names together with dose and form.
  After seeing this score we corrected the name parsing by inspecting the pool and scored the test set again. The catalogue also
  contains the names of the test products.
- **LLMs:** Qwen3-VL 4B [32] (`qwen3-vl:4b-instruct`), zero-shot and few-shot (five seeds per K), and Turkish-Gemma-9b-T1 [33]
  (4-bit), zero-shot only because of its running time. Both run locally. The sentences of the K-shot subset are given as examples in the prompt; when a subset has more than 20
  sentences (K = 10 and 20), the 20 most similar to the test sentence (BM25 [34]) are used. Output is constrained by a JSON schema and temperature is 0.
  The models were tried on 30 pool sentences; prompts and settings were not tuned on the test set, apart from the output limit below. Output not found in the sentence is counted as
  hallucination and reported separately. The zero-shot runs had no output limit; after two
  Qwen3-VL outputs on the test set repeated endlessly, we limited few-shot outputs to 2,048 tokens. The full LLM experiments
  cover only the leaflets; on TLNER we have a preliminary run on the first 60 test sentences.

### 4.3 Evaluation

The main metric is strict span micro F1: both boundary and type must match, computed with seqeval [35]. We also report F1 per type. Differences between models are
tested with a paired bootstrap [36] (10,000 samples) with Holm correction [37]. For leaflets we resample documents, because units within a leaflet are not
independent; TLNER has no document identifiers, so we resample sentences. The test captures only the uncertainty of the test sample;
variation due to subset selection is shown as ±.

The correction covers all 95 comparisons on the leaflets; with 10,000 samples the smallest corrected p-value it can give is 0.019.

We add two controls. Each prediction is also scored against the annotators' original test labels, and the encoders are also trained
only on the 13 human-reviewed pool leaflets.

## 5. Results

All numbers are strict span micro F1 unless stated otherwise; ± is the standard deviation over five seeds.

### 5.1 Leaflets

**Table 4.** Leaflet test set (30 leaflets, 930 entities), final labels.

| Model | K = 0 | K = 1 | K = 5 | K = 10 | K = 20 | full |
| --- | --- | --- | --- | --- | --- | --- |
| BERTurk |  | 0.274 ± 0.021 | 0.355 ± 0.013 | 0.444 ± 0.040 | 0.515 ± 0.010 | 0.754 ± 0.007 |
| XLM-R |  | 0.265 ± 0.021 | 0.349 ± 0.020 | 0.433 ± 0.047 | 0.478 ± 0.027 | 0.739 ± 0.009 |
| Qwen3-VL 4B | 0.367 | 0.517 ± 0.028 | 0.545 ± 0.034 | 0.557 ± 0.017 | 0.567 ± 0.017 |  |
| Turkish-Gemma 9B | 0.423 |  |  |  |  |  |
| GLiNER (tr) | 0.472 |  |  |  |  |  |
| GLiNER (en) | 0.471 |  |  |  |  |  |
| Dictionary | 0.343 |  |  |  |  |  |

**Few examples.** Qwen3-VL has the highest mean F1 at every K from 1 to 20 (RQ1). Its lead over both encoders is significant at K = 1, 5
and 10 (Holm p = 0.019). At K = 20 it is still ahead of XLM-R (+0.089, p = 0.019), but the difference from BERTurk (+0.052) is not
significant after correction (p = 0.98). A few examples matter: one example per type raises Qwen3-VL from 0.367 to 0.517
(p = 0.019). After that the curve flattens. This is partly by design, since the prompt never holds more than 20 sentences.

**No examples.** Zero-shot GLiNER is better than both encoders at K = 1 and 5 (p = 0.019) and better than zero-shot Qwen3-VL
(+0.105, p = 0.019); its difference from Turkish-Gemma is not significant. Few-shot Qwen3-VL has a higher mean than GLiNER at every K, but
against GLiNER with Turkish label names no difference is significant after correction (K = 20: +0.095, 95% CI 0.032 to 0.154, p = 0.12); against
the English label names only K = 20 is (p = 0.035).

**Full pool.** At K = 10 and 20 the encoders do not differ significantly from GLiNER. With the full pool they outperform GLiNER by at least
0.266 and Qwen3-VL at K = 20 by at least 0.171 (p = 0.019). BERTurk and XLM-R differ significantly only at K = 20 (+0.037,
p = 0.019).

![Learning curve on leaflets](figure1.png)

**Figure 1.** Learning curve on leaflets, final labels. Bands show ± one standard deviation over five seeds; K is not drawn to scale.

### 5.2 Comparison with legal text

**Table 5.** TLNER test set (189 sentences).

| Model | K = 0 | K = 1 | K = 5 | K = 10 | K = 20 | K = 50 | K = 100 | full |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| BERTurk |  | 0.595 ± 0.046 | 0.728 ± 0.030 | 0.787 ± 0.021 | 0.829 ± 0.022 | 0.874 ± 0.012 | 0.897 ± 0.008 | 0.950 ± 0.003 |
| XLM-R |  | 0.577 ± 0.054 | 0.687 ± 0.039 | 0.763 ± 0.019 | 0.808 ± 0.021 | 0.861 ± 0.016 | 0.892 ± 0.006 | 0.951 ± 0.003 |
| GLiNER (tr) | 0.378 |  |  |  |  |  |  |  |
| GLiNER (en) | 0.369 |  |  |  |  |  |  |  |

In legal text both encoders outperform GLiNER already at K = 1 (p = 0.007), while in leaflets they have no significant advantage over it up to
K = 20 (RQ2, RQ3). The number of labelled entities does not explain this: at K = 20 the leaflet subsets contain more entities than the
TLNER subsets, yet BERTurk reaches 0.515 on leaflets and 0.829 on TLNER.

A preliminary LLM run points in the same direction. On the first 60 TLNER test sentences (341 entities), Qwen3-VL scores 0.330 without
examples and 0.650 at K = 5 with a single seed. On the same sentences BERTurk scores 0.589 at K = 1 and 0.714 at K = 5. BERTurk is thus
ahead of the LLM at K = 5 (+0.063, 95% CI 0.016 to 0.107, uncorrected), whereas in leaflets it is 0.190 behind at the same K. The datasets
also differ in the number of types and the source of the labels, so we cannot attribute the difference to the domain alone.

### 5.3 Entity types

**Table 6.** F1 per type on leaflets, mean over seeds.

| Type | GLiNER (tr) | Qwen3-VL K = 20 | BERTurk K = 5 | BERTurk K = 20 | BERTurk full | XLM-R full |
| --- | --- | --- | --- | --- | --- | --- |
| `ILAC` | 0.78 | 0.78 | 0.53 | 0.59 | 0.89 | 0.86 |
| `ETKIN_MADDE` | 0.49 | 0.69 | 0.44 | 0.50 | 0.71 | 0.72 |
| `HASTALIK` | 0.38 | 0.39 | 0.17 | 0.41 | 0.65 | 0.62 |
| `YAN_ETKI` | 0.30 | 0.56 | 0.28 | 0.58 | 0.82 | 0.76 |
| `DOZ` | 0.40 | 0.63 | 0.40 | 0.51 | 0.70 | 0.76 |
| `SIKLIK_SURE` | 0.00 | 0.27 | 0.34 | 0.55 | 0.54 | 0.59 |
| `YOL` | 0.13 | 0.29 | 0.10 | 0.35 | 0.43 | 0.47 |
| `FORM` | 0.00 | 0.47 | 0.28 | 0.46 | 0.65 | 0.61 |
| `YARDIMCI_MADDE` | 0.67 | 0.74 | 0.39 | 0.59 | 0.74 | 0.76 |
| `TEDAVI` | 0.00 | 0.48 | 0.13 | 0.34 | 0.54 | 0.63 |

At K = 20 Qwen3-VL is ahead of BERTurk mainly on `ILAC`, `ETKIN_MADDE`, `YARDIMCI_MADDE`, `DOZ` and `TEDAVI`, and clearly behind on
`SIKLIK_SURE`. With the full pool the best types for BERTurk are `ILAC` and `YAN_ETKI`, and the weakest is `YOL`. `YOL`, `TEDAVI` and `SIKLIK_SURE` are also
the types on which humans agree least (Section 3.3). We cannot separate how much of the low score comes from the model and how much
from label ambiguity (RQ4).

### 5.4 Effect of the test labels

**Table 7.** The same predictions scored against three versions of the test labels (all 30 leaflets). Annotators A and B differ only on
the 15 double-annotated leaflets; for the other 15, both versions contain the original labels of annotator C.

| Model | Final | Original A | Original B |
| --- | --- | --- | --- |
| GLiNER (tr) | 0.472 | 0.455 | 0.445 |
| Dictionary | 0.343 | 0.321 | 0.305 |
| Turkish-Gemma, zero-shot | 0.423 | 0.393 | 0.365 |
| Qwen3-VL, zero-shot | 0.367 | 0.331 | 0.325 |
| Qwen3-VL, K = 1 | 0.517 ± 0.028 | 0.476 ± 0.026 | 0.443 ± 0.025 |
| Qwen3-VL, K = 20 | 0.567 ± 0.017 | 0.518 ± 0.012 | 0.484 ± 0.013 |
| BERTurk, K = 5 | 0.355 ± 0.013 | 0.332 ± 0.019 | 0.322 ± 0.017 |
| BERTurk, K = 20 | 0.515 ± 0.010 | 0.460 ± 0.016 | 0.441 ± 0.013 |
| BERTurk, reviewed pool only | 0.576 ± 0.014 | 0.525 ± 0.011 | 0.497 ± 0.009 |
| BERTurk, full pool | 0.754 ± 0.007 | 0.668 ± 0.006 | 0.628 ± 0.005 |
| XLM-R, reviewed pool only | 0.436 ± 0.029 | 0.412 ± 0.021 | 0.408 ± 0.019 |
| XLM-R, full pool | 0.739 ± 0.009 | 0.649 ± 0.005 | 0.617 ± 0.008 |

All scores drop against the original human labels. The absolute drop is largest with the full pool, where most training labels come from the LLM:
BERTurk goes from 0.754 to 0.668 and 0.628, whereas GLiNER goes from 0.472 to 0.455 and 0.445. This is consistent with the model
also learning the labelling habits of the LLM; omissions in the original labels that were later corrected act in the same direction.
The advantage of the full pool holds in all three versions. Qwen3-VL at K = 20 stays ahead of BERTurk at K = 20 in all three. Two close
orders are not stable: with the labels of B, GLiNER is level with BERTurk at K = 20 and with Qwen3-VL at K = 1.

Encoders trained only on the 13 reviewed leaflets (234 units) score below those trained on the full pool (881 units). The two sets
differ in both size and label source, so this experiment cannot identify the cause.

## 6. Error Analysis

Errors were grouped automatically (mean count per run, 930 gold entities): boundary (right type, wrong span), type (right span), both,
missed and spurious.

**Table 8.** Error types on leaflets.

| Model | Correct | Boundary | Type | Both | Missed | Spurious |
| --- | --- | --- | --- | --- | --- | --- |
| GLiNER (tr) | 354 | 34 | 111 | 3 | 428 | 67 |
| Dictionary | 210 | 64 | 3 | 14 | 639 | 2 |
| Turkish-Gemma, zero-shot | 462 | 109 | 83 | 38 | 238 | 560 |
| Qwen3-VL, zero-shot | 482 | 144 | 119 | 44 | 141 | 907 |
| Qwen3-VL, K = 20 | 633 | 104 | 59 | 22 | 112 | 485 |
| BERTurk, K = 5 | 360 | 218 | 84 | 74 | 195 | 362 |
| BERTurk, K = 20 | 557 | 183 | 76 | 45 | 69 | 371 |
| BERTurk, full | 718 | 103 | 35 | 15 | 58 | 104 |
| XLM-R, full | 701 | 100 | 41 | 17 | 72 | 111 |

- At K = 1 BERTurk mostly misses entities (411); at K = 5 and 20 the main problems are spurious entities and wrong boundaries. With
  the full pool, spurious entities decrease, and boundary errors still make up about one third of all errors.
- GLiNER mainly misses entities, and the boundaries of those it finds are mostly correct. Its most frequent type error is labelling a
  side effect as a disease. This distinction depends on context (Section 3.2) and does not follow from the label name.
- The LLMs mainly add spurious entities. Examples reduce them for Qwen3-VL (from 907 to 485), but at K = 20 it still produces far more
  than BERTurk with the full pool. Strings that do not occur in the sentence are rarer: 4.5% of the strings returned by zero-shot Qwen3-VL, 2.1–5.4%
  with examples, and 12.9% for Turkish-Gemma. Two zero-shot outputs of Qwen3-VL were invalid because the model kept repeating itself; one
  few-shot output was also invalid.
- Disease and side effect are also the most frequently confused pair for the encoders from K = 5 onwards.

The grouping is automatic only; we did not inspect the errors by hand.

## 7. Discussion

**Which model to use (RQ1, RQ2).** On leaflets the answer depends on the amount of labelled data. With no examples, GLiNER has the highest
score. With a handful of sentences, showing them to a 4B LLM works much better than fine-tuning an encoder on them. With 881 labelled
units, fine-tuning is clearly better. We did not test sizes between K = 20 (63–72 units) and the full pool, so the point where encoders
overtake the LLM lies somewhere in that range. The LLM is also slow: with examples in the prompt it needed about 4 to 7 seconds per sentence
on a laptop GPU with 6 GB of memory.

**Leaflets versus legal text (RQ3).** The thresholds are not the same. One possible reason is that several leaflet types cannot be recognized
from their surface form: the same phrase may be a disease or a side effect depending on the section, while legal types such as dates and
case numbers follow more regular patterns. We did not test this explanation.

**Entity types (RQ4).** Medicine names are among the easiest types for every model. Route and frequency expressions stay difficult even with the full
pool, and they are also rare and inconsistently labelled by humans. More training data alone may therefore not be enough; the guideline
for these types also needs work.

**Relation to earlier work.** Studies with about 100 training examples found fine-tuned encoders ahead of prompting [19, 20]. Our
largest few-shot subsets (63–72 units) come close to that size, and there the lead of the LLM over BERTurk is no longer significant. The LLM wins
clearly only with smaller subsets. The shape of our curves also fits those studies: Naguib et al. report, for one pair of models, that the
fine-tuned model loses performance faster than the prompted one as examples decrease from 100 to 25, and GPT-3 gained less from additional
data than fine-tuned models did [19]. Our LLM is also newer than the ones in these two studies, so size is not the only difference.
The advantage of LLMs with little data agrees with Ye and Mitchell [22].

**Automatic labels for training.** In PharmaER.IT, adding automatically labelled documents to the training set raised the F1 of six encoders by 4 to 10 points on an
expert-validated test set [3]. Our best results also use a pool that is mostly labelled by an LLM. Unlike theirs, our final test labels were
decided by the same LLM, so part of our gain may reflect shared labelling habits (Section 5.4).

## 8. Limitations

- **Label source.** Most training labels and the final test decisions come from the same LLM. A model may look good on the test set
  because it learned the habits of that LLM, in line with the inflated scores reported for LLM-assisted labels [28]. Scores on the original labels show the size of this effect but do not remove it.
- **Low human agreement.** Our agreement (0.691) is lower than that of DrugSemantics (0.79) [2], although the schemes and measures
  are not identical. Low agreement also limits how high a model can score on the original labels. Results for `YOL`, `TEDAVI` and `SIKLIK_SURE` should be read with caution.
- **Small test set.** With 30 leaflets and 537 units, confidence intervals are wide. A non-significant difference does not show that
  two models are equal.
- **Legal comparison.** The LLM result on TLNER comes from one seed and 60 sentences and is only indicative.
- **LLM setup.** We tested two small, locally run LLMs, one of them only zero-shot, and at most 20 example sentences per prompt. Larger models or
  longer prompts may do better, so our results do not show what LLMs can reach in general.
- **Models not covered.** We did not test biomedical GLiNER variants [18], Turkish biomedical encoders such as BioBERTurk [11], or fine-tuned GLiNER; they may
  change the comparison.
- **One text type.** The leaflets are written for patients; the results may not generalize to texts for health professionals.
- **Data contamination.** The LLMs may have seen TİTCK texts during training.

## 9. Conclusion

In Turkish leaflets, the best choice depends on how much labelled data is available. With 1 to 10 examples per type, a small LLM that sees
them in its prompt is better than a fine-tuned encoder. Without any examples, GLiNER is a strong baseline that the few-shot LLM did
not significantly beat with Turkish label names. With 881 labelled units, fine-tuned encoders are clearly best. In legal text the
encoders overtake GLiNER already at one example per type, so a threshold measured on one dataset should not be carried over to another. Results that rely on LLM-produced labels should
also be reported against the original human labels, since the difference was up to 0.126 F1 in our case.

## Data and Code Availability

The redistribution terms of the TİTCK texts have not been confirmed in writing. Until they are, only labels, unit
identifiers and a script that downloads and aligns the texts will be shared.

## Use of AI

Claude Opus 5.6 was used to revise and adjudicate the test labels, pre-annotate the pool, write code and draft and translate this text.

## References

1. Demner-Fushman, D., Shooshan, S. E., Rodriguez, L., Aronson, A. R., Lang, F., Rogers, W., Roberts, K., & Tonning, J. (2018). A dataset of 200 structured product labels annotated for adverse drug reactions. *Scientific Data*, 5, 180001. https://doi.org/10.1038/sdata.2018.1
2. Moreno, I., Boldrini, E., Moreda, P., & Romá-Ferri, M. T. (2017). DrugSemantics: A corpus for named entity recognition in Spanish Summaries of Product Characteristics. *Journal of Biomedical Informatics*, 72, 8–22. https://doi.org/10.1016/j.jbi.2017.06.013
3. Zugarini, A., & Rigutini, L. (2025). PharmaER.IT: An Italian dataset for entity recognition in the pharmaceutical domain. *Proceedings of the Eleventh Italian Conference on Computational Linguistics (CLiC-it 2025)*, 1171–1180. https://aclanthology.org/2025.clicit-1.110/
4. Zaratiana, U., Tomeh, N., Holat, P., & Charnois, T. (2024). GLiNER: Generalist model for named entity recognition using bidirectional transformer. *NAACL 2024*, 5364–5376. https://doi.org/10.18653/v1/2024.naacl-long.300
5. İncidelen, M., & Aydoğan, M. (2026). A workflow-oriented and risk-aware system for Turkish legal named entity recognition: Integrating transformer-based models with legal knowledge graphs. *Journal of King Saud University Computer and Information Sciences*, 38(6), 513. https://doi.org/10.1007/s44443-026-00915-z
6. Simões, A., & Gamallo, P. (2021). LeMe-PT: A medical package leaflet corpus for Portuguese. *10th Symposium on Languages, Applications and Technologies (SLATE 2021)*, OASIcs 94, 10:1–10:10. https://doi.org/10.4230/OASIcs.SLATE.2021.10
7. Raithel, L., Yeh, H.-S., Yada, S., et al. (2024). A dataset for pharmacovigilance in German, French, and Japanese: Annotating adverse drug reactions across languages. *LREC-COLING 2024*, 395–414. https://aclanthology.org/2024.lrec-main.36/
8. Henry, S., Buchan, K., Filannino, M., Stubbs, A., & Uzuner, O. (2020). 2018 n2c2 shared task on adverse drug events and medication extraction in electronic health records. *Journal of the American Medical Informatics Association*, 27(1), 3–12. https://doi.org/10.1093/jamia/ocz166
9. Abdullahi, A. A., Ganiz, M. C., Koç, U., Gökhan, M. B., Aydın, C., & Özdemir, A. B. (2025). Deep learning for named entity recognition in Turkish radiology reports. *Diagnostic and Interventional Radiology*, 31(5). https://doi.org/10.4274/dir.2025.243100
10. Akcali, Z., Cubuk, H. S., Oguz, A., et al. (2025). Automated extraction of key entities from non-English mammography reports using named entity recognition with prompt engineering. *Bioengineering*, 12(2), 168. https://doi.org/10.3390/bioengineering12020168
11. Türkmen, H., Dikenelli, O., Eraslan, C., Çallı, M. C., & Özbek, S. S. (2023). BioBERTurk: Exploring Turkish biomedical language model development strategies in low-resource setting. *Journal of Healthcare Informatics Research*, 7(4), 433–446. https://doi.org/10.1007/s41666-023-00140-7
12. Türkmen, H., Dikenelli, O., Eraslan, C., Çallı, M. C., & Özbek, S. S. (2023). Harnessing the power of BERT in the Turkish clinical domain: Pretraining approaches for limited data scenarios. *Proceedings of the 5th Clinical Natural Language Processing Workshop*, 161–170. https://doi.org/10.18653/v1/2023.clinicalnlp-1.22
13. Altinok, D. (2023). A diverse set of freely available linguistic resources for Turkish. *ACL 2023 (Volume 1: Long Papers)*, 13739–13750. https://doi.org/10.18653/v1/2023.acl-long.768
14. Kaya, T. (2025). Building MedNER-TR: A Turkish medical NER baseline in 7 hours [Blog post]. Hugging Face. https://huggingface.co/blog/tugrulkaya/medical-ner-baseline
15. Çetindağ, C., Yazıcıoğlu, B., & Koç, A. (2023). Named-entity recognition in Turkish legal texts. *Natural Language Engineering*, 29(3), 615–642. https://doi.org/10.1017/S1351324922000304
16. Yang, Y., & Katiyar, A. (2020). Simple and effective few-shot named entity recognition with structured nearest neighbor learning. *EMNLP 2020*, 6365–6375. https://doi.org/10.18653/v1/2020.emnlp-main.516
17. Perez, E., Kiela, D., & Cho, K. (2021). True few-shot learning with language models. *Advances in Neural Information Processing Systems 34 (NeurIPS 2021)*. https://arxiv.org/abs/2105.11447
18. Yazdani, A., Stepanov, I., & Teodoro, D. (2026). GLiNER-BioMed: A suite of efficient models for open biomedical named entity recognition. *Bioinformatics*, 42(6), btag322. https://doi.org/10.1093/bioinformatics/btag322
19. Jimenez Gutierrez, B., McNeal, N., Washington, C., Chen, Y., Li, L., Sun, H., & Su, Y. (2022). Thinking about GPT-3 in-context learning for biomedical IE? Think again. *Findings of EMNLP 2022*, 4497–4512. https://doi.org/10.18653/v1/2022.findings-emnlp.329
20. Naguib, M., Tannier, X., & Névéol, A. (2024). Few-shot clinical entity recognition in English, French and Spanish: Masked language models outperform generative model prompting. *Findings of EMNLP 2024*, 6829–6852. https://doi.org/10.18653/v1/2024.findings-emnlp.400
21. Obeidat, M. S., Al Nahian, M. S., & Kavuluru, R. (2025). Do LLMs surpass encoders for biomedical NER? *2025 IEEE 13th International Conference on Healthcare Informatics (ICHI)*, 352–358. https://doi.org/10.1109/ICHI64645.2025.00048
22. Ye, C., & Mitchell, C. S. (2026). Where do LLMs currently stand on biomedical NER in both clean and noisy settings? *Findings of EACL 2026*, 977–1001. https://doi.org/10.18653/v1/2026.findings-eacl.51
23. Ge, Y., Das, S., Guo, Y., & Sarker, A. (2025). Retrieval augmented generation based dynamic prompting for few-shot biomedical named entity recognition using large language models. arXiv:2508.06504. https://arxiv.org/abs/2508.06504
24. Nasim, B., Latif, K., Zohair, M., Asif, M. H., & Nasim, Z. (2026). Evaluating large language models for medical named entity recognition in Urdu: A benchmark study. *Proceedings of the Second Workshop on Challenges in Processing South Asian Languages (CHiPSAL 2026)*, 40–48. https://aclanthology.org/2026.chipsal-1.5/
25. Pektezol, A. S., Ulugergerli, A. B., Öztoklu, V., & Demir, Ş. (2024). Does prompt engineering help Turkish named entity recognition? *2024 9th International Conference on Computer Science and Engineering (UBMK)*, 233–237. https://doi.org/10.1109/UBMK63289.2024.10773605
26. Goel, A., Gueta, A., Gilon, O., et al. (2023). LLMs accelerate annotation for medical information extraction. *Machine Learning for Health (ML4H) Symposium 2023*. https://arxiv.org/abs/2312.02296
27. Choi, A. S., Akter, S. S., Singh, J. P., & Anastasopoulos, A. (2024). The LLM effect: Are humans truly using LLMs, or are they being influenced by them instead? *EMNLP 2024*, 22032–22054. https://doi.org/10.18653/v1/2024.emnlp-main.1230
28. Schroeder, H., Roy, D., & Kabbara, J. (2025). Just put a human in the loop? Investigating LLM-assisted annotation for subjective tasks. *Findings of ACL 2025*, 25771–25795. https://doi.org/10.18653/v1/2025.findings-acl.1323
29. Hripcsak, G., & Rothschild, A. S. (2005). Agreement, the F-measure, and reliability in information retrieval. *Journal of the American Medical Informatics Association*, 12(3), 296–298. https://doi.org/10.1197/jamia.M1733
30. Schweter, S. (2020). BERTurk – BERT models for Turkish (1.0.0). Zenodo. https://doi.org/10.5281/zenodo.3770924
31. Conneau, A., Khandelwal, K., Goyal, N., et al. (2020). Unsupervised cross-lingual representation learning at scale. *ACL 2020*, 8440–8451. https://doi.org/10.18653/v1/2020.acl-main.747
32. Bai, S., Cai, Y., Chen, R., et al. (2025). Qwen3-VL technical report. arXiv:2511.21631. https://arxiv.org/abs/2511.21631
33. COSMOS AI Research Group, Yıldız Technical University. Turkish-Gemma-9b-T1 [Model]. Hugging Face. https://huggingface.co/ytu-ce-cosmos/Turkish-Gemma-9b-T1
34. Robertson, S., & Zaragoza, H. (2009). The probabilistic relevance framework: BM25 and beyond. *Foundations and Trends in Information Retrieval*, 4(1–2), 1–174. https://doi.org/10.1561/1500000019
35. Nakayama, H. (2018). seqeval: A Python framework for sequence labeling evaluation [Software]. https://github.com/chakki-works/seqeval
36. Dror, R., Baumer, G., Shlomov, S., & Reichart, R. (2018). The hitchhiker's guide to testing statistical significance in natural language processing. *ACL 2018*, 1383–1392. https://doi.org/10.18653/v1/P18-1128
37. Holm, S. (1979). A simple sequentially rejective multiple test procedure. *Scandinavian Journal of Statistics*, 6(2), 65–70.
