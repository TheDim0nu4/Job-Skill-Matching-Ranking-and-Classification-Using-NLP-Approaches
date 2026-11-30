"""Shared data loading and JobBERT retrieval helpers for Phase 2 notebooks.

Phase 2 notebooks (08-12) import this module instead of copying loading code,
so every experiment uses identical queries, skills, labels, and candidate pools.

Labels used everywhere in Phase 2:
    0 = not relevant, 1 = contextual (optional), 2 = core (essential)
"""

from __future__ import annotations

import ast
import json
from pathlib import Path

import numpy as np
import pandas as pd

from config import RANDOM_SEED

ROOT = Path(__file__).resolve().parent
TRAIN_DIR = ROOT / "data" / "raw" / "TaskB" / "training"
VAL_DIR = ROOT / "data" / "raw" / "TaskB" / "validation"
PROCESSED_DIR = ROOT / "data" / "processed"
RESULTS_DIR = ROOT / "results"
MODELS_DIR = ROOT / "models"

BASELINE_MODEL = "TechWolf/JobBERT-v2"
FINE_TUNED_MODEL = MODELS_DIR / "jobbert_mnrl_mean_alias"

DEV_SPLIT_PATH = PROCESSED_DIR / "dev_split.csv"
DEV_CANDIDATES_PATH = PROCESSED_DIR / "dev_candidates.csv.gz"
TRAIN_CANDIDATES_PATH = PROCESSED_DIR / "train_candidates.csv.gz"

TRAIN_LABELS = {"essential": 2, "optional": 1}


def _clean_aliases(aliases) -> list[str]:
    cleaned = [str(alias).strip() for alias in aliases if str(alias).strip()]
    if not cleaned:
        raise ValueError("Found a skill without aliases")
    return cleaned


# ---------------------------------------------------------------- dev data
def load_dev() -> dict:
    """Load the development queries, candidate skills and graded qrels.

    Returns a dict with:
        queries  - DataFrame [q_id, jobtitle] for queries that have qrels
        corpus   - DataFrame [c_id, esco_uri, skill_aliases, skill_name]
        qrels    - DataFrame [q_id, c_id, relevance]
        grades   - float32 array (n_queries, n_skills); 0 for skills absent from qrels
    """
    queries = pd.read_csv(VAL_DIR / "queries", sep="\t")
    corpus = pd.read_csv(VAL_DIR / "corpus_elements", sep="\t")
    qrels = pd.read_csv(
        VAL_DIR / "qrels.tsv",
        sep="\t",
        header=None,
        names=["q_id", "iteration", "c_id", "relevance"],
    )[["q_id", "c_id", "relevance"]]

    corpus["skill_aliases"] = corpus["skill_aliases"].map(ast.literal_eval).map(_clean_aliases)
    corpus["skill_name"] = corpus["skill_aliases"].str[0]

    queries = queries[queries["q_id"].isin(set(qrels["q_id"]))].reset_index(drop=True)
    skill_index = {skill_id: i for i, skill_id in enumerate(corpus["c_id"])}
    query_index = {query_id: i for i, query_id in enumerate(queries["q_id"])}

    grades = np.zeros((len(queries), len(corpus)), dtype=np.float32)
    known = qrels[qrels["q_id"].isin(query_index) & qrels["c_id"].isin(skill_index)]
    grades[
        known["q_id"].map(query_index).to_numpy(),
        known["c_id"].map(skill_index).to_numpy(),
    ] = known["relevance"].to_numpy()

    return {"queries": queries, "corpus": corpus, "qrels": qrels, "grades": grades}


# ----------------------------------------------------------- training data
def load_train() -> dict:
    """Load the Task B training jobs, skills and essential/optional relations.

    The job title is the first ESCO term, matching data/processed/train.csv.
    Duplicate job-skill relations keep the higher label.

    Returns a dict with:
        jobs      - DataFrame [job_id, job_title] for jobs that have relations
        skills    - DataFrame [skill_id, skill_aliases, skill_name] for all training skills
        relations - DataFrame [job_id, skill_id, label] with label 1 or 2
    """
    with open(TRAIN_DIR / "jobid2terms.json", encoding="utf-8") as handle:
        job_terms = json.load(handle)
    with open(TRAIN_DIR / "skillid2terms.json", encoding="utf-8") as handle:
        skill_terms = json.load(handle)

    relations = pd.read_csv(
        TRAIN_DIR / "job2skill.tsv", sep="\t", header=None, names=["job_id", "skill_id", "label"]
    )
    relations["label"] = relations["label"].map(TRAIN_LABELS)
    if relations["label"].isna().any():
        raise ValueError("Unexpected label in job2skill.tsv")
    relations = (
        relations.groupby(["job_id", "skill_id"], as_index=False)["label"].max()
        .astype({"label": int})
    )

    job_ids = sorted(relations["job_id"].unique())
    jobs = pd.DataFrame({
        "job_id": job_ids,
        "job_title": [str(job_terms[job_id][0]).strip() for job_id in job_ids],
    })
    skills = pd.DataFrame({
        "skill_id": list(skill_terms.keys()),
        "skill_aliases": [_clean_aliases(terms) for terms in skill_terms.values()],
    })
    skills["skill_name"] = skills["skill_aliases"].str[0]
    return {"jobs": jobs, "skills": skills, "relations": relations}


# ---------------------------------------------------------------- encoding
def load_jobbert(model_path: str | Path = BASELINE_MODEL, device: str | None = None):
    from sentence_transformers import SentenceTransformer

    return SentenceTransformer(str(model_path), device=device)


def encode_texts(model, texts: list[str], batch_size: int = 64) -> np.ndarray:
    return model.encode(
        list(texts),
        batch_size=batch_size,
        show_progress_bar=False,
        convert_to_numpy=True,
        normalize_embeddings=True,
    ).astype(np.float32)


def encode_mean_aliases(model, aliases_by_skill: list[list[str]], batch_size: int = 64) -> np.ndarray:
    """Phase 1 locked 'mean' strategy: average normalised alias embeddings, renormalise."""
    counts = np.array([len(aliases) for aliases in aliases_by_skill])
    flat = encode_texts(model, [alias for aliases in aliases_by_skill for alias in aliases], batch_size)
    starts = np.concatenate([[0], np.cumsum(counts)[:-1]])
    means = np.add.reduceat(flat, starts, axis=0) / counts[:, None]
    means /= np.maximum(np.linalg.norm(means, axis=1, keepdims=True), 1e-12)
    return means.astype(np.float32)


def rank_skills(scores: np.ndarray) -> np.ndarray:
    """Full ranking of skills per query (stable, identical to ranking_metrics)."""
    return np.argsort(-scores, axis=1, kind="stable")


# -------------------------------------------------------------- dev split
def make_dev_split(query_ids: list[str], seed: int = RANDOM_SEED) -> pd.DataFrame:
    """Split dev queries 50/50 into 'tune' and 'test' with a fixed seed."""
    shuffled = np.random.RandomState(seed).permutation(np.array(sorted(query_ids)))
    n_tune = len(shuffled) // 2
    split = pd.DataFrame({"q_id": shuffled, "split": ["tune"] * n_tune + ["test"] * (len(shuffled) - n_tune)})
    return split.sort_values("q_id", key=lambda s: s.str.extract(r"(\d+)$")[0].astype(int)).reset_index(drop=True)


def load_dev_split() -> pd.DataFrame:
    return pd.read_csv(DEV_SPLIT_PATH)


# ------------------------------------------------------- candidate pools
def load_dev_candidates(with_text: bool = True) -> pd.DataFrame:
    """JobBERT top-K candidates for dev queries.

    Columns: q_id, c_id, rank, score, label, split (+ jobtitle, skill_name).
    """
    candidates = pd.read_csv(DEV_CANDIDATES_PATH)
    if with_text:
        dev = load_dev()
        candidates = candidates.merge(dev["queries"], on="q_id", how="left")
        candidates = candidates.merge(dev["corpus"][["c_id", "skill_name", "skill_aliases"]], on="c_id", how="left")
    return candidates


def dev_alias_overlap_jobs() -> set[str]:
    """Training jobs whose *any* ESCO alias equals a development query title.

    Matching uses preferred and alternative titles (e.g. 'database administrator'
    has the alternative title 'DBA', which is a dev query).
    """
    with open(TRAIN_DIR / "jobid2terms.json", encoding="utf-8") as handle:
        job_terms = json.load(handle)
    dev_titles = set(load_dev()["queries"]["jobtitle"].str.strip().str.lower())
    return {
        job_id for job_id, terms in job_terms.items()
        if any(str(term).strip().lower() in dev_titles for term in terms)
    }


def load_train_candidates(with_text: bool = True, drop_dev_overlap: bool = True) -> pd.DataFrame:
    """JobBERT top-K candidates (same K as the dev pool) for training jobs.

    Columns: job_id, skill_id, rank, score, label, split
    (+ job_title, skill_name, skill_aliases).

    drop_dev_overlap removes training jobs that share any alias with a dev query
    (notebook 08 already excludes them; the filter is kept as a safeguard).
    """
    candidates = pd.read_csv(TRAIN_CANDIDATES_PATH)
    if drop_dev_overlap:
        candidates = candidates[~candidates["job_id"].isin(dev_alias_overlap_jobs())].reset_index(drop=True)
    if with_text:
        train = load_train()
        candidates = candidates.merge(train["jobs"], on="job_id", how="left")
        candidates = candidates.merge(train["skills"], on="skill_id", how="left")
    return candidates
