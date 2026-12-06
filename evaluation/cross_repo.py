"""Desenho entre repositórios (cross-repo): calibrar num repositório e testar em outro.

Protocolo: treina o artefato no repositório A (treino + calibração, como o `cal-1`) e avalia no
**teste** do repositório B — o mesmo conjunto do temporal de B, para a comparação ser justa. A AUC é a
métrica primária (é baseada em ordem, robusta à mudança de taxa-base entre repositórios); Brier e faixas
são reportados com a ressalva de que a taxa-base difere.
"""

import numpy as np

from calibrator import cuts, data, features, model
from calibrator.evaluate import evaluate

from .data import REPOS


def fit(train_examples, calibration_examples):
    """Ajusta o artefato (regressão + Platt + cortes) nos dados de treino+calibração, como o `cal-1`.

    Devolve (artefato-base sem gravar, cortes). O artefato-base tem `features`, `scaler`, `coef`,
    `intercept` e `recalibration` — o mesmo formato que `calibrator.model.build` produziria.
    """
    names = features.JEV
    mean, scale, coef, intercept = model.fit(
        names,
        model.matrix(names, train_examples),
        np.array([e.y for e in train_examples]),
    )
    draft = {
        "features": names,
        "scaler": {"mean": mean, "scale": scale},
        "coef": coef,
        "intercept": intercept,
    }
    half = len(calibration_examples) // 2
    recal_part, cut_part = calibration_examples[:half], calibration_examples[half:]
    recal = model.fit_platt(
        [model.logit(draft, x) for x in model.matrix(names, recal_part)],
        [e.y for e in recal_part],
    )
    recal = model.keep_if_better(
        recal,
        [model.logit(draft, x) for x in model.matrix(names, cut_part)],
        [e.y for e in cut_part],
    )
    draft["recalibration"] = recal
    cut = cuts.choose(
        [e.y for e in cut_part],
        [model.proba(draft, x) for x in model.matrix(names, cut_part)],
        model.TARGET_PRECISION,
        model.CONFIDENCE,
    )
    return draft, cut


def cross_repo_eval(data_dir, train_repo, test_repo):
    """Treina no `train_repo` e avalia no teste do `test_repo`. Devolve (resultado, meta)."""
    train_examples, _ = data.load(data_dir, train_repo)
    test_examples, _ = data.load(data_dir, test_repo)
    train_parts = data.split(train_examples)
    test_parts = data.split(test_examples)
    artifact, cut = fit(train_parts.train, train_parts.calibration)
    names = artifact["features"]
    p_test = [model.proba(artifact, x) for x in model.matrix(names, test_parts.test)]
    res = evaluate(
        [e.y for e in test_parts.test],
        p_test,
        cut,
        [len(e.text.split()) for e in test_parts.test],
    )
    meta = {
        "train_repo": train_repo,
        "test_repo": test_repo,
        "n_train": len(train_parts.train),
        "n_calibration": len(train_parts.calibration),
        "n_test": len(test_parts.test),
    }
    return res, cut, meta


def all_pairs(data_dir):
    """Os 6 pares dirigidos (3 repositórios × 2 alvos)."""
    out = {}
    for train_repo in REPOS:
        for test_repo in REPOS:
            if train_repo == test_repo:
                continue
            out[(train_repo, test_repo)] = cross_repo_eval(
                data_dir, train_repo, test_repo
            )
    return out
