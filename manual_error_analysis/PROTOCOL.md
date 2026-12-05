# Manual error analysis: protocol, error taxonomy and analysis plan

This protocol is fixed **before** the main annotation starts (date of the commit that adds it). Any later change
is recorded in the changelog at the end, with the reason.

## 1. Questions

1. Are the errors of the best Phase 2 system (JobBERT + cross-encoder reranking, `K` = 500, `α` = 0.05) real
   system errors, or gaps and debatable decisions in the development qrels?
2. Which kinds of system errors are most frequent?
3. Does an improvement derived from the most frequent kind of system error improve the ranking on queries that
   were not used for the analysis?

## 2. Sample and annotation (notebooks 15 and 15b)

- 200 items from the **`tune`** queries only, drawn at random with a fixed seed (notebook 15):
  - `FP` (67): a skill in the top 50 after reranking without a qrels entry (grade 0);
  - `FN` (67): a core skill whose final rank is larger than the number of relevant skills of the query;
  - `CONF` (66): a relevant skill in the reranked pool whose predicted type (core / contextual, thresholds from
    notebook 10) differs from the qrels grade.
- 40 items are annotated by all four annotators (agreement), the other 160 by one annotator each (40 per person).
- Annotators see the job title, the skill name, aliases and the ESCO v1.2.0 description (notebook 15b), the same
  information the LLM judge of the qrels had. The qrels grade, ranks, item type and system prediction are hidden in
  `key_DO_NOT_SHARE.csv` until all annotations are finished.
- Judgements follow the Task B definitions of core and contextual (see `README.md`); no LLM is used.
- There is no pilot round; the 20 pilot items created by notebook 15 (`sheets/pilot.csv`) are not used.

## 3. Error taxonomy

Each item gets exactly one category, determined from its type (hidden from the annotators), the human judgement and
the tags. If several tags apply, `wrong_sense` takes precedence over `too_generic`.

| Type | Human judgement | Tag | Category | Code | Kind |
|---|---|---|---|---|---|
| FP | core or contextual | – | relevant skill missing in the qrels (annotation gap) | `FP-A` | label issue |
| FP | not relevant | `wrong_sense` | lexical match with another meaning | `FP-S` | system error |
| FP | not relevant | `too_generic` | generic skill ranked too high | `FP-G` | system error |
| FP | not relevant | other / `none` | other false positive | `FP-O` | system error |
| FN | core | `vocab_gap` | core skill missed, worded differently from the title | `FN-V` | system error |
| FN | core | other / `none` | core skill missed | `FN-M` | system error |
| FN | contextual | – | qrels grade core is debatable (human: contextual) | `FN-Q` | label issue |
| FN | not relevant | – | qrels relevance is debatable | `FN-N` | label issue |
| CONF | same type as qrels | – | classifier confused core and contextual | `CONF-C` | system error |
| CONF | same type as the prediction | – | qrels type is debatable | `CONF-Q` | label issue |
| CONF | not relevant | – | qrels relevance is debatable | `CONF-N` | label issue |

`ambiguous_title` is a cross-cutting flag: its share is reported for every category. Items marked `uncertain` stay in
the analysis; the main shares are also reported without them as a sensitivity check.

**Item-level label.** Items annotated by one person use that person's judgement. For the 40 shared items the label is
the most frequent judgement (4–0, 3–1 or 2–1–1). A 2–2 tie is resolved automatically by the median of the ordinal
grades (not relevant = 0, contextual = 1, core = 2) rounded down: core vs. not relevant → contextual, core vs.
contextual → contextual, contextual vs. not relevant → not relevant. Tied items are counted as `uncertain`, so the
sensitivity check excludes them. Agreement statistics always use the independent judgements, never the item labels.

## 4. Analysis

1. **Agreement between annotators** (40 shared items): Fleiss' κ for the three-class judgement and for relevant vs.
   not relevant; pairwise Cohen's κ; core vs. contextual κ on items that both annotators of a pair consider
   relevant (comparable with the human–LLM κ ≈ 0.54 of the Task B overview, Table 5).
2. **Agreement with the qrels** (all 200 items): Cohen's κ between the human label and the qrels grade (grade 0 =
   not relevant), overall and for core vs. contextual.
3. **Error categories**: count and share of every category, overall and per item type, with the share of
   `ambiguous_title` and `uncertain`; the split between system errors and label issues.
4. **Disagreements**: all shared items without unanimous agreement are listed and grouped by reason.

## 5. Improvement and confirmation (fixed before the annotation)

**Choice of the improvement.** The improvement targets the system-error category with the largest number of items
among `FP-G`, `FP-S`, `FP-O`, `FN-V`, `FN-M` and `CONF-C` (item-level labels, all 200 items). Ties are broken in the
order of the table below. Exactly one improvement is evaluated confirmatively; any other variant is reported as
exploratory only.

| Largest category | Improvement | Parameter tuned on `tune` |
|---|---|---|
| `FP-G` | generality penalty: `final − λ · log(1 + popularity)`, popularity = number of training occupations listing the skill (as in notebook 11) | λ |
| `FP-S`, `FN-V`, `FN-M` | description similarity: `final + β · cos(job title, ESCO description)` for pool skills, JobBERT-v2 embeddings | β |
| `CONF-C` | core weight in the expected grade: `P(contextual) + w · P(core)` instead of `w = 2` | w |
| `FP-O` | the next largest category is used | – |

**Confirmation.** All other settings stay as selected in notebook 11 (`K` = 500, `α` = 0.05, cross-encoder
probabilities). The single new parameter is chosen on the 152 `tune` queries by graded nDCG. The improved system is
then evaluated **once** on the 152 `test` queries, which were not used for sampling, annotation or tuning, against the
current best system. Test: paired bootstrap over queries (10,000 resamples, 95 % interval) and paired randomisation
test, two-sided. The improvement is confirmed if graded nDCG increases with p < 0.05. MAP and MRR are reported as
well. The result is reported whatever its outcome.

## 6. Files

| File | Content | In git |
|---|---|---|
| `sheets/annotator_N.csv` | blank annotation sheets | yes |
| `sheets/pilot.csv` | pilot sheet, not used (no pilot round) | yes |
| `esco_skill_descriptions_v1.2.0.csv` | ESCO descriptions used in the sheets | yes |
| `annotations/annotator_N_filled.csv` | filled sheets | yes, after all annotations are finished |
| `key_DO_NOT_SHARE.csv`, `pilot_key_DO_NOT_SHARE.csv` | item type, qrels grade, ranks, prediction | no (ignored by git); notebook 15 recreates them deterministically |

## Changelog

- 2026-12-05: protocol, taxonomy and analysis plan fixed; ESCO descriptions added to the sheets (notebook 15b);
  annotation guide aligned with the Task B definitions of core and contextual.
- 2026-12-05: the team decided to skip the pilot round; the guide was not changed after any annotation.
- 2026-12-05: 2–2 ties on shared items are resolved by a fixed automatic rule instead of a discussion (the team could
  not meet before the deadline); changed before the analysis in notebook 15 was run.
