"""Métricas do calibrador no teste, no formato `evaluation` do metrics.schema.json."""
import numpy as np
from sklearn.metrics import brier_score_loss, roc_auc_score

from . import cuts as cuts_mod

LENGTH_BUCKETS = [(0, 50), (50, 150), (150, None)]   # palavras do texto enviado ao Jev


def _precision(y, mask):
    return float(y[mask].mean()) if mask.any() else None


def evaluate(y, p, cut, words):
    y, p, words = np.asarray(y), np.asarray(p, dtype=float), np.asarray(words)
    bands = np.array([cuts_mod.band(v, cut) for v in p])
    no_action = bands == "likely_no_action"
    out = {
        "n": int(len(y)),
        "auc": float(roc_auc_score(y, p)) if 0 < y.mean() < 1 else None,
        "precision_no_action": _precision(y, no_action),
        "recall_no_action": float((no_action & (y == 1)).sum() / max(1, (y == 1).sum())),
        "coverage": float((bands != "human_review").mean()),
        "brier": float(brier_score_loss(y, p)),
        "bands": {b: int((bands == b).sum()) for b in ("attention", "human_review", "likely_no_action")},
        "precision_attention": float((y[bands == "attention"] == 0).mean()) if (bands == "attention").any() else None,
    }
    rel = []
    for lo in np.arange(0, 1, 0.1):
        hi = lo + 0.1
        m = (p >= lo) & ((p < hi) if hi < 1 else (p <= 1))
        if m.any():
            rel.append({"bin_low": round(float(lo), 1), "bin_high": round(float(hi), 1),
                        "mean_pred": float(p[m].mean()), "frac_positive": float(y[m].mean()), "n": int(m.sum())})
    out["reliability"] = rel
    by_len = []
    for lo, hi in LENGTH_BUCKETS:
        m = (words >= lo) & ((words < hi) if hi is not None else True)
        if m.any():
            by_len.append({"min_words": lo, "max_words": hi, "n": int(m.sum()),
                           "precision_no_action": _precision(y, m & no_action),
                           "recall_no_action": float((m & no_action & (y == 1)).sum() / max(1, (m & (y == 1)).sum()))})
    out["by_text_length"] = by_len
    return out


def evaluation_entry(repo, version, res, cut, target):
    """Entrada no formato metrics.schema.json → evaluations[]."""
    return {"design": "temporal", "repo": repo, "model": f"jev+{version}", "n": res["n"], "auc": res["auc"],
            "precision_no_action": res["precision_no_action"], "recall_no_action": res["recall_no_action"],
            "coverage": res["coverage"], "brier": res["brier"], "reliability": res["reliability"],
            "by_text_length": res["by_text_length"], "calibrator": version, "target_precision": target,
            "cuts": {"attention_max": cut["attention_max"], "no_action_min": cut["no_action_min"]}}
