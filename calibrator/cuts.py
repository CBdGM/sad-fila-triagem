"""Cortes das faixas pela precisão-alvo, usando o limite inferior de Wilson (como pede a proposta)."""
import math
from statistics import NormalDist

MIN_BAND = 20   # a faixa precisa ter ao menos isto na calibração, para a precisão não vir de poucos casos


def wilson_lower(k, n, confidence=0.95):
    """Limite inferior unilateral de Wilson para a proporção k/n."""
    if n == 0:
        return 0.0
    z = NormalDist().inv_cdf(confidence)
    p = k / n
    den = 1 + z * z / n
    centre = p + z * z / (2 * n)
    margin = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n))
    return max(0.0, (centre - margin) / den)


def _best(y_pos, scores, target, confidence, min_band):
    """Maior quantidade marcada (scores em ordem decrescente) cujo limite inferior da precisão >= alvo.
    Devolve o score de corte (o último incluído) ou None."""
    order = sorted(range(len(scores)), key=lambda i: -scores[i])
    best, k = None, 0
    for j, i in enumerate(order, 1):
        k += y_pos[i]
        last_of_tie = j == len(order) or scores[order[j]] != scores[i]
        if last_of_tie and j >= min_band and wilson_lower(k, j, confidence) >= target:
            best = scores[i]
    return best


def choose(y, p, target=0.9, confidence=0.95, min_band=MIN_BAND):
    """Cortes {attention_max, no_action_min} a partir da calibração (y: 1 = sem ação; p: P(sem ação)).

    likely_no_action: p >= no_action_min; attention: p < attention_max; o resto é human_review.
    Faixa sem corte possível fica vazia (no_action_min = 1, attention_max = 0).
    """
    hi = _best([int(v == 1) for v in y], list(p), target, confidence, min_band)
    lo = _best([int(v == 0) for v in y], [-v for v in p], target, confidence, min_band)
    no_action_min = 1.0 if hi is None else float(hi)
    # attention inclui p <= -lo; como a faixa é "p < attention_max", usa o próximo valor acima
    attention_max = 0.0 if lo is None else float(math.nextafter(-lo, 1.0))
    attention_max = min(attention_max, no_action_min)
    return {"attention_max": attention_max, "no_action_min": no_action_min}


def band(p, cuts):
    if p >= cuts["no_action_min"]:
        return "likely_no_action"
    if p < cuts["attention_max"]:
        return "attention"
    return "human_review"
