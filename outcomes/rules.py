"""Regras do gabarito: como um fechamento vira no_action, action ou excluded.

Funções puras (sem rede nem arquivo). Para mudar as regras, crie uma versão nova (ex.: gab-2) e
troque RULES_VERSION: cada desfecho grava a versão usada.

gab-2 (gab-1 + correção do card), nesta ordem:
  1. Sem ação por label de motivo → no_action: a issue tem label de closing_labels. Vem antes da
     inatividade: bot de inatividade que fecha issue com needs-info/duplicate é sem ação.
  2. Inatividade → excluded/stale_bot: quem fechou está em stale_bots ou a issue tem label de
     stale_labels (sem label de motivo).
  3. Sem ação por estado → no_action: state_reason not_planned ou duplicate.
  4. Com ação → action se houver PR mesclado ligado; senão excluded/completed_without_pr.

Decisões do gab-2 adiadas (ver design do change): no_action com PR mesclado segue como no_action;
spam fechado como completed segue como excluded/completed_without_pr.
"""

RULES_VERSION = "gab-2"
REASON_PRIORITY = ("duplicate", "needs_info", "usage_question", "out_of_scope", "other")
# Motivos "identificáveis" (os que a fila consegue exibir): todos menos o catch-all "other".
IDENTIFIABLE_REASONS = ("duplicate", "needs_info", "usage_question", "out_of_scope")


def _norm(names):
    return {n.lower() for n in names or ()}


def classify(*, state_reason, labels, closed_by, merged_pr, repo_cfg):
    """Devolve {"label", "reason", "exclusion_reason"} para um fechamento."""
    labels_lc = _norm(labels)

    # gab-2: label de motivo (closing_labels) prevalece sobre a inatividade.
    mapped = {motive for label, motive in (repo_cfg.get("closing_labels") or {}).items()
              if label.lower() in labels_lc}
    if mapped:
        reason = next(r for r in REASON_PRIORITY if r in mapped)
        return {"label": "no_action", "reason": reason, "exclusion_reason": None}

    stale_bots = _norm(repo_cfg.get("stale_bots"))
    stale_labels = _norm(repo_cfg.get("stale_labels"))
    if (closed_by and closed_by.lower() in stale_bots) or labels_lc & stale_labels:
        return {"label": "excluded", "reason": None, "exclusion_reason": "stale_bot"}

    if state_reason in ("not_planned", "duplicate"):
        reason = "duplicate" if state_reason == "duplicate" else "other"
        return {"label": "no_action", "reason": reason, "exclusion_reason": None}

    if merged_pr:
        return {"label": "action", "reason": None, "exclusion_reason": None}
    return {"label": "excluded", "reason": None, "exclusion_reason": "completed_without_pr"}
