# Job-Skill Matching, Ranking and Classification

This project investigates semantic matching between job titles and professional
skills using NLP and sentence-embedding models. It is based on **TalentCLEF
2026 Task B: Job-Skill Matching with Skill Type Classification**.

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

Ranking metrics are implemented in
[`ranking_metrics.py`](ranking_metrics.py). Saved experiment results are in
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

The current experiments include the following approaches:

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

See [`results.md`](results.md) for the complete current results table and a
short interpretation.

## Project report

[`report.md`](report.md) provides the project-oriented description of the
problem, data, methods, experiments, results, and conclusions.

## Installation

Install the listed dependencies with:

```bash
pip install -r requirements.txt
```

The notebooks download pretrained models from Hugging Face on first use.
Run notebooks from the repository root unless a notebook explicitly changes
its working directory.
