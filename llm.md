# Use of LLMs and AI Agents — Anatolii Vasylov, embeddings part

This appendix documents all use of large language models in my part of the project

## Tool

- **Assistant:** Claude (Anthropic), via the claude.ai chat interface
- **No autonomous agent** modified the repository. I ran all the code myself on my own computer (MacBook, Apple Silicon)
  and committed it myself.

## General role of the LLM

The LLM wrote the first versions of the code for my part and the analysis scripts, helped interpret
the results, and reviewed the README and the team report.
I ran all the experiments myself, fed the real outputs and errors back into the chat, and decided myself
which direction to take.

## Log by stage

| # | What I asked (summary of my prompts) | What the LLM produced | What I did / verified |
|---|---|---|---|
| 1 | Sent the task plan from my teammate; asked for help implementing the embeddings part | A plan; first code: `embeddings.py`, `requirements.txt` (pretrained `all-MiniLM-L6-v2`) | Cloned the repository, created my branch, ran both experiments, reported the outputs |
| 2 | Sent the course requirements and the TalentCLEF Task B page; | Read the official evaluation pages and the Task B overview paper; stated that the official metric is ranking (graded nDCG, MAP), not F1; | Ran the evaluation; saw that the cosine baseline is better than LogisticRegression; |
| 3 | Sent `data_processing.ipynb` and a data sample; asked | Explained how the data was built; found that negative generation via `set` without `sorted` is not reproducible between runs; suggested `sorted(...)` | Applied the fix in my notebook; discussed it with the team |
| 4 | A teammate asked to move the code into notebooks and unify the results files | `baseline.ipynb` and `save_results()` in `ranking_metrics.py` (shared JSON format with a `description` field) | Replaced `src/` with the notebook, re-ran it, confirmed that the numbers match the earlier runs |
| 5 | Asked to compare other models, use skill aliases, and do fine-tuning | `experiments/01_models_and_aliases.ipynb` (MiniLM, MPNet, JobBERT-v2; aliases first/mean/max); | Ran both on my Mac, reported the tables and the output of the `SMOKE` mode |
| 6 | Asked for error analysis and interpretation of the output | Interpretation of per-job metrics, core-vs-contextual AUC, examples of errors | Ran the notebook, saved the outputs; |
| 7 | Asked about limitations (dev vs official test; the model's training data) | Explained how the candidate pool was built and the label mismatch after reading the overview paper | |


## Errors of the LLM that were detected

- An error in the first version of `evaluate_ranking.py` (text encoding was called inside
  a list, i.e. thousands of times) was found by the LLM itself while reviewing its own code;
  I ran the script and fixed it.
- A statistic about the mismatch between the training labels (essential/optional) and the evaluation
  grades (core/contextual) was first attributed to the organizers; after reading the
  overview paper it turned out to be a measurement reported by one of the participating teams
  (bipboopbipboop). The attribution was corrected.
- The LLM's recommendation of a literature source for JobBERT-v2 was uncertain;
  the sources disagree on which paper describes it.
- The LLM could not run the fine-tuning code; it
  was verified only with stubs. I ran and verified the real training myself.

## What the LLM did not do

- It had no access to my repository or computer; it saw only what I pasted into the chat.
- The experimental results in the report come from my own runs
  (`results/*.json` are reproducible with the notebooks), not from the LLM.


# Use of LLMs and AI Agents — Valeriia Nikolaieva, methodology and documentation part

This appendix documents how I used an LLM while analysing the TalentCLEF
Task B project, defining the experimental methodology, interpreting the
existing results, and preparing the project documentation.

## Tool

- **Assistant:** AI assistant using Copilot SDK in VS Code
- **Mode of use:** interactive analysis and writing assistance; no autonomous
  agent independently ran experiments or committed changes on my behalf
- **Verification:** repository files, notebooks, saved result tables, and
  official task documentation were used as the sources of truth

## General role of the LLM

I used the LLM as a research and documentation assistant. It helped me read
the official TalentCLEF Task B description, analyse the existing repository,
interpret the baseline and fine-tuning experiments, compare metrics, identify
methodological limitations, and structure the final report.

The LLM did not generate the experimental results. The reported numbers were
read from the repository's notebooks and result files, especially
`results/final_system_comparison.csv`,
`results/error_analysis_summary.csv`, and
`results/alias_strategy_summary.csv`. I made the final decisions about the
methodology, checked the suggested explanations against the implementation,
and requested corrections whenever the documentation did not match the
current code or data.

## Log by stage

| # | What I asked (summary) | What the LLM produced | What I did / verified |
|---|---|---|---|
| 1 | Sent the official TalentCLEF Task B description and the course requirements for the first submission | A structured interpretation of the task: retrieve ESCO skills for a job title, rank them, and distinguish core (`2`) from contextual (`1`) relevance through graded judgments | Compared the interpretation with the official Task B data description and used it to define the project's problem, goals, and evaluation requirements |
| 2 | Asked what should be done next after the initial experiments | A proposal to formalise the final baseline, compare models under one protocol, add a lexical reference baseline, analyse core/contextual behaviour, and document false-negative risks | Used the proposal to organise the later methodology around the final notebooks 04--07, while keeping proposed extensions separate from implemented features |
| 3 | Reviewed all repository changes and the final experiment pipeline | A summary of the transition from the early experiments to the final five-model comparison, locked alias selection, selected-model fine-tuning, final comparison, and per-job error analysis | Verified the commit history, notebook contents, result CSV files, and the current README/results documentation; treated notebooks 04--07 as the final methodology rather than notebooks 01--03 |
| 4 | Asked for a complete Slovak academic report | A first structured draft of the Slovak LaTeX report covering the problem, related work, data, preprocessing, final methodology, metrics, results, AI usage, reproducibility, and references | Manually checked the report against the current repository, corrected JSON and qrels counts, corrected the JobBERT routing description, aligned the final table with `final_system_comparison.csv`, and removed claims not supported by the implementation |
| 5 | Asked for a final review of the report and the generated PDF/source | A checklist-based review of numerical consistency, citation keys, qrels semantics, retrieval-versus-classification wording, reproducibility claims, AUC interpretation, and typography | Personally reviewed and corrected `docs.tex` and `refs.bib`; verified all cited BibTeX keys, all final metrics, the execution order, the absence of an explicit classifier, and the removal of the dedicated limitations section |

## Literature and task analysis

The LLM helped me analyse the official Task B description and the papers
provided in the repository's `refs/` directory. This analysis was used to
explain the task as an information-retrieval problem with graded relevance,
rather than as a conventional three-class classification problem. It also
helped compare the project's bi-encoder/embedding approach with the hybrid
ESCO-aware and ensemble bi-encoder approaches described by previous
TalentCLEF participants.

The resulting report cites the sources through `refs.bib`. I checked that
each in-text citation has a matching BibTeX entry and that the final report
does not present broader terms such as complementary or transversal as
implemented labels. The implemented development labels are explicitly
described as core (`2`) and contextual (`1`), while candidates absent from
qrels receive grade `0` during evaluation.

## Documentation contribution

I prepared and revised the project documentation with LLM assistance, using
it to help connect the data preparation, model comparison, alias selection,
fine-tuning, final evaluation, error analysis, and reproducibility procedure.
I manually checked the generated text, corrected mistakes, and made the final
decisions about what was included.
The documentation was checked against:

- `README.md`;
- `report.md`;
- `results.md`;
- `ranking_metrics.py`;
- `config.py`;
- `requirements.txt`;
- the final experiment notebooks;
- the authoritative result CSV files.

The LaTeX report `docs.tex` was written in Slovak and includes citations from
`refs.bib`, exact current data counts, the final metrics table, the execution
order of the notebooks, and the distinction between implemented behaviour and
future work. The LLM helped with language, structure, and consistency checks,
but the repository files remained the authority for all technical claims and
numerical values.

## Verification and boundaries

- I did not treat LLM-generated explanations as experimental evidence.
- I checked numerical claims against the current CSV files instead of
  copying earlier values from conversation history.
- I corrected an unresolved BibTeX key and added missing publication years to
  the participant-paper entries.
- I explicitly documented that fine-tuning treats labels `1` and `2` as
  positive pairs and does not implement a separate core/contextual
  classifier.
- I qualified claims about AUC because candidates absent from qrels are
  assigned grade `0` during evaluation.
- I did not claim statistical significance because no significance tests were
  performed.


# Use of LLMs and AI Agents — Danil Kozhan, final experiment pipeline

This section documents use of an AI assistant while implementing, running,
debugging, validating, and documenting the final experiment pipeline in
Notebooks 04--07.

## Tool

- **Assistant:** AI assistant using Copilot SDK in VS Code
- **Mode of use:** interactive coding, analysis, debugging, result
  interpretation
- **Verification:** source files, notebooks, generated result files, local
  execution output, and the official Task B description were used as sources
  of truth

The assistant did not independently produce or invent the reported experiment
metrics. I ran the notebooks locally, inspected their outputs, and made the
final decisions about the implementation and interpretation.

## General role of the LLM

I used the assistant to help turn the exploratory work into a controlled final
pipeline. It helped review the repository and task requirements, implement and
refine Notebooks 04--07, diagnose execution errors, check metric and dataset
consistency.

The assistant's suggestions were checked against the implementation and actual
outputs. The repository result files remained authoritative for numerical
claims.

## Log by stage

| # | What I asked (summary) | What the LLM produced | What I did / verified |
|---|---|---|---|
| 1 | Implemented the five-model and three-alias comparison in Notebook 04 | Code for evaluating MiniLM, MPNet, JobBERT, BGE, and E5 with first, mean, and max alias representations; result aggregation and alias-strategy summaries | Ran all 15 configurations and verified the generated result files and summary metrics |
| 2 | Implemented the locked comparison and model-selection stage in Notebook 05 | Selection logic using mean graded nDCG across models, with MAP as the tie-breaker; locked comparison and fine-tuning candidate export | Verified that mean aliases were selected and that JobBERT, E5, and MPNet were selected for fine-tuning |
| 3 | Implemented fine-tuning of the selected models in Notebook 06 | A contrastive fine-tuning workflow using `MultipleNegativesRankingLoss`, positive pairs, fixed evaluation data, and reproducible configuration metadata | Ran fine-tuning locally for JobBERT, E5, and MPNet and verified the saved checkpoints and result files |
| 4 | Implemented the final comparison and error analysis in Notebook 07 | Code combining five zero-shot and three fine-tuned systems, calculating aggregate and per-job metrics, AUC values, and hardest-job exports | Ran the notebook and verified 2,432 per-job rows, eight system summaries, and the generated error-analysis files |


## Errors and verification

- The first JobBERT fine-tuning route configuration used route names that
  were not available in the model. The error was investigated and the working
  `anchor`/`positive` mapping was verified by a successful local run.
- Dataset counts and processed-row totals were checked against the current
  repository files rather than copied from earlier documentation.


## What the LLM did not do

- It did not generate the measured retrieval metrics or replace the local
  notebook runs.
- It did not independently validate results without access to the repository
  files and execution outputs.
- The final numerical values were taken from the generated result files and
  checked against the implementation.


# Use of LLMs and AI Agents — Dmytro Skrypchenko, data preparation

This section documents how I used an LLM while preparing the training and validation data for TalentCLEF 2026 Task B.

## Tool

- **Assistant:** ChatGPT (OpenAI), via the ChatGPT interface
- **Mode of use:** interactive coding assistance, explanations, and code review
- **Verification:** the project's data files, the code snippets, and the resulting dataframe structure were used as the basis for data-preparation decisions

The assistant provided suggestions and explanations in response to code and questions I supplied. I was responsible for deciding which suggestions to use and incorporating the relevant code into the data-preparation workflow.

## General role of the LLM

I used the LLM as a programming assistant for preparing the job–skill datasets. It helped structure the training and validation dataframes, join job and skill identifiers with their text representations, generate synthetic negative job–skill pairs, map relevance labels to numeric values, and handle the parsing of skill aliases in the validation data.

The LLM also helped explain the assumptions and limitations of random negative sampling. In particular, a pair absent from the labeled data is not necessarily truly irrelevant; generated negative pairs are therefore treated as synthetic training examples rather than verified ground-truth judgments.

## Log by stage

| # | What I asked (summary) | What the LLM produced | What I did / verified |
|---|---|---|---|
| 1 | Asked for a way to generate 50,000 random negative job–skill pairs for the training data | A Python approach using `random`, sets of known positive pairs, and batched sampling while excluding pairs already present in the labeled data | Adapted the approach to the notebook's dataframes and column names |
| 2 | Asked how to add the generated negative pairs to the training dataframe | Code to convert sampled pairs into a dataframe, join job and skill names, assign the synthetic `irrelevant` label, and concatenate them with the original training examples | Incorporated the dataframe operations into the data-preparation workflow |
| 3 | Asked how to prepare a corresponding dataset from the validation files | Guidance for loading validation queries, candidate skills, and qrels, then joining identifiers to their text representations | Adjusted the column names and parsing to match the supplied validation file structure |
| 4 | Asked about an error when parsing `skill_aliases` with `json.loads()` | Explained that the values were Python-literal-style lists rather than valid JSON and suggested `ast.literal_eval()` | Used `ast.literal_eval()` to parse the alias lists |
| 5 | Asked how to generate negative pairs for the validation experiment using the IDs present in the labeled validation pairs | A sampling approach that draws job and skill IDs from the labeled validation data and excludes pairs already present in qrels | Used this approach for an experimental validation dataset, keeping in mind that qrels-absent pairs are not guaranteed to be irrelevant |

## Verification and limitations

- The LLM provided code suggestions and explanations; it did not independently run the project notebooks or produce verified experimental results.
- The generated negative pairs are synthetic. An unlabeled pair may still be relevant, so the negative-sampling assumption should be considered when interpreting model results.
- The work documented in this section concerns data preparation. I did not use the LLM to implement ranking evaluation metrics, and this section does not claim that I implemented them.



# Use of LLMs and AI Agents — Danil Kozhan, Phase 2 (candidate pools, evaluation check, reproducibility, report)

This section documents the use of an AI coding agent in my Phase 2 work,
29 November – 6 December 2026. The deployment of the demo application
(4–5 December) and the manual error analysis (5–6 December) are documented in
their own parts at the end of this section.

## Tool

- **Agent:** Claude Code (Anthropic), VS Code extension, on my Windows laptop
- **Model:** Claude Opus 5.5
- **Mode of use:** agentic. 
- **Verification:** notebook outputs, result files in `results/`, the official
  TalentCLEF evaluation script and the Task B overview paper were the sources
  of truth. The agent did not type any result value by hand into a result
  file; reported numbers come from notebook outputs.

## General role of the agent

The agent reviewed the repository and the Phase 2 plan against the course
requirements, implemented my part (candidate recall and shared candidate
pools), reviewed my teammates' notebooks 09–11, built the official evaluation
check and the reproducibility setup, and drafted the Slovak LaTeX report. I decided the direction at every step (see the prompts
below), rejected some proposals, and asked for explanations before accepting
changes.

## Log by stage (verbatim prompts)

The prompts are copied exactly as I typed them, including typos.

| # | My prompt (verbatim) | What the agent produced | What I did / verified |
|---|---|---|---|
| 1 | "Run code review over this repo. Analyse what final task is. Inspect plan of phase 2, whether or not it makes sense to achieve max points. Report on your findinds, corrections, suggestions and updates for phase 2." | A review of the assignment, the Phase 2 plan and the code: Recall@K at small K is capped by ~186 relevant skills per query; the plan's classifier would be trained on random negatives that are much easier than retrieved candidates; Phase 1 selected models on the evaluation data; no significance tests; unpinned environment. It also suspected a JobBERT encoding bug (see Errors) | Read the report and asked follow-up questions before deciding anything |
| 2 | "1. so all work done in notebooks 01-07 can be incorrect? 2. what do you mean then? we should use higher value of K based on results of recall testing? 3. what is the state now?" | Clarified that only the JobBERT rows were possibly affected, and explained why K must be large (about 1,000) | Waited for the agent's empirical check before accepting any conclusion |
| 3 | "look at all venvs installed on this machine, i definitely used some for finetuning with cuda, so it should be here i believe" | Found the conda environment `job-skill-matching` with CUDA PyTorch matching the saved Phase 1 models | Confirmed this is the environment used for fine-tuning |
| 4 | "1. what is minilm-l12? have we used this before in this project? 2. why drop mlp? 3. this is a team project for 4 members, each one should make some code contribution? my part was this recall testing at the start of phase 2, but if we need to do some changes i can implement this in this scope" | Explained the MiniLM cross-encoder, withdrew its suggestion to drop the MLP, proposed a split of work per team member | Kept the MLP in the plan; agreed the split with the team |
| 5 | "1. ok, lets set zero shot jobbert as baseline 2. what if we stick with jobbert for cross encoder, not jobbert v2 or minilm-l2? 3. lets not mention routing check at all 4. i would like to avoid using python script, i think notebooks are better option, what do you think?" | Confirmed that "JobBERT" in our project is `TechWolf/JobBERT-v2` (checked on Hugging Face), recommended it as the cross-encoder backbone, agreed to notebooks | Decided: zero-shot JobBERT baseline, notebooks instead of scripts |
| 6 | "ok, we can save them as .csv.gz" | Implemented `experiments/08_candidate_recall_and_pools.ipynb` and `phase2_data.py`: recall table with fair recall and the perfect-ranking ceiling, tune/test split, labelled candidate pools with hard negatives, leakage removal | Reviewed the diff and outputs (baseline nDCG 0.7381 reproduced), committed and pushed myself |
| 7 | "prepare md file for team, i will not push it on github" | A handoff file for teammates with file formats, loading code and rules (train / val / tune / test) | Shared it with the team (later deleted) |
| 8 | "colleagues worked on phase, now notebooks 9, 10 and 11 are done, run a review and report" | A review of notebooks 09–11; it independently recomputed notebook 11's main numbers from the committed probability files. Findings: notebook 10 ran in a quick test mode on a small subsample, summaries were missing, Phase 1 reference not on the test half, the TREC notebook was not runnable | Discussed the findings with my teammates |
| 9 | "i want to do it, colleague approved, can you verify it worth keeping" | Downloaded the official TalentCLEF 2026 evaluation script, read it, generated TREC runs and compared: all metrics matched our `ranking_metrics.py` | Decided to keep the notebook |
| 10 | "lets do 3 runs assure our notebook uses correct mapping do not create new notebook, update existing one instead what is the plan now?" | A plan for rewriting the existing TREC notebook as `12_official_evaluation_check.ipynb` | Approved the plan, branch name and automatic cloning |
| 11 | "branch name ok, clone automatically, go ahead" | Notebook 12 (3 runs, correct metric mapping, `ranx` in requirements, run files ignored by git); result: 18 of 18 values match the official script | Reviewed the outputs |
| 12 | "we can write summary too, colleagues agreed" | Changed notebook 10 to the full training mode and added the unweighted loss option; added to notebook 11 Holm correction, the fine-tuned reference on the test half and English comments | Agreed this with the notebook owners beforehand. Dmytro's first run of notebook 10 used `FAST_MODE = True` (reduced grid on a subsample); I then reran notebook 10 with `FAST_MODE = False` (full search) on my GPU. All cross-encoder results in the report and in `results/` come from this full run |
| 13 | Screenshot of the teacher's Phase 1 feedback with: "lets remove phase2-team-handoff.md notebook 13 is for additioonal points? what else can we do for additional points? also, on image you can see feedback of teacher on pahse 1, take it into account when we prepare phase 2 to turn it in" | Mapped each feedback point to a concrete Phase 2 action; explained the bonus options | Chose which actions to take; my teammate fixed the Phase 1 notebooks |
| 14 | "yes, start the reproducibility steps, you would change only readme or what?" | Pinned `requirements.txt`, a README reproduction guide, and `14_reproduction_check.ipynb` with tolerances fixed in advance | Reviewed the changes |
| 15 | "go ahead with 1 and 2" | Random and skill-popularity reference systems in notebook 11; a judgment-pool caveat in notebook 08 | Reviewed the changes |
| 16 | "can we start working on report in latex now?" | A full Slovak draft of `docs.tex` (both phases), with pending values marked in red | Edited the draft myself (shortened sections, removed parts) |
| 17 | "can you install latex here so you can compile documents and inspect for bad formatting, out of page tables, etc?" | Installed MiKTeX, compiled the report, rendered pages to images and fixed overfull tables, line breaks and quotation marks | Checked the PDF |
| 18 | "lets keep only 4 original references and references about models and methods we used, nothing about evaluation and metrics" | Removed the evaluation and metric references | Later removed further references myself |
| 19 | "lets keep our dependencies and versions can we now make some updates to report in latex?" | Inserted my teammate's corrected Phase 1 results (E5 prefix control, corrected core-vs-contextual AUC, TF-IDF and random baselines, tune/test selection) into the report | Corrected one sentence (alias selection is averaged over five models) |
| 20 | "there is absolutely no way to verify notebook 10?" | Inspected the running training process read-only with `py-spy` (current configuration, epoch, validation loss) | — |
| 21 | "write my part of llm.md" | This section | Reviewed and edited it |


## Errors of the agent that were detected

- **Wrong hypothesis about JobBERT.** The agent suspected that skills were
  encoded through the wrong output head of JobBERT-v2 in all notebooks. Its
  own experiment disproved this: the current encoding is better (graded nDCG
  0.7381 vs 0.4363). No code was changed and Phase 1 results stood.
- **Withdrawn recommendation.** The agent first suggested dropping the MLP
  classifier to save time; after I pointed out the team size it withdrew this.

## What the agent did not do

- It did not commit or push to the repository; I did all commits and pushes.
- It did not type or alter any experimental result by hand; all reported
  values come from notebook outputs and result files.

## Deployment of the demo application and final checks (4–5 December 2026)

Same tool and model as above. For the two long tasks (building the app,
quantization) the agent started background sub-agents of the same model; their
results were reported back to me before anything was used.

### What was built

- `app/` (copied to the public repository `dnlkzhan/job-skill-matching-demo`):
  `pipeline.py` (retrieval, cross-encoder, reranking and labels, copied from
  notebooks 08, 10 and 11), `streamlit_app.py` (interface and feedback),
  `config.json` (K, α, thresholds, prior-shift vector), precomputed skill
  embeddings, pinned `requirements.txt`.
- Deployment on Streamlit Community Cloud; the cross-encoder in a private
  Hugging Face model repository; feedback saved to a private Hugging Face
  dataset immediately after each rating.
- Section 10.1 of `docs.tex` (public deployment).

### Log (verbatim prompts)

| # | My prompt (verbatim) | What the agent produced | What I did / verified |
|---|---|---|---|
| 22 | "why not try to deploy?" | The three bonus criteria for deployment (public deployment, external users, change based on feedback) and what each would take | Decided to try it |
| 23 | "lets skip notebbok 15, i need to deploy as fast as possible, what is the plan?" | A plan: app folder instead of a new notebook, model on Hugging Face, feedback logging | Approved the plan |
| 24 | "ok, in meantime procedd with computing the correction vector and writing app, both in background" | The prior-shift vector of the cross-encoder recomputed from the class counts (notebook 10 did not save it), a Gradio app, and checks: probabilities match notebook 10 (mean difference 5.5e-6), graded nDCG of the app pipeline on the 152 test queries 0.7659 (same as notebook 11) | Read the check results before uploading anything |
| 25 | "username: dnlkozhan i have token copied" | Commands to create the Hugging Face repositories and upload the model | I created the access tokens and ran all upload commands myself; the tokens were never shown to the agent |
| 26 | "do not want to pay" | After Hugging Face refused a free Gradio Space (paid plan required), proposed Streamlit Community Cloud | Chose Streamlit |
| 27 | "cant we find a option that will process queries faster?" / "yes, start quantization in background" | ONNX export and 8-bit quantization of the cross-encoder, measured on the 152 test queries: best variant 1.6–1.7× faster but graded nDCG 0.7650 instead of 0.7659 and 12 % of labels changed | Decided to deploy the unquantized model so that the deployed system equals the evaluated one |
| 28 | "cant we try to deploy non quantized model now and then  when quantization ends deploy new model?" | A Streamlit version of the app and a separate deploy folder, tested locally (model download from Hugging Face, search, feedback) | Created the GitHub repository and the Streamlit app, pushed and deployed myself |
| 29 | "clean up and review app folder, delete stale files and refactor" / "go ahead with clean up and onnx removal" | Removed the Gradio app and the ONNX option, refactored `pipeline.py`; re-checked graded nDCG 0.7659 on the test queries | Pushed the new version |
| 30 | "lets not show probabilites for core, contextual and not relevant in app, users do not need it keep it only in english" | English-only interface showing rank, skill and label; probabilities are still logged with feedback | Checked the live app |
| 31 | "yes, switch to immediate uploads" | Each saved rating is uploaded at once as its own file (no loss on restart) | Verified the files in the dataset |
| 32 | "lets add bonus section in docs.tex, what would you suggest to add here?" / "yes, write 10.2 only for now" | Section 10.1 of the report (deployment, parity with the evaluated system, quantization result, the limitation that no external users tested the app) | Reviewed the text and the compiled PDF |

### Other help in this period

- **Report and notebook 14.** Removed the two red placeholders from the report
  and the slides, and cleared the stale outputs of notebook 14 (they compared
  the full and the quick run of notebook 10 and showed three false "FAIL"
  rows). Prompts: "remove both red placeholders from docs.tex and on conclusion
  slide", "yes, clear outputs of notebook 14".
- **Check of section 9.** On my question "error analysis was really done?
  numbers and other results in section 9 of pdf are not invented?" the agent
  recomputed the numbers of section 9 from `results/phase2_error_*.csv` and the
  notebook outputs; all matched.
- **Manual annotation (my sheet `annotator_2`).** The agent did **not** take
  part in the judgements. It created the empty copy of my sheet, explained the
  columns, and checked only the format of the filled file (valid values, empty
  cells). It refused to comment on my judgements ("my intuition is correct?"),
  because the protocol forbids AI tools for the annotation. On my request
  ("yes, fix not_relevant and rename the file") it replaced the spelling
  `not_relevant` with the valid value `not relevant` in 10 rows and renamed the
  file; no judgement was changed. It never opened the hidden answer key.

### Errors of the agent in this period

- It assumed my GitHub username was the same as my Hugging Face username; the
  first push failed until I corrected the remote.
- It planned a free Hugging Face Space, which turned out to require a paid
  plan.
- It overestimated the quantization speed-up (expected 2–4×, measured 1.6–1.7×).
- It first said notebook 14 did not need attention, and only later noticed
  that the committed notebook still showed the stale "FAIL" output.
- The first Streamlit deployment used Python 3.14 because the version was not
  set; the agent spotted it in the build log and I recreated the app with
  Python 3.12.

### What the agent did not do

- It did not push to GitHub, upload to Hugging Face or deploy anything; I ran
  all such commands and created all tokens and accounts myself.
- It did not make or change any annotation judgement.

## Manual error analysis and final report (5–6 December 2026)

Same tool and model as above. The protocol, the error taxonomy, the sample and
the annotation sheets (notebooks 15 and 15b, `manual_error_analysis/`) were
prepared by my teammates; my part was the analysis code, the report section
and the checks below. The annotation itself was done by the four of us without
any AI tool.

### Log (verbatim prompts)

| # | My prompt (verbatim) | What the agent produced | What I did / verified |
|---|---|---|---|
| 33 | "ok, extend notebook 15 now, so it meets everything declared in protocol.md" | Sections 3–10 of notebook 15: validation of the filled sheets, item labels, Fleiss' and Cohen's κ, error categories with the sensitivity check, list of disagreements, the improvement chosen by the protocol's rule, tuning on `tune` and one paired bootstrap / randomisation test on `test`. A guard so that the notebook no longer overwrites the sheets. Tested on random synthetic sheets with every evaluation on `tune` only, without opening the answer key | Reviewed the cells against `PROTOCOL.md` |
| 34 | "add the demo link to the README we cannot decide shared items, suggest automatic use" | A demo link in `README.md`; a fixed rule for shared items instead of a discussion (most frequent judgement, a 2–2 tie → median grade rounded down, tied items counted as uncertain), written into `PROTOCOL.md` with a changelog entry, notebook 15 and the report, before any analysis was run | Approved the rule |
| 35 | "i renamed it, we can push key file and remove key pilot file" | Notebook 15, `PROTOCOL.md` and `.gitignore` updated for `key.csv`; a warning to push the key only after all four sheets were in | Pushed the key together with the analysis, after all four sheets were in |
| 36 | "check format of annotator_3 sheet" / "review what have been added with latest git pull i jsut ran and plan the work we need to do" | Format checks of the filled sheets (valid values, unchanged rows); only whitespace differences in sheet 1, which the analysis does not use. A plan for the remaining work | — |
| 37 | "can you run notebook 15 first? how long will it run?" | Runtime estimate; notebook 15 was then run once on the four filled sheets (about 3 minutes), including the single evaluation on `test` | Read the outputs and the result files `results/phase2_manual_*.csv` |
| 38 | "lets only update my section of llm.md, also write notebook 15 summary cell, fill docs.tex and rebuild the pdf, update placeholders on slide" | The summary cell of notebook 15, section 10.2 of the report with the results table, the bonus slide and this part | Checked the numbers against the notebook outputs and the compiled PDF |

### Errors of the agent in this period

- Its first version of the analysis stopped and asked for a manual decision on
  shared items without a 3-of-4 majority; the team could not meet, so the
  fixed automatic rule replaced it (prompt 34).
- The first grids for the core weight and the description weight ended at
  values that were best in the synthetic test; the agent widened them on
  `tune` before the real run. In the real run w = 8, the edge of the widened
  grid, was still best; the grid was not changed after the `test` evaluation,
  and the report states this as a limitation.
- A table inserted into `docs.tex` lost the `\\` row endings and the first
  compilation failed; it was fixed before the PDF was saved.

### What the agent did not do

- It did not make, change or comment on any annotation judgement, and it did
  not open the answer key before all four sheets were finished.
- It did not commit or push; I did all commits and pushes.



# Use of LLMs and AI Agents — Anatolii Vasylov, Phase 2 (reranking, TREC runs, corrections of the stage-1 evaluation,embeddings,new baselines, corrected AUC, prefix control)

This section documents the use of an AI agent in my project work,
25 October – 5 December 2026.

## Tool

- **Agent:** [claude code(Anthropic)]
- **Model:** [Sonnet 5.5]


## General role of the agent

The agent commented on my notebooks and suggested corrections, answered
theoretical questions about the project (retrieval, reranking, evaluation,
class imbalance and reproducibility).

## Log by stage (prompts)

The prompts were translated into English and edited for grammar and wording.

| # | My prompt | What the agent produced | What was done / verified |
|---|---|---|---|
| 1 | Let me send you the first notebooks, and you tell me what to change so that everything is correct. | Comments on the notebooks and advice on the CSV files, cell 9 of notebook 07 and checking the changes | The CSV files were restored with `git restore` and the column was renamed by a text replacement in the header. The `error_analysis_*` files were restored from git and a guard was added to cell 9. `protocol_note` was located using `git grep`. `requirements.txt` was fixed |
| 2 | If we receive a new job title (for example, one created by the AI revolution), how can the system adapt quickly? In theory: how can we build few-shot or zero-shot ranking for titles that are not in training/dev? Can we use similarity to existing titles? | Explanation of few-shot and zero-shot ranking for new titles | Compared with the result of zero-shot JobBERT without fine-tuning: nDCG 0.7381 |
| 3 | In production, skills for a job title must be ranked in milliseconds, not seconds. In theory: how can we build a Pareto frontier of models and trade-offs (for example, MiniLM is faster but less accurate)? How can we quantify the trade-off for different numbers of candidates K? | Explanation of the Pareto frontier and the trade-offs for different K | Quality by K was checked: recall@500 = 0.730 and recall@1000 = 0.921 in notebook 14; K=500, α=0.05 selected in notebook 13 |
| 4 | If the system were live, how would we A/B test a new cross-encoder version? In theory: which test design is the most sensitive to a graded nDCG improvement of 0.0275 with N=304 queries? | Proposal of an A/B test design | Compared with the paired bootstrap in notebook 07 and the Holm correction check in notebook 14 |
| 5 | GPU operations are not fully deterministic. How can we quantify this variance (expected ±0.005 graded nDCG)? How do we decide when it is a problem and when it can be ignored? Which strategy gives solid reproducibility with a limited GPU budget? | Explanation of GPU nondeterminism and a reproducibility strategy | My teammate ran notebook 14 with tolerances of 0.0001 (baseline), 0.01 (AUC) and 0.005 (final comparison): 13 passed, 3 failed, all failures in the cross-encoder |
| 6 | We have only 304 development jobs. In theory: how can we generate synthetic jobs (with an LLM or rules) for a larger test set? How can we ensure that they stay in-distribution and valid for evaluation? | Explanation of how to generate and validate synthetic jobs | The proposed approaches were reviewed as theoretical ones |
| 7 | We analysed the hardest jobs, but how can we categorise error types systematically? In theory: how can we build an error taxonomy (retrieval failure, classification failure, rank inversion, etc.), and how can it suggest architectural changes? | Proposal of an error taxonomy and related architectural changes | Compared with the categories in notebook 13: retrieval 27.4%, classification 49.5%, reranking 1.2%, correct 21.9% |
| 8 | Our plan considers K ∈ {500, 1000, 2000}, and we chose K=1000 because it keeps 92.1% of relevant skills. However, 7.9% of relevant skills never reach the classifier. In theory: how much graded nDCG do we lose because of this? What is the upper bound at K=1000 with a perfect reranker? | Explanation of the loss at K=1000 and the upper bound with a perfect reranker | Recall@1000 = 0.92079, so about 7.9% of all relevant skills are lost. The perfect-ranking ceiling was checked |
| 9 | Our plan introduces fair recall = found / min(K, relevant). Plain Recall@K is 0.27 at K=50 (because there are about 186 relevant skills per job). In theory: why is fair recall important for judging the retriever? Does it change the conclusions about retrieval quality? | Explanation of fair recall | The arithmetic was checked: 50/186 ≈ 0.269 |
| 10 | We chose an MLP on frozen JobBERT embeddings (without fine-tuning). According to the plan, it supplements JobBERT and does not replace it. In theory: how much would performance improve if we fine-tuned the embedding space with the MLP loss? Why did we not choose this? | Explanation of the possible effect of fine-tuning the embedding space | The arguments for the chosen approach were reviewed |
| 11 | The plan states that 97.5% of examples have label 0, so the classifiers should use class weights or resampling. I assume we chose class weights. In theory: would oversampling the minority classes (1 and 2) be better? How would it affect the calibration of the predictions? | Comparison of class weights and oversampling | According to my teammate's description, a variant with unweighted loss was added to notebook 10 |
| 12 | The MLP takes the job embedding, the skill embedding and operations on them, while the cross-encoder takes job_title [SEP] skill_name as one sequence. In theory: is this the main reason for the cross-encoder's advantage (AUC 0.756 vs 0.684)? How could we measure the contribution of this factor in isolation? | Explanation of the cross-encoder's advantage and how to measure the contribution of the joint input | core_vs_contextual_auc of 0.684 for the MLP matches. For the cross-encoder, the value in git is 0.717, while 0.756 comes from a rerun |
| 13 | The plan notes that training jobs have about 38 relevant skills and development jobs about 186, a 4.9× difference. In theory: how did this imbalance affect training? Is the class imbalance (97.5% label 0) different on dev? | Explanation of the effect of the difference between training and dev | Compared with the values in the plan: about 38 and 186 relevant skills, 97.5% label 0 |
| 14 | The result improved from 0.7384 (baseline) to 0.7659 (cross-encoder reranking), by 0.0275. In theory: how much of this lift comes from (a) better ranking of relevant skills and (b) ranking core above contextual skills? How could we measure each contribution? | Proposal of a way to separate the contributions of the two factors | 0.7659 − 0.7384 = 0.0275; the value in git for the reranker is 0.7595, which gives a gain of 0.0211 |

## Errors of the agent that were detected

- It said that notebook 03 contains the same `glob(...)` aggregation cell as `baseline`, `01` and `02`. Only those three do. This was corrected.
- Its first recommendation for renaming a column in the three `error_analysis_*` CSV files used `pandas`, which rewrote the number formatting and changed thousands of lines. I reverted the files with `git restore`, and the column was renamed by a plain text replacement in the header line.
- The pinned `requirements.txt` was built from the versions on my Mac. It did not match the environment of my teammate's reproduction check, and `ranx` was missing. This has been fixed.
- It stated that a commit contained 15 files instead of 14. This was corrected after the `git diff --cached --stat` output.
- It had to repeat the advice to add a guard to the expensive cell 9 of notebook 07 several times before it was applied. The cell was run by mistake three times and overwrote the `error_analysis_*` files, which I restored from git.
- It said that the contradictory `protocol_note` was in `finetuning_selected_models.csv`, but that file has no such column. The note is in `results/final_system_comparison.csv`, written by notebook 07. This was found after I ran `git grep` at the agent's suggestion.
- A `grep -rn ... --include=*.ipynb ...` command it gave failed in my shell (zsh: "no matches found"). It was replaced with `git grep`.
- When the diff of `02_finetune_minilm.ipynb` showed 181 removed lines, it first suspected that these were a teammate's training logs. The diff against the index showed that they were outputs of my own local re-run, already staged.

## What the agent did not do

- It did not type or alter any experimental result by hand; all reported
  values come from notebook outputs and result files.



# Use of LLMs and AI Agents — Valeriia Nikolaieva, Phase 2 (MLP classifier, training pool update)

This section documents the use of an AI coding agent in my Phase 2 work,
30 November – 5 December 2026.

## Tool

- **Agent:** Claude Code (Anthropic), VS Code extension, versions 2.1.333–2.1.337
  (updated during the work), on my Windows laptop (RTX 3050 Laptop GPU, 4 GB)
- **Model:** Claude Opus 5.5 (model ID `claude-opus-5-5`)
- **Mode of use:** agentic. At my request the agent read the repository and the
  reference papers in `refs/`, created the Python environment, and wrote and ran
  notebooks 08 and 09.
- **Verification:** notebook outputs, result files in `results/`, the
  assignment PDF and the Task B overview paper were the sources of truth. The
  agent did not type any result value by hand; reported numbers come from
  notebook outputs.

## General role of the agent

I used the agent as a consultant and implementer for Experiment 2. It reviewed
the Phase 2 plan, explained the methodology to me in simple terms (dev
`tune`/`test` split, fair recall, class imbalance, log-loss vs. macro-F1, AUC
vs. class decisions), implemented notebook 09 and updated notebook 08, and
compared our results with the approaches of other TalentCLEF participants. I
made the decisions at every step: following the colleague's plan, the model
selection criterion, the top-1000 training pool, the decision thresholds and
what goes into the documentation.

## Log by stage (verbatim prompts)

The prompts are copied exactly as I typed them in Ukrainian, including typos;
an English translation follows each one. Long prompts are shortened with […].

| # | My prompt (verbatim) | What the agent produced | What I did / decided |
|---|---|---|---|
| 1 | "перешлянь весь репозиторій, наскільки я розумію, колега зробив все до експерименту 2. що вже зроблено? як тобі план? що ми бачимо по висновкам з ноутбуку 8? моя задача далі зробити експерименти 2 3 і 4 відповідно до завдання. все має бути логічно і підкріплене фактами" *(review the whole repository; what is done, what do you think of the plan, what do notebook 08 results show; my task is experiments 2–4)* | Summary of Phase 1 and notebook 08; data checks: JobBERT separates core from contextual only weakly inside the pool (AUC 0.56–0.58); ESCO and dev label distributions differ; 12 dev queries share a title with training jobs | Read the review and asked follow-up questions |
| 2 | "1. чому ми ділимо дев запити навпіл? 2. що таке fair recall? 3. чому train pull сильно незбалансований? 4. так, у фазі 1 ми майже не працювали над тим, аби розрізняти core/contextual, тому хочемо фокусуватися на цьому в фазі 2 5. які мінуси та плюси цього плану від колеги?*" *(why split dev in half, what is fair recall, why is the training pool imbalanced; we focus on core/contextual; pros and cons of the plan)* | Explanations; read `refs/task_b_overview.pdf` and found that the dev qrels were labelled by an LLM judge (human–LLM agreement 76.9%) | Set the Phase 2 focus on core vs. contextual |
| 3 | "2. я би йшла максимально за планом колеги, тільки прибрати ще 8 професій, якщо вони дійсно можуть створити проблеми та позначити якось стелю інтерпретацій […]" *(follow the plan, only remove 8 more overlapping jobs and add an interpretation ceiling)* | Leakage filter in `phase2_data.py`; κ ≈ 0.54 human–LLM reference added to the plan | Decided to stay with the plan |
| 4 | "ок, давай без двох порогів для jobbert треба створити середовище за requirements.txt […] у нас буде декілька млп на вибір?" *(no two-threshold JobBERT baseline; create the environment; will there be several MLPs?)* | Python environment with CUDA PyTorch; explanation of the 16-configuration grid | Decided against the extra JobBERT threshold baseline |
| 5 | "ок, беремо log-loss, але macro f1 теж нехай буде в звіті, все готово для поачатку роботи над ноутбуком 9?" *(use log-loss for selection, report macro-F1 too)* | — | Chose validation log-loss as the selection criterion |
| 6 | "ок, починай писати ноутбук 9, але не запускай, спочатку напиги повністю без методологічних помилок та відхилень від плану, коментуй англійською в ноутбуці" *(write notebook 09 without running it, no deviations from the plan, English comments)* | `experiments/09_mlp_classifier.ipynb` | Reviewed the structure before running |
| 7 | "запусти ноутбук сама і розбери результати" *(run the notebook and analyse the results)* | First run: relevance AUC 0.33 on dev, i.e. inverted. Diagnosis: positives below rank 200 had been added without negatives from the same ranks, so a low JobBERT rank predicted "relevant" | Asked for the options in simple words |
| 8 | "чому ми беремо топ 200, хіба не мали би топ 1000?" *(why top-200, should it not be top-1000?)* | Explained that the dev pool is top-1000 and training should match it | Decided on a top-1000 training pool |
| 9 | "так, перебудуй пул на топ-1000 і перезапусти 08 і 09, зміни план фази 2 […]" *(rebuild the pool as top-1000, re-run 08 and 09, update the plan)* | Updated notebook 08 and the plan; re-ran 08 (without the fine-tuned model, which was not available locally) and 09 | Accepted running 08 without the fine-tuned comparison |
| 10 | "1. хіба не є помилковим те, що модель вчиться на даних, де тільки 2% займає один клас і решта - інший? 2. в ноутбуці 11 пороги взагалі не грають ролі? […] 3. […] як інші учасники підходили до розв1язку цього завдання?" *(is training on 2% positives a mistake; do thresholds matter for notebook 11; how did other participants solve the task?)* | Compared with the Task B overview: most teams modelled skill type through ranking; the only team with a separate classifier head scored below our baseline; ESCO labels transfer weakly to the evaluation grade | Decided to report the MLP honestly as an experiment and to add thresholds |
| 11 | "1. чому така різниця між dev і ESCO? що ми беремо за абсолютну правду? 2. […] Пороги теж зробімо 3. AUC у нас покращилась разом з MLP, а що на рахунок nDCG?" *(why do dev and ESCO differ, what is the ground truth; add thresholds; what about nDCG?)* | Decision thresholds tuned on `tune` (Section 11 of notebook 09); explanation that nDCG is measured in notebook 11 | Accepted dev qrels as the ground truth |
| 12 | "1. задокументуй різницю між dev та esco в головному readme файлі. […]" *(document the difference between dev and ESCO in the README)* | README section "Training labels (ESCO) vs. development labels (qrels)" | Reviewed it |

## Output samples

Short verbatim excerpts from the agent's answers (Ukrainian original, English
translation in brackets):

- On the first run of notebook 09: "Модель знайшла «чит»: **якщо скіл зовсім
  не схожий на професію, значить, він правильний.**" *(The model found a
  shortcut: if a skill is not similar to the job at all, it is relevant.)*
- On why AUC is good but argmax is not: "модель **правильно бачить, хто
  вищий, а хто нижчий**, але **недооцінює всіх** приблизно в 7 разів, бо так
  було в train." *(The model orders the skills correctly but underestimates all
  of them about 7 times, because that was the base rate in training.)*
- Final result table reported to me (development `test`):

  | | macro-F1 | F1 contextual | F1 core | κ core vs contextual |
  |---|---:|---:|---:|---:|
  | Always "not relevant" | 0.302 | 0 | 0 | — |
  | MLP + thresholds | 0.456 | 0.268 | 0.240 | 0.213 |
  | Human vs. LLM (reference) | — | — | — | 0.535 |

## Errors of the agent that were detected

- **Shortcut not anticipated.** The agent wrote notebook 09 on the existing
  training pool without noticing that rank alone revealed the label; it was
  found from the dev results (relevance AUC 0.33) and fixed with the top-1000
  pool.
- **Out-of-memory error.** Its sanity check computed cosines for all 2.85 M
  pairs at once (11 GB); it was rewritten to work in chunks.
- **Wrong comparison in the summary.** It first wrote that the MLP's
  core-vs-contextual accuracy (0.641) was below answering "contextual" for all
  pairs (≈ 0.71); on the same pairs this baseline is 0.627. The agent found
  and corrected it before I used the text.

## What the agent did not do

- It did not type or alter any experimental result by hand; all reported
  values come from notebook outputs and result files.
- It did not merge anything into `main`.



# Use of LLMs and AI Agents — Dmytro Skrypchenko, Phase 2 (cross-encoder classifier)

This section documents how I used ChatGPT while developing Experiment 3 (cross-encoder classifier, Notebook 10) for Phase 2 of the TalentCLEF 2026 Task B project.

## Tool

- **Assistant:** ChatGPT (OpenAI), via the ChatGPT interface
- **Mode of use:** interactive coding assistance, implementation planning, explanations, and code review
- **Verification:** the repository structure, the existing MLP notebook and its saved outputs, project data-loading code, and the code shown in the conversation were used to guide implementation decisions

ChatGPT provided suggestions and code in response to the experiment specification, repository structure, errors, and questions I supplied. I made the decisions about the experimental setup and reviewed the proposed implementation.

## General role of the LLM

I used ChatGPT as a programming and methodology assistant for Experiment 3. It helped develop Notebook 10, which fine-tunes `TechWolf/JobBERT-v2` as a three-class sequence-classification model. The model receives the job title and skill text together (`job title [SEP] skill name`) and predicts one of three classes: `0` non-relevant, `1` contextual, and `2` core.

The assistant also helped adapt the notebook to the actual Phase 2 data pipeline and the existing MLP experiment, reduce the training configuration to make it practical on the available GPU, and plan a comparison using aligned candidate pairs and labels.

## Log by stage

| # | What I asked (summary) | What the LLM produced | What I did / decided / verified |
|---|---|---|---|
| 1 | Asked for a notebook implementing Experiment 3: a three-class cross-encoder based on `TechWolf/JobBERT-v2`, trained on the same candidate data and splits as the MLP | A first version of `10_cross_encoder_classifier.ipynb`, with paired job/skill inputs, a three-class classification head, class-weighted cross-entropy, fp16 training, validation-based hyperparameter selection, and an MLP comparison | Reviewed the proposed notebook and tried to use it with the repository |
| 2 | Reported that the notebook could not find a standalone `train_candidates` file | Explained the file-discovery issue and suggested inspecting the repository's available data and result files | Checked the project structure and identified that the candidate pool was built in memory by the MLP/Phase 2 pipeline rather than saved as a standalone `train_candidates` file |
| 3 | Asked what needed to be changed to make Notebook 10 work with the existing project | Reworked the data-loading plan to use `phase2_data` functions (`load_train_candidates` and `load_dev_candidates`) and the same development candidate-pool construction as Notebook 09; connected the saved MLP development probabilities, thresholds, and timing outputs | Chose to base the cross-encoder on the existing Phase 2 data pipeline so the comparison with the MLP would use aligned candidate pairs, order, labels, and splits |
| 4 | Asked how long the full training process could take and whether the notebook was using the GPU | Explained how to check CUDA availability and estimated the runtime for the training grid; the conversation confirmed `torch.cuda.is_available() == True` and an NVIDIA GeForce RTX 4050 Laptop GPU | Checked the local PyTorch/CUDA environment and confirmed that the GPU was available |
| 5 | Asked how to make the training substantially faster by reducing the hyperparameter search | Added a `FAST_MODE` configuration with two learning rates instead of three, up to two epochs instead of three, 100,000 training pairs instead of 300,000, and 60,000 validation pairs instead of 200,000 | Chose the reduced configuration as a practical starting point for the available GPU and reviewed the expected runtime estimates |
| 6 | Asked how the training and model selection were implemented | A training loop using weighted cross-entropy, mixed-precision fp16, AdamW, a linear learning-rate scheduler, early stopping, and validation log-loss to select the learning rate and best epoch; macro-F1 was also recorded | Reviewed the proposed training and evaluation logic, including the planned comparison with the MLP |
| 7 | Asked how Notebook 10 would provide outputs for the next experiment | The notebook was configured to save cross-encoder development probabilities and grid results under the project's `results/` directory, for use by the following experiment | Reviewed the intended output files and their role in the subsequent Phase 2 pipeline |

## Experiment 3: Cross-encoder classifier (Notebook 10)

The notebook uses `TechWolf/JobBERT-v2` as the backbone for a three-class sequence classifier. The job title and skill text are tokenized together as a text pair. The classification head predicts non-relevant, contextual, or core relevance.

The implementation was adapted to the existing Phase 2 pipeline:

- Training and development candidates are loaded through the project's `phase2_data` functions, following the candidate-pool construction used by Notebook 09.
- The MLP's saved development probabilities, thresholds, and inference-time information are used where required for comparison.
- Candidate pairs, their order, and labels are checked for alignment before comparing the models.
- Training uses class-weighted cross-entropy and mixed-precision fp16 on CUDA.
- The learning rate and best epoch are selected using validation log-loss; macro-F1 is also recorded.
- `FAST_MODE` reduces the hyperparameter grid and sample sizes to make the experiment more practical on the available RTX 4050 Laptop GPU.
- Development predictions and grid results are saved for use in the subsequent Phase 2 experiment.

## Verification and limitations

- ChatGPT helped write and revise the notebook, explain errors, and review the implementation. It did not independently run the full cross-encoder training experiment or produce verified experimental results.
- The conversation records syntax and helper-function checks, but not a completed full training run. Runtime figures discussed during development were estimates, not measured results.
- The final notebook should be run in the project's configured environment; its outputs and saved result files are the source of truth for reported experimental results.
