# Phase 2 Experiment Plan

## Objective

Extend the Phase 1 JobBERT retrieval baseline with explicit skill-type
classification and reranking. The final pipeline should retrieve candidate
skills, classify each candidate as non-relevant, contextual, or core, and use
that information to produce a better final ranking.

The saved Phase 1 results remain the reference. Models from Phase 1 are not
retrained.

## Phase 2 baseline

The Phase 2 baseline and retriever is **zero-shot `TechWolf/JobBERT-v2` with
mean aliases**, the best Phase 1 system (graded nDCG 0.7381). Notebook 08
re-encodes it and confirms that all Phase 1 metrics are reproduced exactly.

Fine-tuned JobBERT (graded nDCG 0.7319) is kept in the final table for
comparison only. It is not used as the retriever because it keeps fewer
relevant skills in large candidate pools (81.9% vs 92.1% at K = 1000).

Phase 1 reference results: `results/final_system_comparison.csv` and
`results/finetuning_selected_models.csv`.

## Shared data and evaluation protocol

All Phase 2 notebooks use the shared module `phase2_data.py` and the files
produced by notebook 08, so every experiment uses identical candidates,
labels, and splits.

| File | Content |
|---|---|
| `data/processed/train_candidates.csv.gz` | Zero-shot JobBERT top-1000 skills for each training job; labels 0/1/2; `split` = `train` / `val` |
| `data/processed/dev_candidates.csv.gz` | Zero-shot JobBERT top-1000 skills for each development query; labels from qrels; `split` = `tune` / `test` |
| `data/processed/dev_split.csv` | Fixed 50/50 split (seed 42) of the 304 development queries |

```python
import phase2_data as p2
train_c = p2.load_train_candidates()
dev_c = p2.load_dev_candidates()
```

Labels: `0` not relevant, `1` contextual (optional), `2` core (essential).

Rules:

1. Train classifiers on `train_candidates` with `split == "train"`.
2. Select classifier hyperparameters on `train_candidates` with `split == "val"`.
3. Tune thresholds, reranking weights, and the final K on development `tune` queries.
4. Report final Phase 2 results only on development `test` queries, and report
   the baseline on the same `test` queries.

The old `data/processed/train.csv` and `test.csv` use random negatives and are
not used for Phase 2 classifiers: random pairs are much easier than the
candidates that JobBERT actually retrieves.

## Experiment 1: Candidate recall and candidate pools (notebook 08)

Measure how many relevant skills zero-shot JobBERT places in its top-K for
K = 10, 25, 50, 100, 200, 500, 1000, 2000, 5000, and build the shared
candidate pools.

Reported per K: micro and mean Recall@K (all, core, contextual), fair recall,
Precision@K, the recall ceiling of a perfect ranking, and the number of pairs
a classifier must score.

Development queries have about 186 relevant skills each (median 181, range
45–439). Plain Recall@K at small K is therefore capped: even a perfect
ranking reaches at most 0.27 at K = 50 and 0.53 at K = 100. Low recall at small
K reflects the number of relevant skills, not a retrieval failure. Fair recall
(found / min(K, relevant)) removes this cap.

The choice of K depends on how many relevant skills fall outside the pool,
because the reranker cannot recover them:

| K | Relevant kept (zero-shot) | Core kept | Pairs (304 queries) |
|---:|---:|---:|---:|
| 500 | 73.0% | 77.7% | 152,000 |
| 1000 | 92.1% | 92.4% | 304,000 |
| 2000 | 96.9% | 97.0% | 608,000 |

The development pool uses K = 1000; K = 500 is the cheaper alternative. The
final K is confirmed in Experiment 4 on the `tune` queries.

The training pool uses the same K = 1000 as the development pool, so the
classifiers are trained on the same kind of candidates they score at
development time. 12 training jobs that share a preferred or alternative ESCO
title with a development query (for example `database administrator` / dev
`DBA`) are removed, leaving 2,999 jobs (2,999,000 pairs); 149 jobs (5%) form the
`val` split. 64.8% of the training positives fall inside the top-1000. The
labels are strongly imbalanced (about 97.5% label 0), so classifiers should use
class weights or resampling.

Outputs: `experiments/08_candidate_recall_and_pools.ipynb`,
`results/phase2_candidate_recall_summary.csv`,
`results/phase2_candidate_recall_per_query.csv`,
`results/phase2_candidate_recall.png`, and the shared files above.

## Experiment 2: MLP embedding classifier (notebook 09)

Train a small multilayer perceptron (MLP) on frozen zero-shot JobBERT
representations. The input combines the job embedding, the skill embedding,
their element-wise product and absolute difference, and the cosine similarity.
The MLP has a small hidden layer and a three-class output; it is not intended
to replace JobBERT.

A logistic-regression classifier can be used as a simple sanity baseline.

Train on `train_candidates` (`split == "train"`), with label 0 coming from the
JobBERT hard negatives. Select the hidden size, dropout, learning rate, epochs,
and class weighting on `split == "val"`.

Evaluate on the development candidate pool: macro-F1, per-class precision and
recall, balanced accuracy, and a confusion matrix. Note that development jobs
have about 186 relevant skills each versus about 38 for training jobs, so the
class balance differs between training and development.

**How good can core-vs-contextual get (interpretation bound).** The development
labels were produced by an LLM judge (gpt-5-mini). In the Task B overview
(Table 5), a human and the LLM agree on core vs contextual for 76.9% of skills
that both consider relevant. Among relevant development skills 71% are
contextual, so always answering "contextual" already gives 71%; corrected for
chance, the human–LLM agreement is Cohen's κ ≈ 0.54. We report the same κ for
our classifiers (predicted vs gold type on gold-relevant pairs). A κ close to
0.54 means the model agrees with the labels about as well as a human
annotator does. This is a reference point, not a hard limit: the model learns
the LLM labels and could in principle agree with them more than a human does;
the human check also covers only 22 job titles. The JobBERT cosine alone
separates core from contextual only weakly (AUC 0.56–0.58 inside the pool).

## Experiment 3: Cross-encoder classifier (notebook 10)

Fine-tune a transformer sequence-classification model that reads the job title
and skill text together:

```text
job title [SEP] skill name
```

with a three-class head (`0` non-relevant, `1` contextual, `2` core).

The backbone is `TechWolf/JobBERT-v2` (MPNet architecture, 109M parameters,
initialised from `all-mpnet-base-v2`). It loads directly with
`AutoModelForSequenceClassification(num_labels=3)`; only the classification
head is new. This keeps JobBERT throughout the pipeline. If time allows,
`cross-encoder/ms-marco-MiniLM-L12-v2` can be added as a smaller, general-domain
comparison.

Train with cross-entropy (class-weighted) on the same `train_candidates` and
splits as the MLP, using fp16 on the GPU. Select hyperparameters on
`split == "val"`. Apply the model only to the development candidate pool, never
to all 9,052 skills. Compare it with the MLP on the same pairs, labels, and
classification metrics, and report inference time for both.

## Experiment 4: Reranking ablation (notebook 11)

Compare on the development pool:

1. JobBERT retrieval only (baseline);
2. JobBERT retrieval followed by classifier filtering;
3. JobBERT retrieval reranked with MLP probabilities;
4. JobBERT retrieval reranked with cross-encoder probabilities.

Reranking combines the JobBERT score with the expected relevance grade
predicted by the classifier:

```text
expected grade = P(contextual) + 2 · P(core)
final score    = α · JobBERT score + (1 − α) · expected grade
```

The expected grade matches the grades used by graded nDCG. Skills outside the
top-K keep their JobBERT order below the reranked pool. Select α, the filtering
threshold, and K (500 or 1000) on development `tune` queries only.

## Experiment 5: Final comparison (notebook 11)

On development `test` queries, compare:

- zero-shot JobBERT (baseline);
- fine-tuned JobBERT (Phase 1 reference);
- JobBERT + MLP classifier and reranking;
- JobBERT + cross-encoder classifier and reranking.

Report retrieval metrics (graded nDCG, MAP, MRR, Precision@K) separately from
classification metrics (macro-F1, per-class precision and recall, balanced
accuracy, confusion matrix). Test differences against the baseline with a
paired test over queries (paired bootstrap or randomization test) and report
confidence intervals. Explain trade-offs when a system improves classification
but not every ranking metric.

## Experiment 6: Official evaluation check (notebook 12)

Verify that our metric code (`ranking_metrics.py`) reproduces the official
TalentCLEF 2026 evaluation script
([TalentCLEF/talentclef26_evaluation_script](https://github.com/TalentCLEF/talentclef26_evaluation_script),
based on `ranx`). The notebook clones the script into `external/` (ignored by
git), writes TREC run files for three systems — zero-shot JobBERT baseline,
MLP rerank, cross-encoder rerank — over all 304 development queries and all
9,052 skills into `results/runs/` (ignored by git), and compares graded nDCG,
binary nDCG, MAP, MRR, P@5 and P@10 with the official output. Output:
`results/phase2_official_eval_check.csv`.

## Experiment 7: Error analysis (notebook 13)

Categorise errors of the final system into retrieval failure (relevant skill
outside the top-K), classification failure, reranking failure, and possible
annotation gap (a label-0 skill that is plausibly relevant). Define the
categories before annotating; two team members label the same sample
independently and report Cohen's kappa. Derive one targeted improvement, tune
it on development `tune` queries and confirm it on `test`. Per-query metrics
from notebook 11 are in `results/phase2_rerank_per_query.csv`.

## Execution order

```text
08 candidate recall + shared pools
        ↓
09 MLP classifier      10 cross-encoder classifier   (in parallel)
        ↓                       ↓
11 reranking ablation + final comparison
        ↓
12 official evaluation check      13 error analysis
```

The main Phase 2 comparison is:

```text
zero-shot JobBERT
vs.
zero-shot JobBERT + cross-encoder classifier + reranking
```

This keeps the best Phase 1 retrieval component and adds the explicit
skill-type prediction that is not implemented in the current pipeline.

## Environment

Phase 2 runs in the conda environment `job-skill-matching`
(Python 3.12, `torch 2.14.1+cu126`, `sentence-transformers 6.2.0`,
`transformers 5.20.2`) on an NVIDIA GPU. The fine-tuned Phase 1 models in
`models/` are not stored in git; notebook 08 skips the fine-tuned comparison
when they are missing.

## Execution summary (6 December 2026)

The plan above was written before the experiments. This section summarises how
each experiment was carried out and what it produced; all values come from the
result files in `results/` and are reported in `docs.pdf`.

| Experiment | Result | Implementation details |
|---|---|---|
| 1 Candidate recall (08) | Recall table and shared pools (development pool K = 1000) | — |
| 2 MLP (09) | MLP (hidden 512, dropout 0.3) and the logistic-regression baseline, selected on `val` log-loss | The unweighted variant was selected over class weighting |
| 3 Cross-encoder (10) | `TechWolf/JobBERT-v2`, grid of 3 learning rates × 2 class weightings, up to 3 epochs; selected lr 4e-5, no class weighting, epoch 2 | Trained on 300,000 pairs (50,000 random positives + 250,000 hard negatives) with a prior-shift correction of the logits; the optional MiniLM comparison was not run |
| 4 Reranking (11) | Selected on `tune`: cross-encoder rerank K = 500, α = 0.05; MLP rerank K = 500, α = 0.1; filters with K = 1000 (cross-encoder) and K = 500 (MLP) | Random and skill-popularity reference systems included |
| 5 Final comparison (11) | On `test`: graded nDCG 0.7384 → 0.7659, MAP 0.342 → 0.385 (cross-encoder rerank) | Paired bootstrap and randomisation tests with Holm correction; fine-tuned JobBERT on the same `test` half |
| 6 Official evaluation check (12) | 18 of 18 values match the official script | — |
| 7 Error analysis (13, 15) | Notebook 13: automatic categories (retrieval / classification / reranking failure) on `test`. Notebooks 15 and 15b: manual analysis of 200 errors from `tune` queries; the chosen improvement (core weight w = 8 instead of 2) increased graded nDCG on `test` from 0.7659 to 0.7669 (p = 0.005) | Four annotators (Fleiss' and pairwise Cohen's κ); protocol, taxonomy and improvement rule in `manual_error_analysis/PROTOCOL.md` |

Bonus work:

- `14_reproduction_check.ipynb`: compares a fresh run with the committed
  results within tolerances fixed in advance.
- Public demo of the final system (https://job-skill-matching.streamlit.app),
  with user feedback stored in a private dataset.
