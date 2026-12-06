# Job-Skill Matching, Ranking and Classification

This project investigates semantic matching between job titles and professional
skills using NLP and sentence-embedding models. It is based on **TalentCLEF
2026 Task B: Job-Skill Matching with Skill Type Classification**.

**Live demo:** <https://job-skill-matching.streamlit.app> — enter an English job title and the best Phase 2
system (JobBERT-v2 retrieval + cross-encoder reranking) ranks the ESCO skills and labels them core or contextual.
Ratings left in the app are stored in a private Hugging Face dataset. Source of the demo:
[dnlkzhan/job-skill-matching-demo](https://github.com/dnlkzhan/job-skill-matching-demo).

## Project objectives

The project studies the following questions:

- How well can pretrained sentence-embedding models retrieve ESCO skills for a
  job title?
- Does a job-domain model outperform general-purpose sentence-embedding models?
- Does representing a skill with all of its aliases improve retrieval?
- Does contrastive fine-tuning improve the selected models?
- How well do the models distinguish relevant skills from irrelevant skills and
  core skills from contextual skills?

## Task B

The goal of Task B is to retrieve the skills relevant to a given job title and
classify each retrieved skill by its type:

- **Core** skills are required to perform a job independently of the work
  context or employer. They can be understood as essential skills.
- **Contextual** skills depend on factors such as the organization or industry.
  They can therefore be understood as optional skills.
- The official task description also refers to the broader **complementary** and
  **transversal** skill categories.

The task provides:

- a **training set** containing job titles and the professional skills required
  for each position;
- a **development set** containing job titles, ESCO-normalized skills, and
  core/contextual relevance annotations;
- a **test set** containing job titles for which systems must retrieve skills
  from the provided gazetteer and predict their skill type.

More information is available in the official
[Task B summary](https://talentclef.github.io/talentclef/docs/talentclef-2026/task-summary/#task-b-job-skill-matching-with-skill-type-classification)
and [data description](https://talentclef.github.io/talentclef/docs/talentclef-2026/data/description_corpus/).

### Dataset used in this repository

The repository contains the Task B training data and a development/validation
subset used for local evaluation:

| Data | Contents | Size |
|---|---|---:|
| Raw training mappings | Job-skill relations | 114,699 data rows |
| Processed training pairs | Positive pairs plus sampled negatives | 164,699 data rows |
| Processed validation-derived pairs | Positive pairs plus sampled negatives | 96,418 data rows |
| Development queries | Job titles | 304 |
| Development corpus | Candidate skills | 9,052 |
| Development judgments | Graded qrels | 56,418 data rows |

The processed training labels are:

- `0`: sampled irrelevant pair;
- `1`: contextual/optional skill;
- `2`: core/essential skill.

The qrels explicitly contain grade `2` for core skills and grade `1` for
contextual skills. They contain no explicit grade-0 rows; candidate skills
absent from the qrels are treated as grade `0` during evaluation.

`data/processed/test.csv` is a locally generated, validation-derived table
with sampled negatives. It is **not** the official hidden Task B test set. The
main ranking evaluation instead uses the raw development queries, complete
skill corpus, and `qrels.tsv`.

### Training labels (ESCO) vs. development labels (qrels)

The training and development labels come from two different annotation
processes and describe different notions of skill importance. The development
qrels are the ground truth for all evaluations in this repository, as in the
official Task B benchmark; the ESCO training labels are used only as a
training signal.

| | Training data (`job2skill.tsv`) | Development qrels (`qrels.tsv`) |
|---|---|---|
| Source | ESCO occupation–skill relations, curated by ESCO | TalentCLEF 2026 re-annotation with an LLM judge (gpt-5-mini) and a written rubric |
| Labels | `essential`, `optional` | `core` (grade 2), `contextual` (grade 1) |
| Meaning of the higher label | skill usually required for the occupation | skill required in essentially every realistic instance of the occupation |
| Meaning of the lower label | skill that may be required | skill required only in an identifiable variant (industry, organisation, specialisation) |
| Candidate skills judged | ESCO relations only | JobBERT-v2 top-750 per job title plus all 2025 judgments |
| Relevant skills per job | 38 on average | 186 on average |
| Share of the higher label | 54.5% essential | 28.6% core |

Consequences for modelling:

- A skill not listed in ESCO for an occupation (label `0` in the Phase 2
  training pool) may still be relevant under the development rubric.
- The labels transfer weakly between the two schemes. For the 12 development
  queries that share a title with a training occupation, the essential/optional
  label matches the core/contextual grade for 66% of the 193 shared pairs. The
  Task B overview reports that only 31.7% of training `essential` pairs and
  23.6% of `optional` pairs align with the evaluation core grade
  ([`refs/task_b_overview.pdf`](refs/task_b_overview.pdf), Section 6.4).
- The development labels themselves are not error-free: on a human-validated
  sample of 22 job titles, a human and the LLM judge agree on core vs.
  contextual for 76.9% of skills that both consider relevant (Cohen's κ ≈ 0.54;
  [`refs/task_b_overview.pdf`](refs/task_b_overview.pdf), Table 5).

## Repository contents

### Data

- `data/raw/TaskB/training/` contains the ESCO training mappings and aliases.
- `data/raw/TaskB/validation/` contains development queries, the skill
  corpus, and graded relevance judgments.
- `jobid2terms.json` contains 3,039 job-title entries and `skillid2terms.json`
  contains 13,939 skill entries.
- `data/processed/train.csv` contains job/skill text pairs with labels:
  `0` = irrelevant, `1` = contextual, and `2` = core.
- `data/processed/test.csv` is a processed validation-derived table with
  sampled irrelevant pairs.

The data-processing workflow is documented in
[`data_processing.ipynb`](data_processing.ipynb).

### Models and experiments

- [`experiments/04_five_model_comparison.ipynb`](experiments/04_five_model_comparison.ipynb)
  evaluates five models with three skill-alias strategies.
- [`experiments/05_locked_model_comparison.ipynb`](experiments/05_locked_model_comparison.ipynb)
  locks the mean-alias representation and selects fine-tuning candidates.
- [`experiments/06_finetune_selected_models.ipynb`](experiments/06_finetune_selected_models.ipynb)
  fine-tunes JobBERT, E5, and MPNet.
- [`experiments/07_final_comparison_and_error_analysis.ipynb`](experiments/07_final_comparison_and_error_analysis.ipynb)
  compares all eight final systems and generates error-analysis outputs.

Phase 2 (skill-type classification and reranking, plan in
[`phase2-plan.md`](phase2-plan.md)):

- [`experiments/08_candidate_recall_and_pools.ipynb`](experiments/08_candidate_recall_and_pools.ipynb)
  measures JobBERT candidate recall and builds the shared candidate pools and
  the `tune` / `test` split of the development queries.
- [`experiments/09_mlp_classifier.ipynb`](experiments/09_mlp_classifier.ipynb)
  trains an MLP skill-type classifier on frozen JobBERT embeddings.
- [`experiments/10_cross_encoder_classifier.ipynb`](experiments/10_cross_encoder_classifier.ipynb)
  fine-tunes a JobBERT cross-encoder skill-type classifier.
- [`experiments/11_reranking_and_final_comparison.ipynb`](experiments/11_reranking_and_final_comparison.ipynb)
  reranks the candidates with the classifier probabilities and compares all
  systems on the `test` queries.
- [`experiments/12_official_evaluation_check.ipynb`](experiments/12_official_evaluation_check.ipynb)
  checks our metrics against the official TalentCLEF 2026 evaluation script.
- [`experiments/13_error_analysis.ipynb`](experiments/13_error_analysis.ipynb)
  analyses the errors of the best Phase 2 system on the `test` queries.
- [`experiments/14_reproduction_check.ipynb`](experiments/14_reproduction_check.ipynb)
  compares freshly reproduced results with the committed ones.

Ranking metrics are implemented in
[`ranking_metrics.py`](ranking_metrics.py); shared Phase 2 data loading is in
[`phase2_data.py`](phase2_data.py). Saved experiment results are in
[`results/`](results/).

## Methodology

The common evaluation pipeline is:

```text
Task B / ESCO data
        ↓
Select job and skill text, including alias strategy
        ↓
Encode job titles and candidate skills
        ↓
Compute cosine similarity or learned pair scores
        ↓
Rank the complete development skill corpus
        ↓
Compare rankings with graded qrels
```

Notebook 04 evaluates MiniLM, MPNet, JobBERT, BGE, and E5 with first, mean,
and maximum alias representations. Notebook 05 selects mean aliases and
identifies JobBERT, E5, and MPNet for fine-tuning. Notebook 06 uses
`MultipleNegativesRankingLoss` with positive job-skill pairs. Notebook 07
performs the final comparison and error analysis.

The fine-tuning experiment improves retrieval relevance, but it does not train
an explicit core/contextual classifier: labels `1` and `2` are both treated as
positive matches. The distinction is evaluated through graded metrics. No
separate classification head predicts core, contextual, complementary, or
transversal classes.

## Evaluation

The development evaluation ranks the full skill corpus for each job title and
uses graded relevance judgments. The primary metrics used in this project are:

- **nDCG**: graded nDCG distinguishes core from contextual relevance.
- **MAP**: binary average precision treats both core and contextual skills as
  relevant.
- **MRR**: measures the rank of the first relevant skill.
- **Precision@1, Precision@5, and Precision@10**.

The official task also identifies nDCG and MAP as information-retrieval
evaluation metrics and reports MRR and Precision@K (K = 1, 5, 10).
Further details are available on the official
[evaluation page](https://talentclef.github.io/talentclef/docs/talentclef-2026/evaluation/).

For binary metrics, both core and contextual skills are considered relevant.
For graded nDCG, core skills have grade `2` and contextual skills have grade
`1`. All main ranking experiments evaluate every development job against the
full 9,052-skill corpus rather than only against the sampled negatives in the
processed CSV files.

## Current results

### Phase 2 (152 `test` development queries)

| System | graded nDCG | MAP | MRR |
|---|---:|---:|---:|
| Random ranking | 0.4453 | 0.0215 | 0.0788 |
| Skill popularity | 0.4892 | 0.0361 | 0.2227 |
| Zero-shot JobBERT (baseline) | 0.7384 | 0.3421 | 0.7762 |
| + MLP reranking | 0.7622 | 0.3750 | 0.7579 |
| + cross-encoder reranking | **0.7659** | **0.3847** | 0.7383 |

Both rerankers improve graded nDCG and MAP significantly over the baseline
(paired bootstrap / randomisation test over queries, Holm-corrected
p = 0.001). The cross-encoder is the better skill-type classifier
(core-vs-contextual AUC 0.756 vs 0.684 for the MLP and 0.577 for the JobBERT
cosine). Details: [`results/phase2_rerank_test_summary.csv`](results/phase2_rerank_test_summary.csv),
[`results/phase2_cross_encoder_vs_mlp.csv`](results/phase2_cross_encoder_vs_mlp.csv).
Our metrics match the official TalentCLEF 2026 evaluation script
([`results/phase2_official_eval_check.csv`](results/phase2_official_eval_check.csv)).

### Phase 1 (all 304 development queries)

The Phase 1 experiments include the following approaches:

- zero-shot cosine similarity with MiniLM, MPNet, JobBERT, BGE, and E5;
- first, mean, and maximum aggregation of skill aliases;
- contrastive fine-tuning of JobBERT, E5, and MPNet with
  `MultipleNegativesRankingLoss`.

Notebook 07 evaluates eight systems on all 304 development jobs. JobBERT
zero-shot with mean skill-alias embeddings remains the best system by graded
nDCG (**0.7381**). Fine-tuned JobBERT has the best final top-k precision:
P@1 **0.6678**, P@5 **0.5882**, and P@10 **0.5507**. Fine-tuning also
substantially improves E5 and MPNet over their zero-shot scores.

The final aggregate results are in
[`results/final_system_comparison.csv`](results/final_system_comparison.csv).
The per-job analysis is in
[`results/error_analysis_summary.csv`](results/error_analysis_summary.csv),
[`results/error_analysis_per_job.csv`](results/error_analysis_per_job.csv),
and [`results/error_analysis_hardest_jobs.csv`](results/error_analysis_hardest_jobs.csv).

The complete results of both phases and their interpretation are in the
report [`docs.pdf`](docs.pdf).

## Project report

[`docs.pdf`](docs.pdf) (source [`docs.tex`](docs.tex), in Slovak) describes the
problem, data, methods, experiments, results, and conclusions of both phases.

## Installation

Requirements:

- Python 3.12;
- an NVIDIA GPU with at least 6 GB memory and a CUDA 12.6-compatible driver
  (results were produced on an RTX 4050 Laptop GPU; CPU-only runs are possible
  for notebooks 08, 09, 11 and 12 but much slower, and impractical for 10);
- `git` (the repository must be cloned, not downloaded as a ZIP, because
  notebook 14 compares results with the committed versions);
- internet access (Hugging Face models are downloaded on first use; notebook
  12 clones the official evaluation script);
- about 5 GB of free disk space.

Create a clean environment and install the pinned dependencies. PyTorch must
be installed first from the PyTorch index, because a plain `pip install torch`
gives a CPU-only build on Windows:

```bash
git clone https://github.com/TheDim0nu4/Job-Skill-Matching-Ranking-and-Classification-Using-NLP-Approaches.git
cd Job-Skill-Matching-Ranking-and-Classification-Using-NLP-Approaches

conda create -n job-skill-matching python=3.12 -y
conda activate job-skill-matching
pip install torch==2.14.1 --index-url https://download.pytorch.org/whl/cu126
pip install -r requirements.txt

python -c "import torch; print(torch.__version__, torch.cuda.is_available())"
```

The last command must print `2.14.1+cu126 True`. A `venv` works as well as
conda.

## Reproducing the results

Run the notebooks from the repository root. Each command executes a notebook
and saves its outputs in place; the notebooks can also be run interactively
with "Restart & Run All". Choose one of the two paths below.

| Notebook | What it reproduces | Approx. time (RTX 4050 Laptop) |
|---|---|---|
| 08 | candidate recall, candidate pools, `tune` / `test` split | 5 min |
| 09 | MLP classifier, its metrics and probabilities | 30 min |
| 10 | cross-encoder classifier, its metrics and probabilities | 4 h |
| 11 | reranking ablation and final Phase 2 comparison on `test` | 5 min |
| 12 | agreement of our metrics with the official evaluation script | 10 min |
| 13 | error analysis of the best system | 5 min |
| 14 | pass / fail comparison with the committed results | 1 min |

### Quick path (about 1 hour, recommended)

Uses the committed candidate pools (output of notebook 08) and the committed
cross-encoder probabilities (output of notebook 10), and re-runs everything
else:

```bash
jupyter nbconvert --to notebook --execute --inplace --ExecutePreprocessor.timeout=-1 experiments/09_mlp_classifier.ipynb
jupyter nbconvert --to notebook --execute --inplace --ExecutePreprocessor.timeout=-1 experiments/11_reranking_and_final_comparison.ipynb
jupyter nbconvert --to notebook --execute --inplace --ExecutePreprocessor.timeout=-1 experiments/12_official_evaluation_check.ipynb
jupyter nbconvert --to notebook --execute --inplace --ExecutePreprocessor.timeout=-1 experiments/13_error_analysis.ipynb
jupyter nbconvert --to notebook --execute --inplace --ExecutePreprocessor.timeout=-1 experiments/14_reproduction_check.ipynb
```

Do not run notebook 08 in the quick path. It rebuilds the candidate pools, and
GPU encoding is not bit-for-bit deterministic: a near-tie at the pool boundary
can swap a single candidate, after which the committed cross-encoder
probabilities no longer cover exactly the same pairs and notebook 11 stops
with an alignment error. In the quick path notebook 14 reports the
cross-encoder checks as `skipped`.

### Full path (about 5 hours)

Rebuilds everything, including the candidate pools and both classifiers:

```bash
jupyter nbconvert --to notebook --execute --inplace --ExecutePreprocessor.timeout=-1 experiments/08_candidate_recall_and_pools.ipynb
jupyter nbconvert --to notebook --execute --inplace --ExecutePreprocessor.timeout=-1 experiments/09_mlp_classifier.ipynb
jupyter nbconvert --to notebook --execute --inplace --ExecutePreprocessor.timeout=-1 experiments/10_cross_encoder_classifier.ipynb
jupyter nbconvert --to notebook --execute --inplace --ExecutePreprocessor.timeout=-1 experiments/11_reranking_and_final_comparison.ipynb
jupyter nbconvert --to notebook --execute --inplace --ExecutePreprocessor.timeout=-1 experiments/12_official_evaluation_check.ipynb
jupyter nbconvert --to notebook --execute --inplace --ExecutePreprocessor.timeout=-1 experiments/13_error_analysis.ipynb
jupyter nbconvert --to notebook --execute --inplace --ExecutePreprocessor.timeout=-1 experiments/14_reproduction_check.ipynb
```

### What counts as reproduced

GPU training and encoding are not bit-for-bit deterministic, so the results
are compared with the committed results within tolerances fixed in advance.
Notebook 14 checks these values automatically and prints every value, the
committed value, the difference and pass / fail (`results/reproduction_check.csv`).
The same values can also be checked by hand:

| Result | Where | Expected | Tolerance |
|---|---|---:|---:|
| Zero-shot JobBERT recall@500 / @1000 | `results/phase2_candidate_recall_summary.csv` | 0.730 / 0.921 | ±0.001 |
| Zero-shot JobBERT graded nDCG, all 304 queries | `results/phase2_official_eval_check.csv`, column `ours` | 0.7381 | ±0.0001 |
| All metrics equal the official evaluation script | `results/phase2_official_eval_check.csv`, column `match` | all `True` | – |
| MLP relevance AUC / core-vs-contextual AUC (`test`) | `results/phase2_mlp_metrics.csv`, row `mlp` | 0.732 / 0.684 | ±0.01 |
| MLP macro-F1, tuned thresholds (`test`) | `results/phase2_mlp_metrics_thresholded.csv` | 0.456 | ±0.02 |
| Cross-encoder relevance AUC / core-vs-contextual AUC (`test`) | `results/phase2_cross_encoder_vs_mlp.csv` | 0.742 / 0.756 | ±0.01 |
| Cross-encoder macro-F1, tuned thresholds (`test`) | `results/phase2_cross_encoder_vs_mlp.csv` | 0.468 | ±0.02 |
| Baseline graded nDCG (`test`) | `results/phase2_rerank_test_summary.csv` | 0.7384 | ±0.0001 |
| MLP rerank graded nDCG / MAP (`test`) | `results/phase2_rerank_test_summary.csv` | 0.7622 / 0.3750 | ±0.005 |
| Cross-encoder rerank graded nDCG / MAP (`test`) | `results/phase2_rerank_test_summary.csv` | 0.7659 / 0.3847 | ±0.005 |
| Both rerankers beat the baseline (graded nDCG, Holm-corrected p < 0.05) | `results/phase2_rerank_test_summary.csv` | yes | – |

The zero-shot baseline involves no training, so it must match almost
exactly; the trained classifiers and the reranking results get small
tolerances.

Phase 1 notebooks (01–07) are not needed for the Phase 2 results. Notebook 06
fine-tunes three models (several hours); notebooks 08 and 11 use the
fine-tuned JobBERT only for reference rows and skip them when
`models/jobbert_mnrl_mean_alias` is missing (notebook 11 reads the fine-tuned
per-query metrics from `results/error_analysis_per_job.csv`).

Files created during reproduction that are not stored in git: `models/`
(trained weights, caches), `results/runs/` (TREC run files, about 600 MB) and
`external/` (official evaluation script).
