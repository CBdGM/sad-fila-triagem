"""Treino e gravação do artefato JSON do calibrador (precisa de numpy e scikit-learn).

A previsão fica em `predict.py`, só com a biblioteca padrão, para rodar no job diário; os nomes dela são
reexportados aqui para quem já usa `model.explain`, `model.load` etc.
"""
import json
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler

from collector.collect import utc

from . import VERSION, features
from .predict import (REASON_OF, ArtifactError, check, contributions, evidence, explain, load,  # noqa: F401
                      logit, motive_strength, pick_reason, proba)

TARGET_PRECISION = 0.9
CONFIDENCE = 0.95
SEED = 42


def fit(names, X, y):
    """Padronização + regressão logística (L2). Devolve (média, desvio, coef, intercepto)."""
    scaler = StandardScaler().fit(X)
    scale = np.where(scaler.scale_ > 0, scaler.scale_, 1.0)
    lr = LogisticRegression(max_iter=5000, random_state=SEED).fit((X - scaler.mean_) / scale, y)
    return scaler.mean_.tolist(), scale.tolist(), lr.coef_[0].tolist(), float(lr.intercept_[0])


def matrix(names, examples):
    return np.array([features.vector(names, e.answers, e.text) for e in examples], dtype=float)


IDENTITY = {"method": "platt", "slope": 1.0, "intercept": 0.0, "n": 0, "applied": False, "note": ""}
MIN_RECAL = 100  # issues mínimas (com as duas classes) para aprender a régua. Escolhido depois de ver a régua
                 # aprendida com 46 issues piorar o TypeScript no teste (registrado no design e no relatório).


def fit_platt(logits, y, min_n=MIN_RECAL):
    """Recalibração de Platt: regressão logística de y sobre o logit do modelo, sem regularização relevante.

    Devolve a régua; se não há dados suficientes ou a inclinação sai <= 0 (inverteria a ordem das
    issues), devolve a identidade com o motivo em `note`, em vez de forçar um ajuste ruim.
    """
    y = np.asarray(y)
    if len(y) < min_n or len(set(y.tolist())) < 2:
        return {**IDENTITY, "n": int(len(y)), "note": f"dados insuficientes ({len(y)} issues; mínimo {min_n}, com as duas classes)"}
    lr = LogisticRegression(C=1e6, max_iter=5000).fit(np.asarray(logits, dtype=float).reshape(-1, 1), y)
    slope, intercept = float(lr.coef_[0][0]), float(lr.intercept_[0])
    if not slope > 0:
        return {**IDENTITY, "n": int(len(y)), "note": f"inclinação {slope:.3f} <= 0 inverteria a ordem; não aplicada"}
    return {"method": "platt", "slope": slope, "intercept": intercept, "n": int(len(y)), "applied": True, "note": ""}


def keep_if_better(rc, logits, y):
    """Mantém a régua só se ela melhora o Brier em dados que não a ajustaram (a metade dos cortes).
    Com poucas issues, uma régua pode piorar as probabilidades; nesse caso volta à identidade."""
    if not rc["applied"]:
        return rc
    y = np.asarray(y, dtype=float)
    z = np.asarray(logits, dtype=float)
    before = float(np.mean((1 / (1 + np.exp(-z)) - y) ** 2))
    after = float(np.mean((1 / (1 + np.exp(-(rc["slope"] * z + rc["intercept"]))) - y) ** 2))
    if after < before:
        return rc
    return {**IDENTITY, "n": rc["n"],
            "note": f"não melhorou o Brier na validação ({after:.3f} contra {before:.3f} sem ela); não aplicada"}


def build(repo, names, cut, metrics, data_info, trained_at=None, *, mean, scale, coef, intercept,
          recalibration=None):
    art = {"schema_version": 1, "version": VERSION, "repo": repo,
           "trained_at": utc(trained_at or datetime.now(timezone.utc)),
           "features": list(names), "scaler": {"mean": mean, "scale": scale}, "coef": coef,
           "intercept": intercept, "recalibration": recalibration or dict(IDENTITY), "cuts": cut,
           "target_precision": TARGET_PRECISION, "confidence": CONFIDENCE, "data": data_info, "metrics": metrics}
    check(art)
    return art


def save(path, art):
    check(art)
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(".tmp")
    tmp.write_text(json.dumps(art, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    tmp.replace(path)
