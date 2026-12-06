"""Treino do calibrador de um repositório: partes no tempo, ajuste, cortes e avaliação no teste."""
import numpy as np

from evaluator.clean import CLEANING_VERSION
from evaluator.questions import QUESTIONS_VERSION
from outcomes.rules import RULES_VERSION

from evaluator import scope

from . import VERSION, cuts, data, features, model
from .evaluate import evaluate

MIN_PART = 30   # cada parte (treino, calibração, teste) precisa disto para o resultado significar algo


class NotEnoughData(ValueError):
    pass


def train_repo(data_dir, repo, jev_model, feature_set="jev", now=None):
    if feature_set == "auto":
        feature_set = "jev+escopo" if scope.load_card(data_dir, repo) else "jev"
    names = features.SETS[feature_set]
    examples, start = data.load(data_dir, repo)
    card = None
    if "in_scope" in names:
        card = scope.load_card(data_dir, repo)
        if card is None:
            raise NotEnoughData(f"{repo}: in_scope pedido, mas não há cartão de escopo (data/<repo>/scope.md)")
        missing = [e.number for e in examples if e.answers.get("in_scope") is None]
        if missing:
            raise NotEnoughData(f"{repo}: {len(missing)} issues de treino sem chamada B (ex.: {missing[:5]}); "
                                "rode python -m evaluator --mode backfill antes")
    parts = data.split(examples)
    for name, xs in (("treino", parts.train), ("calibração", parts.calibration), ("teste", parts.test)):
        if len(xs) < MIN_PART or len({e.y for e in xs}) < 2:
            raise NotEnoughData(f"{repo}: {name} com {len(xs)} issues (mínimo {MIN_PART}, com as duas classes)")

    X_tr, y_tr = model.matrix(names, parts.train), np.array([e.y for e in parts.train])
    mean, scale, coef, intercept = model.fit(names, X_tr, y_tr)
    draft = {"features": names, "scaler": {"mean": mean, "scale": scale}, "coef": coef, "intercept": intercept}

    # A calibração é dividida no tempo: a metade mais antiga aprende a régua de Platt, a mais recente
    # escolhe os cortes já na escala recalibrada. O teste não participa de nenhuma escolha.
    half = len(parts.calibration) // 2
    recal_part, cut_part = parts.calibration[:half], parts.calibration[half:]
    recal = model.fit_platt([model.logit(draft, x) for x in model.matrix(names, recal_part)],
                            [e.y for e in recal_part])
    # só fica se melhorar as probabilidades na metade dos cortes (que não ajustou a régua)
    recal = model.keep_if_better(recal, [model.logit(draft, x) for x in model.matrix(names, cut_part)],
                                 [e.y for e in cut_part])
    draft["recalibration"] = recal

    p_cut = [model.proba(draft, x) for x in model.matrix(names, cut_part)]
    cut = cuts.choose([e.y for e in cut_part], p_cut, model.TARGET_PRECISION, model.CONFIDENCE)

    X_te, y_te = model.matrix(names, parts.test), [e.y for e in parts.test]
    p_test = [model.proba(draft, x) for x in X_te]
    res = evaluate(y_te, p_test, cut, [len(e.text.split()) for e in parts.test])
    base = {k: v for k, v in draft.items() if k != "recalibration"}
    res_before = evaluate(y_te, [model.proba(base, x) for x in X_te], cut, [len(e.text.split()) for e in parts.test])
    res["brier_before_recalibration"] = res_before["brier"]
    res["reliability_before_recalibration"] = res_before["reliability"]

    info = {"rules_version": RULES_VERSION, "questions": QUESTIONS_VERSION, "cleaning": CLEANING_VERSION,
            "model": jev_model, "window_start": start, "n_train": len(parts.train),
            "n_calibration": len(parts.calibration), "n_test": len(parts.test),
            "train_period": data.period(parts.train), "calibration_period": data.period(parts.calibration),
            "test_period": data.period(parts.test)}
    if card:
        info["scope_card_sha256"] = card[1]
    metrics = {k: res[k] for k in ("auc", "precision_no_action", "recall_no_action", "coverage", "brier",
                                   "brier_before_recalibration")}
    art = model.build(repo, names, cut, metrics, info, now, mean=mean, scale=scale, coef=coef, intercept=intercept,
                      recalibration=recal)
    return art, res, parts


__all__ = ["train_repo", "NotEnoughData", "VERSION"]
