# Manual error analysis: annotation guide

You get one CSV (`annotator_N.csv`, 80 rows). For every row (job title + skill) fill in three columns:

- `own_judgement`: `core` (the person in this job needs this skill for the main work), `contextual`
  (useful or sometimes needed, not central) or `not relevant`.
- `uncertain`: 1 if you are not sure, otherwise 0 (still give your best judgement).
- `tags` (any, separated by `;`): `too_generic` (applies to almost any job), `vocab_gap` (relevant, but worded very
  differently from the job title), `ambiguous_title` (the job title is unclear or mixes roles),
  `wrong_sense` (matches by words but has another meaning), or `none`.
- `note`: short comment, only if `uncertain` = 1 or something is unusual.

Rules: annotate alone, do not discuss until everyone has finished, do not use an LLM, about one minute per row.
Save the file as `annotator_N_filled.csv` into `annotations/`.