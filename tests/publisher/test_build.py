import json

import pytest

from collector import store
from publisher.build import build, build_items, write
from publisher.__main__ import main

from ..evaluator.fakes import rec

NOW = "2026-11-24T09:00:00Z"
CFG = {"schema_version": 1, "model": "jev-1.14.0", "first_run": {"open_max": 5, "closed_months": 1},
       "repos": [{"repo": "o/r", "closing_labels": {"duplicate": "duplicate"}}]}


def pred(n, level="medium", at="2026-11-22T00:00:00Z"):
    return {"number": n, "predicted_at": at,
            "answers": {"severity": {"probs": [0.25] * 4, "level": level}}}


def issues_of(*records):
    return {r["number"]: r for r in records}


def test_so_abertas_com_previsao():
    issues = issues_of(rec(1), rec(2), rec(3), rec(4, state="closed", closed="2026-11-10T00:00:00Z"))
    items, missing = build_items("o/r", issues, [pred(1), pred(2), pred(4)])
    assert sorted(i["number"] for i in items) == [1, 2] and missing == 1
    it = items[0]
    assert (it["band"], it["p_no_action"], it["reason"], it["evidence"]) == ("human_review", None, None, [])


def test_severidade_da_previsao_mais_recente():
    items, _ = build_items("o/r", issues_of(rec(1)),
                           [pred(1, "low", "2026-11-22T00:00:00Z"), pred(1, "critical", "2026-11-23T00:00:00Z")])
    assert items[0]["severity"] == "critical"


def test_ordem_severidade_depois_data(tmp_path):
    folder = store.repo_dir(tmp_path, "o/r")
    store.write_issues(folder / "issues.jsonl", issues_of(
        rec(1, created="2026-11-01T00:00:00Z"), rec(2, created="2026-11-20T00:00:00Z"),
        rec(3, created="2026-11-05T00:00:00Z")))
    (folder / "predictions.jsonl").write_text(
        "".join(json.dumps(p) + "\n" for p in [pred(1, "low"), pred(2, "critical"), pred(3, "low")]))
    queue, metrics, summary = build(CFG, tmp_path, NOW)
    assert [i["number"] for i in queue["items"]] == [2, 1, 3]
    assert queue["repos"][0]["counts"] == {"attention": 0, "human_review": 3, "likely_no_action": 0}
    assert queue["repos"][0]["calibrator"] is None and metrics["evaluations"] == []
    write(tmp_path / "public", queue, metrics)
    for name, contract in (("queue.json", "queue"), ("metrics.json", "metrics")):
        store.validate(contract, json.loads((tmp_path / "public" / name).read_text()))
    assert "queue.json" in (tmp_path / "public" / "index.html").read_text()


def test_nada_gravado_fora_do_contrato(tmp_path):
    out = tmp_path / "public"
    bad = {"schema_version": 1, "generated_at": NOW, "repos": [], "items": [{"repo": "o/r"}]}
    with pytest.raises(store.ContractError):
        write(out, bad, {"schema_version": 1, "generated_at": NOW, "evaluations": []})
    assert not out.exists()


def test_cli_resumo(tmp_path, capsys):
    import yaml
    cfg = tmp_path / "repos.yaml"
    cfg.write_text(yaml.safe_dump(CFG))
    data = tmp_path / "data"
    folder = store.repo_dir(data, "o/r")
    store.write_issues(folder / "issues.jsonl", issues_of(rec(1), rec(2)))
    (folder / "predictions.jsonl").write_text(json.dumps(pred(1)) + "\n")
    code = main(["--config", str(cfg), "--data-dir", str(data), "--out", str(tmp_path / "public")])
    err = capsys.readouterr().err
    assert code == 0 and "o/r: 1 na fila (1 abertas ainda sem previsão do Jev)" in err


def test_issue_que_saiu_do_repositorio_nao_entra_na_fila():
    gone = {**rec(1), "gone_at": "2026-11-23T00:00:00Z"}
    items, missing = build_items("o/r", issues_of(gone, rec(2)), [pred(1), pred(2)])
    assert [i["number"] for i in items] == [2] and missing == 0


# --- calibrador ligado na publicação ---------------------------------------------------------------

from pathlib import Path

from publisher.build import compatible, sort_items

ROOT = Path(__file__).resolve().parents[2]
VERSIONS = {"model": "jev-1.14.0", "questions": "q1", "cleaning": "clean-1"}


def artifact(no_action_min=0.8, attention_max=0.2):
    """Artefato mínimo: P sobe com usage_question (coef 4 sobre o valor padronizado)."""
    art = json.loads((ROOT / "contracts/examples/calibrator.json").read_text())
    art = {**art, "repo": "o/r", "features": ["is_defect", "actionable", "enough_info", "usage_question",
                                              "severity_expected"],
           "scaler": {"mean": [0.5] * 5, "scale": [0.25] * 5}, "coef": [0, 0, 0, 1.0, 0], "intercept": 0.0,
           "recalibration": {"method": "platt", "slope": 1.0, "intercept": 0.0, "n": 0, "applied": False, "note": ""},
           "cuts": {"attention_max": attention_max, "no_action_min": no_action_min},
           "data": {**art["data"], **{"model": "jev-1.14.0", "questions": "q1", "cleaning": "clean-1"}}}
    return art


def cpred(n, usage, level="medium", versions=VERSIONS):
    return {"number": n, "predicted_at": "2026-11-22T00:00:00Z", "versions": dict(versions), "input_text": "",
            "answers": {"is_defect": 0.5, "actionable": 0.5, "enough_info": 0.5, "usage_question": usage,
                        "severity": {"probs": [0.25] * 4, "level": level}}}


def test_exemplo_de_artefato_aceito():
    from calibrator import predict
    predict.check(artifact())


def test_faixas_motivo_e_evidencia():
    items, _ = build_items("o/r", issues_of(rec(1), rec(2), rec(3)),
                           [cpred(1, 0.95), cpred(2, 0.5), cpred(3, 0.02)], artifact())
    by = {i["number"]: i for i in items}
    assert by[1]["band"] == "likely_no_action" and by[1]["p_no_action"] > 0.8
    assert by[1]["reason"] == "usage_question" and by[1]["evidence"][0]["kind"] == "usage_question"
    assert by[2]["band"] == "human_review" and by[2]["p_no_action"] == 0.5 and by[2]["reason"] is None
    assert by[3]["band"] == "attention" and by[3]["evidence"] == []
    assert by[1]["contributions"][0] == {"question": "usage_question", "weight": round(4 * 0.45, 4)}
    for it in items:
        store.validate("queue", {"schema_version": 1, "generated_at": NOW, "repos": [], "items": [it]})


def test_versoes_diferentes_vao_para_revisao_humana_sem_p():
    other = {**VERSIONS, "questions": "q2"}
    assert not compatible(artifact(), cpred(1, 0.95, versions=other))
    items, _ = build_items("o/r", issues_of(rec(1)), [cpred(1, 0.95, versions=other)], artifact())
    assert (items[0]["band"], items[0]["p_no_action"], items[0]["reason"]) == ("human_review", None, None)


def test_ordem_por_faixa():
    base = {"repo": "o/r", "created_at": "2026-11-01T00:00:00Z", "reason": None, "evidence": []}
    its = [
        {**base, "number": 1, "band": "likely_no_action", "p_no_action": 0.85, "severity": "low"},
        {**base, "number": 2, "band": "likely_no_action", "p_no_action": 0.95, "severity": "low"},
        {**base, "number": 3, "band": "human_review", "p_no_action": 0.7, "severity": "critical"},
        {**base, "number": 4, "band": "human_review", "p_no_action": 0.2, "severity": "low"},
        {**base, "number": 5, "band": "human_review", "p_no_action": None, "severity": "critical"},
        {**base, "number": 6, "band": "attention", "p_no_action": 0.1, "severity": "low"},
        {**base, "number": 7, "band": "attention", "p_no_action": 0.15, "severity": "critical",
         "created_at": "2026-11-20T00:00:00Z"},
    ]
    assert [i["number"] for i in sort_items(its)] == [7, 6, 4, 3, 5, 2, 1]


def test_build_com_calibrador_contagens_e_metricas(tmp_path):
    folder = store.repo_dir(tmp_path, "o/r")
    store.write_issues(folder / "issues.jsonl", issues_of(rec(1), rec(2), rec(3)))
    (folder / "predictions.jsonl").write_text(
        "".join(json.dumps(p) + "\n" for p in [cpred(1, 0.95), cpred(2, 0.5), cpred(3, 0.9)]))
    cal = tmp_path / "calibrators"
    cal.mkdir()
    (cal / "o__r.json").write_text(json.dumps(artifact()))
    queue, metrics, summary = build(CFG, tmp_path, NOW, cal)
    r = queue["repos"][0]
    assert r["calibrator"] == "cal-1"
    assert r["counts"] == {"attention": 0, "human_review": 1, "likely_no_action": 2}
    assert [i["number"] for i in queue["items"]] == [2, 1, 3]
    [ev] = metrics["evaluations"]
    assert ev["repo"] == "o/r" and ev["model"] == "jev+cal-1" and ev["design"] == "temporal"
    write(tmp_path / "public", queue, metrics)  # valida os dois contratos


def test_artefato_invalido_e_erro(tmp_path, capsys):
    import yaml
    cfg = tmp_path / "repos.yaml"
    cfg.write_text(yaml.safe_dump(CFG))
    data = tmp_path / "data"
    folder = store.repo_dir(data, "o/r")
    store.write_issues(folder / "issues.jsonl", issues_of(rec(1)))
    (folder / "predictions.jsonl").write_text(json.dumps(cpred(1, 0.9)) + "\n")
    cal = tmp_path / "calibrators"
    cal.mkdir()
    (cal / "o__r.json").write_text(json.dumps({**artifact(), "coef": [1.0]}))
    out = tmp_path / "public"
    assert main(["--config", str(cfg), "--data-dir", str(data), "--out", str(out), "--calibrators-dir", str(cal)]) == 1
    assert not out.exists() and "ERRO" in capsys.readouterr().err


def test_artefatos_versionados_sao_validos():
    from calibrator import predict
    arts = sorted((ROOT / "calibrators").glob("*.json"))
    assert arts
    for path in arts:
        art = predict.load(path)
        assert path.name == art["repo"].replace("/", "__") + ".json"


# ---------- chamada B (in_scope)

CARD = "a" * 64


def scope_artifact():
    """P sobe quando in_scope é baixo (coef −4 sobre o valor padronizado); as outras variáveis não pesam."""
    art = artifact()
    art = {**art, "features": art["features"] + ["in_scope"],
           "scaler": {"mean": [0.5] * 6, "scale": [0.25] * 6}, "coef": [0, 0, 0, 0, 0, -4.0],
           "data": {**art["data"], "scope_card_sha256": CARD}}
    from calibrator import predict
    predict.check(art)
    return art


def spred(n, in_scope, card=CARD):
    p = cpred(n, 0.1)
    p["answers"]["in_scope"] = in_scope
    if card:
        p["versions"]["scope_card_sha256"] = card
    return p


def test_fora_do_escopo_vira_motivo_com_evidencia():
    items, _ = build_items("o/r", issues_of(rec(1)), [spred(1, 0.02)], scope_artifact())
    (it,) = items
    assert it["band"] == "likely_no_action" and it["reason"] == "out_of_scope"
    assert it["evidence"][0]["kind"] == "out_of_scope"
    assert {"question": "in_scope", "weight": it["contributions"][0]["weight"]} == it["contributions"][0]


def test_sem_chamada_b_ou_com_outro_cartao_usa_a_media():
    art = scope_artifact()
    sem_b = cpred(1, 0.1)
    outro = spred(2, 0.02, card="b" * 64)
    items, _ = build_items("o/r", issues_of(rec(1), rec(2)), [sem_b, outro], art)
    for it in items:
        assert it["p_no_action"] == 0.5 and it["band"] == "human_review"
