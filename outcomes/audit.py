"""Auditoria do gabarito: quão identificável é o motivo das issues "sem ação".

Funções puras (sem rede nem arquivo), sobre as linhas já gravadas de `outcomes.jsonl`. Medem o
"motivo identificável" — a fração das `no_action` cujo `reason` é um valor exibível na fila
(`duplicate`, `needs_info`, `usage_question`, `out_of_scope`) em vez do catch-all `other` — e
apontam as combinações `(state_reason, labels_at_close)` que caem em `other`, com uma amostra
determinística para inspeção manual.
"""

import random
from collections import Counter

from .rules import IDENTIFIABLE_REASONS


def audit(outcomes, *, issues=None, sample_size=10, seed=42):
    """Resumo da auditoria do gabarito de um repositório.

    `outcomes` são as linhas de `outcomes.jsonl`; `issues` (opcional) é o dicionário de
    `issues.jsonl` (`{número: linha}`) usado para enriquecer a amostra com o título.
    """
    no_action = [o for o in outcomes if o["label"] == "no_action"]
    reasons = Counter(o["reason"] for o in no_action)
    identifiable = sum(n for reason, n in reasons.items() if reason in IDENTIFIABLE_REASONS)
    total = len(no_action)

    other = [o for o in no_action if o["reason"] == "other"]
    breakdown = Counter()
    for o in other:
        labels = tuple(sorted(o.get("labels_at_close") or ()))
        breakdown[(o.get("state_reason"), labels)] += 1

    ordered = sorted(other, key=lambda o: (o["number"], o.get("closed_at") or ""))
    picked = random.Random(seed).sample(ordered, min(sample_size, len(ordered)))

    return {
        "no_action": total,
        "identifiable": identifiable,
        "identifiable_pct": 100.0 * identifiable / total if total else None,
        "reasons": dict(reasons),
        "other_breakdown": breakdown.most_common(),
        "other_sample": [_sample_entry(o, issues) for o in picked],
    }


def _sample_entry(outcome, issues):
    issue = (issues or {}).get(outcome["number"], {})
    return {"number": outcome["number"], "title": issue.get("title"),
            "state_reason": outcome.get("state_reason"),
            "labels": outcome.get("labels_at_close") or []}
