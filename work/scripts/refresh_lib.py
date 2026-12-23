"""Shared code for my Refresh / Content Opportunity lane (notebooks w02-w07 and capstone).

Decision point = 30 days before the export. Windows, counted back from the export:
  w1 = days 61-90   (past)      w2 = days 31-60 (past)      last 30 days = OUTCOME ONLY
Every feature uses w1, w2, or metadata that already existed at the decision point.
"""
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import average_precision_score, roc_auc_score
from sklearn.model_selection import GroupKFold, StratifiedKFold, cross_val_predict
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.tree import DecisionTreeClassifier

ROOT = Path(__file__).resolve().parents[2]
RAW = ROOT / "data" / "raw" / "content_refresh_anonymized.csv"
OUT = ROOT / "work" / "outputs"
FIG = ROOT / "work" / "figures"
SEED = 42
MIN_IMPRESSIONS = 100   # in w2: below this a 20% drop is mostly noise
DROP = 0.20             # label: outcome window is more than 20% below w2

NUMERIC = ["momentum", "log_impressions_w1", "log_impressions_w2", "log_clicks_w1", "log_clicks_w2",
           "log_sessions_w1", "log_sessions_w2", "ctr_w1", "ctr_w2", "age_at_decision",
           "has_keyword", "log_search_volume", "competition_filled"]
CATEGORICAL = ["content_type", "main_intent"]


def load_frame(min_impressions=MIN_IMPRESSIONS, drop=DROP):
    """One row = one page at the decision point."""
    d = pd.read_csv(RAW)
    for m in ("impressions", "clicks", "sessions"):
        d[f"{m}_w1"] = d[f"{m}_90d"] - d[f"{m}_last_30d"] - d[f"{m}_prev_30d"]
        d[f"{m}_w2"] = d[f"{m}_prev_30d"]
    # Age >= 120 at export means >= 90 at the decision point, so all of w1 really existed.
    d = d[(d.impressions_w2 >= min_impressions) & (d.content_age_days >= 120)].reset_index(drop=True)
    d["declined"] = (d.impressions_last_30d < (1 - drop) * d.impressions_w2).astype(int)
    d["momentum"] = np.log((d.impressions_w2 + 10) / (d.impressions_w1 + 10))
    for w in ("w1", "w2"):
        for m in ("impressions", "clicks", "sessions"):
            d[f"log_{m}_{w}"] = np.log1p(d[f"{m}_{w}"])
        d[f"ctr_{w}"] = 100 * d[f"clicks_{w}"] / (d[f"impressions_{w}"] + 10)
    d["age_at_decision"] = d.content_age_days - 30
    d["has_keyword"] = d.search_volume.notna().astype(int)
    d["log_search_volume"] = np.log1p(d.search_volume.fillna(0))
    d["competition_filled"] = d.competition.fillna(0)
    d["past_drop"] = (1 - d.impressions_w2 / (d.impressions_w1 + 1)).clip(0, 1)
    return d


def features(d, extra=()):
    cats = pd.get_dummies(d[CATEGORICAL].fillna("unknown"), dtype=float)
    return pd.concat([d[NUMERIC + list(extra)].fillna(0), cats], axis=1)


def baseline_score(d):
    """Rule: already falling before the decision point, weighted by how visible the page is."""
    return (d.past_drop * np.log10(d.impressions_w2)).to_numpy()


def models():
    return {
        "logistic regression": make_pipeline(StandardScaler(), LogisticRegression(max_iter=2000)),
        "decision tree": DecisionTreeClassifier(max_depth=4, min_samples_leaf=100, random_state=SEED),
        "random forest": RandomForestClassifier(300, max_depth=10, min_samples_leaf=25,
                                                n_jobs=-1, random_state=SEED),
    }


def oof(model, X, d, split="client"):
    """Out-of-fold probabilities. split='client' keeps whole clients out of training."""
    cv, groups = (GroupKFold(5), d.client_id) if split == "client" else (
        StratifiedKFold(5, shuffle=True, random_state=SEED), None)
    return cross_val_predict(model, X, d.declined, cv=cv, groups=groups, method="predict_proba")[:, 1]


def top_k(scores, k):
    return np.argsort(-np.asarray(scores), kind="stable")[:k]


def precision_at(y, scores, k):
    return float(np.asarray(y)[top_k(scores, k)].mean())


def capped_top(d, scores, k, per_client):
    """Top k with at most `per_client` pages from any one client."""
    order = d.assign(_s=scores).sort_values("_s", ascending=False, kind="stable")
    return order[order.groupby("client_id").cumcount() < per_client].head(k)


def metrics(y, s):
    return {"ROC AUC": round(float(roc_auc_score(y, s)), 3),
            "avg precision": round(float(average_precision_score(y, s)), 3),
            **{f"P@{k}": round(precision_at(y, s, k), 3) for k in (50, 100, 500)}}


REASONS = {  # first match wins
    "spike_unwinding": ("Monitor, do not edit yet", "Impressions jumped before the decision point; a drop may be a return to normal"),
    "falling_with_clicks": ("Refresh review", "Already losing impressions and still earning clicks"),
    "visible_no_clicks": ("Title and snippet review", "At least 1,000 impressions in 30 days and zero clicks"),
    "falling_quietly": ("Check, then refresh or merge", "Already losing impressions, no clicks in the past 30 days"),
    "young_page_settling": ("Monitor, recheck in 30 days", "Under 180 days old; early swings are common"),
    "steady": ("Leave alone, watch", "No warning sign before the decision point"),
}


def reason_code(d):
    fell = d.past_drop > 0.20
    return pd.Series(np.select(
        [d.impressions_w2 > 1.5 * (d.impressions_w1 + 1), fell & (d.clicks_w2 > 0),
         (d.impressions_w2 >= 1000) & (d.clicks_w2 == 0), fell, d.age_at_decision < 180],
        list(REASONS)[:5], default="steady"), index=d.index)
