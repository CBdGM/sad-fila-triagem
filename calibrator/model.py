"""Treino, artefato JSON e previsão do calibrador.

O artefato é JSON validado pelo contrato `calibrator.schema.json` ao gravar e ao carregar; nada é
desserializado como código (sem pickle). A previsão é calculada direto dos números do artefato, sem
depender do scikit-learn: z = (x − média) / desvio; P = 1 / (1 + e^−(intercepto + coef·z)).
"""
import json
import math
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler

from collector import store
from collector.collect import utc

from . import VERSION, cuts as cuts_mod, features

TARGET_PRECISION = 0.9
CONFIDENCE = 0.95
SEED = 42

# Perguntas ligadas a motivo (contracts/README.md): só estas viram `reason` na fila.
REASON_OF = {"usage_question": "usage_question", "enough_info": "needs_info"}


def motive_strength(question, answers):
    """Quanto a resposta do Jev aponta para o motivo da pergunta (0 a 1)."""
    return answers["usage_question"] if question == "usage_question" else 1 - answers["enough_info"]


def pick_reason(contrib, answers):
    """Pergunta ligada a motivo que mais pesou a favor de "sem ação", desde que a resposta do Jev aponte
    para o motivo (força ≥ 0,5); sem nenhuma assim, a que o Jev considera mais provável. Evita explicar
    uma issue com motivo que a própria resposta contradiz (ex.: "falta informação" com informação de sobra)."""
    supported = [q for q in REASON_OF if contrib[q] > 0 and motive_strength(q, answers) >= 0.5]
    if supported:
        return max(supported, key=lambda q: contrib[q])
    return max(REASON_OF, key=lambda q: motive_strength(q, answers))


class ArtifactError(ValueError):
    """Artefato do calibrador fora do contrato ou inconsistente."""


def fit(names, X, y):
    """Padronização + regressão logística (L2). Devolve (média, desvio, coef, intercepto)."""
    scaler = StandardScaler().fit(X)
    scale = np.where(scaler.scale_ > 0, scaler.scale_, 1.0)
    lr = LogisticRegression(max_iter=5000, random_state=SEED).fit((X - scaler.mean_) / scale, y)
    return scaler.mean_.tolist(), scale.tolist(), lr.coef_[0].tolist(), float(lr.intercept_[0])


def matrix(names, examples):
    return np.array([features.vector(names, e.answers, e.text) for e in examples], dtype=float)


def _sigmoid(z):
    if z >= 0:
        return 1 / (1 + math.exp(-z))
    e = math.exp(z)
    return e / (1 + e)


def logit(artifact, x):
    """Logit do modelo base (antes da recalibração), para um vetor na ordem de `features`."""
    return artifact["intercept"] + sum(c * (v - m) / s for c, v, m, s in
                                       zip(artifact["coef"], x, artifact["scaler"]["mean"], artifact["scaler"]["scale"]))


def proba(artifact, x):
    """P(sem ação) a partir do artefato: modelo base e, se houver, a recalibração de Platt (slope > 0)."""
    z = logit(artifact, x)
    rc = artifact.get("recalibration")
    if rc:
        z = rc["slope"] * z + rc["intercept"]
    return _sigmoid(z)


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


def contributions(artifact, x):
    """Contribuição de cada variável (coef × valor padronizado); positiva aumenta P(sem ação)."""
    return {n: c * (v - m) / s for n, c, v, m, s in
            zip(artifact["features"], artifact["coef"], x, artifact["scaler"]["mean"], artifact["scaler"]["scale"])}


def build(repo, names, cut, metrics, data_info, trained_at=None, *, mean, scale, coef, intercept,
          recalibration=None):
    art = {"schema_version": 1, "version": VERSION, "repo": repo,
           "trained_at": utc(trained_at or datetime.now(timezone.utc)),
           "features": list(names), "scaler": {"mean": mean, "scale": scale}, "coef": coef,
           "intercept": intercept, "recalibration": recalibration or dict(IDENTITY), "cuts": cut,
           "target_precision": TARGET_PRECISION, "confidence": CONFIDENCE, "data": data_info, "metrics": metrics}
    check(art)
    return art


def check(art):
    try:
        store.validate("calibrator", art, f"calibrador de {art.get('repo', '?')}")
    except store.ContractError as e:
        raise ArtifactError(str(e)) from None
    n = len(art["features"])
    if not (len(art["coef"]) == len(art["scaler"]["mean"]) == len(art["scaler"]["scale"]) == n):
        raise ArtifactError("features, coef, mean e scale precisam ter o mesmo tamanho")
    if art["cuts"]["attention_max"] > art["cuts"]["no_action_min"]:
        raise ArtifactError("attention_max maior que no_action_min")


def save(path, art):
    check(art)
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(".tmp")
    tmp.write_text(json.dumps(art, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    tmp.replace(path)


def load(path):
    try:
        art = json.loads(Path(path).read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as e:
        raise ArtifactError(f"não foi possível ler {path}: {e}") from None
    check(art)
    return art


def _pct(x):
    return f"{100 * x:.0f}%"


def evidence(reason, answers):
    if reason == "needs_info":
        return {"kind": "needs_info",
                "text": f"O Jev estima {_pct(1 - answers['enough_info'])} de chance de faltar informação para reproduzir."}
    return {"kind": "usage_question",
            "text": f"O Jev estima {_pct(answers['usage_question'])} de chance de ser uma dúvida de uso, não um defeito."}


def explain(artifact, answers, text=""):
    """Campos do item da fila (queue.schema.json) para uma issue: P, faixa, motivo, contribuições, evidência."""
    x = features.vector(artifact["features"], answers, text)
    p = proba(artifact, x)
    contrib = contributions(artifact, x)
    b = cuts_mod.band(p, artifact["cuts"])
    reason, ev = None, []
    if b == "likely_no_action":
        reason = REASON_OF[pick_reason(contrib, answers)]
        ev = [evidence(reason, answers)]
    return {"p_no_action": round(p, 4), "band": b, "reason": reason,
            "contributions": [{"question": features.QUESTION[n], "weight": round(w, 4)}
                              for n, w in sorted(contrib.items(), key=lambda kv: -abs(kv[1]))
                              if n in features.QUESTION],
            "evidence": ev}
