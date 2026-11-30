"""Testes da auditoria do gabarito (motivo identificável das no_action)."""
from outcomes.audit import audit


def outcome(number, *, label="no_action", reason="other", state_reason="not_planned", labels=()):
    return {"number": number, "label": label, "reason": reason, "state_reason": state_reason,
            "labels_at_close": list(labels), "closed_at": f"2026-11-{number:02d}T00:00:00Z"}


def test_motivo_identificavel_e_distribuicao_de_reasons():
    rows = [outcome(1, reason="duplicate"),
            outcome(2, reason="needs_info", labels=["Needs More Info"]),
            outcome(3, reason="other"),
            outcome(4, reason="other", labels=["Won't Fix"]),
            outcome(5, label="action", reason=None, state_reason="completed")]
    a = audit(rows)
    assert (a["no_action"], a["identifiable"], a["identifiable_pct"]) == (4, 2, 50.0)
    assert a["reasons"] == {"duplicate": 1, "needs_info": 1, "other": 2}


def test_sem_no_action_tem_pct_nulo():
    a = audit([outcome(1, label="action", reason=None, state_reason="completed")])
    assert a["no_action"] == 0 and a["identifiable_pct"] is None and a["identifiable"] == 0


def test_breakdown_de_other_por_state_reason_e_labels():
    rows = [outcome(1, state_reason="not_planned"),
            outcome(2, state_reason="not_planned", labels=["Won't Fix"]),
            outcome(3, state_reason="not_planned", labels=["Won't Fix"])]
    a = audit(rows)
    assert a["other_breakdown"] == [(("not_planned", ("Won't Fix",)), 2), (("not_planned", ()), 1)]


def test_amostra_e_deterministica_e_subconjunto():
    rows = [outcome(n) for n in range(1, 30)]
    a = audit(rows, sample_size=5)
    assert len(a["other_sample"]) == 5
    nums = {o["number"] for o in rows}
    assert all(it["number"] in nums for it in a["other_sample"])
    assert a["other_sample"] == audit(rows, sample_size=5)["other_sample"]


def test_amostra_nao_passa_do_total():
    a = audit([outcome(1), outcome(2)], sample_size=10)
    assert len(a["other_sample"]) == 2


def test_amostra_traz_titulo_quando_ha_issues():
    rows = [outcome(1), outcome(2)]
    issues = {1: {"title": "Título um"}, 2: {"title": "Título dois"}}
    a = audit(rows, issues=issues)
    assert {it["title"] for it in a["other_sample"]} == {"Título um", "Título dois"}
