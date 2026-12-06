"""Previsão do calibrador a partir do artefato JSON, só com a biblioteca padrão.

Roda no job diário, que não instala scikit-learn nem numpy. O artefato é validado pelo contrato
`calibrator.schema.json` ao carregar; nada é desserializado como código (sem pickle).
z = (x − média) / desvio; logit = intercepto + coef·z; com recalibração, logit' = inclinação·logit + intercepto';
P = 1 / (1 + e^−logit').
"""
import json
import math
from pathlib import Path

from collector import store

from . import cuts as cuts_mod, features

# Perguntas ligadas a motivo (contracts/README.md): só estas viram `reason` na fila.
REASON_OF = {"usage_question": "usage_question", "enough_info": "needs_info", "in_scope": "out_of_scope"}


def motive_strength(question, answers):
    """Quanto a resposta do Jev aponta para o motivo da pergunta (0 a 1)."""
    if question == "usage_question":
        return answers["usage_question"]
    if question == "in_scope":
        return 1 - answers["in_scope"]
    return 1 - answers["enough_info"]


def pick_reason(contrib, answers):
    """Pergunta ligada a motivo que mais pesou a favor de "sem ação", desde que a resposta do Jev aponte
    para o motivo (força ≥ 0,5); sem nenhuma assim, a que o Jev considera mais provável. Evita explicar
    uma issue com motivo que a própria resposta contradiz (ex.: "falta informação" com informação de sobra)."""
    usable = [q for q in REASON_OF if q in contrib and answers.get(q) is not None]
    supported = [q for q in usable if contrib[q] > 0 and motive_strength(q, answers) >= 0.5]
    if supported:
        return max(supported, key=lambda q: contrib[q])
    return max(usable, key=lambda q: motive_strength(q, answers))


class ArtifactError(ValueError):
    """Artefato do calibrador fora do contrato ou inconsistente."""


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


def contributions(artifact, x):
    """Contribuição de cada variável (coef × valor padronizado); positiva aumenta P(sem ação)."""
    return {n: c * (v - m) / s for n, c, v, m, s in
            zip(artifact["features"], artifact["coef"], x, artifact["scaler"]["mean"], artifact["scaler"]["scale"])}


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
    if reason == "out_of_scope":
        return {"kind": "out_of_scope",
                "text": f"O Jev estima {_pct(1 - answers['in_scope'])} de chance de o pedido estar fora do escopo do projeto."}
    if reason == "needs_info":
        return {"kind": "needs_info",
                "text": f"O Jev estima {_pct(1 - answers['enough_info'])} de chance de faltar informação para reproduzir."}
    return {"kind": "usage_question",
            "text": f"O Jev estima {_pct(answers['usage_question'])} de chance de ser uma dúvida de uso, não um defeito."}


def explain(artifact, answers, text=""):
    """Campos do item da fila (queue.schema.json) para uma issue: P, faixa, motivo, contribuições, evidência."""
    x = features.vector(artifact["features"], answers, text)
    # variável ausente (ex.: issue ainda sem chamada B) entra com a média do treino: contribuição zero
    x = [m if v is None else v for v, m in zip(x, artifact["scaler"]["mean"])]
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
