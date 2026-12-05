# Manual error analysis: annotation guide

You get one CSV (`annotator_N.csv`, 80 rows). Each row is a job title and an ESCO skill. You see the skill name,
its aliases and its **ESCO description** (`skill_description`). Read the description: the skill name alone can be
misleading (e.g. *perform product testing* is about testing manufactured workpieces, not software).

The design, the error taxonomy and the analysis plan are in [`PROTOCOL.md`](PROTOCOL.md). You do not need it to
annotate.

## What to fill in

- `own_judgement` — how important the skill is for the job title, using the definitions of TalentCLEF Task B:
  - `core` — required to perform the job in essentially every realistic instance of it, independent of the
    employer or work context;
  - `contextual` — required only in a clearly identifiable variant of the job (a particular industry,
    organisation or specialisation). You should be able to name that variant;
  - `not relevant` — neither of the above.
- `uncertain` — `1` if you are not sure, otherwise `0` (still give your best judgement).
- `tags` — any of the following, separated by `;`, or `none`:
  - `too_generic` — the skill applies to almost any job (e.g. general communication or teamwork);
  - `vocab_gap` — the skill is relevant, but worded very differently from the job title;
  - `ambiguous_title` — the job title is unclear, contains codes or mixes several roles;
  - `wrong_sense` — the skill matches the job by words, but the description shows another meaning or field.
- `note` — a short comment, only if `uncertain` = 1 or something is unusual. If you chose `contextual`, you may
  name the variant here.

## Rules

1. Annotate alone. Do not discuss items until all four annotators have finished.
2. Do not use an LLM or any AI tool. You may look up an unfamiliar job title in ESCO or a dictionary.
3. Judge from the job title and the skill only; there is no "expected" answer and the sheet does not tell you
   where the item comes from.
4. About one minute per row.
5. Save the file as `annotator_N_filled.csv` into `manual_error_analysis/annotations/`.

## Order of work

1. **Pilot** (`sheets/pilot.csv`, 20 rows): everyone annotates it alone, then the team compares and discusses the
   pilot only. If the guide is unclear, it is clarified once and the change is recorded in `PROTOCOL.md`.
   Pilot rows are not part of the analysis.
2. **Main annotation** (`sheets/annotator_N.csv`): alone, with the final guide.
