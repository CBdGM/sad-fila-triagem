"""Chamada B no avaliador: cartão de escopo + issue → in_scope, gravada junto com a chamada A."""
import hashlib
from datetime import datetime, timezone

import pytest

from audit.checks import integrity_errors
from collector import store
from evaluator import jev, scope
from evaluator.run import evaluate_repo

from .fakes import MODEL, GitHubSession, JevSession, rec, texts_of, write

NOW = datetime(2026, 12, 6, 7, 0, tzinfo=timezone.utc)
CARD = "## What the project is\nA test project.\n## In scope\nBugs.\n## Out of scope\nSupport questions."
CARD_SHA = hashlib.sha256(CARD.encode("utf-8")).hexdigest()


def preds(folder):
    return store.read_jsonl(folder / "predictions.jsonl")


def with_card(tmp_path, records, card=CARD):
    folder = write(tmp_path, records)
    (folder / "scope.md").write_text(card + "\n", encoding="utf-8")
    return folder


class Scope:
    """ask_scope simulado: devolve 0,2 e conta as chamadas; `fail` = números em que a chamada B falha."""

    def __init__(self, fail=()):
        self.fail, self.seen = set(fail), []

    def __call__(self, s, model, repo, card, text):
        n = int(text.split()[1])  # "Issue <n> ..."
        self.seen.append(n)
        if n in self.fail:
            raise jev.JevError("Jev: 3 tentativas com limite, sobrecarga ou erro do servidor")
        return 0.2, {"call": "B", "served_by": MODEL, "request_id": f"reqB_{n}", "latency_ms": 5.0, "tokens": 700}, len(text)


def run(tmp_path, gh, js, ask_scope, **kw):
    kw.setdefault("mode", "daily")
    return evaluate_repo(gh, js, "o/r", MODEL, tmp_path, now=NOW, ask_scope=ask_scope,
                         ask=lambda s, m, t: jev.ask(s, m, t, base="https://x"), **kw)


def test_sem_cartao_nao_ha_chamada_b(tmp_path):
    records = [rec(1)]
    folder = write(tmp_path, records)
    sc = Scope()
    run(tmp_path, GitHubSession(texts_of(records)), JevSession(), sc)
    assert sc.seen == [] and "in_scope" not in preds(folder)[0]["answers"]


def test_issue_nova_tem_a_e_b_na_mesma_linha(tmp_path):
    records = [rec(1)]
    folder = with_card(tmp_path, records)
    res = run(tmp_path, GitHubSession(texts_of(records)), JevSession(), Scope())
    (p,) = preds(folder)
    store.validate("prediction", p)
    assert res["scope"] == 1 and res["tokens"] == 320 + 700
    assert p["answers"]["in_scope"] == 0.2 and p["first_seen"] is True
    assert p["versions"]["scope_card_sha256"] == CARD_SHA
    assert [c["call"] for c in p["provenance"]["calls"]] == ["A", "B"]


def test_a_ja_gravada_e_reaproveitada_e_so_a_b_e_feita(tmp_path):
    records = [rec(1)]
    folder = write(tmp_path, records)
    run(tmp_path, GitHubSession(texts_of(records)), JevSession(), Scope())  # sem cartão: só a A
    (folder / "scope.md").write_text(CARD, encoding="utf-8")
    js, gh = JevSession(), GitHubSession(texts_of(records))
    res = run(tmp_path, gh, js, Scope())
    a, ab = preds(folder)
    assert js.calls == [] and gh.calls == 0  # nem a A de novo nem o GitHub
    assert res["added"] == 1 and ab["first_seen"] is False
    assert {k: v for k, v in ab["answers"].items() if k != "in_scope"} == a["answers"]
    assert ab["provenance"]["calls"][0] == a["provenance"]["calls"][0]
    assert "input_text" not in ab and ab["body_sha256"] == a["body_sha256"]  # o texto fica só na linha da A
    assert integrity_errors({r["number"]: r for r in records}, [], preds(folder)) == []


def test_falha_na_b_grava_so_a_a_e_completa_depois(tmp_path):
    records = [rec(1), rec(2)]
    folder = with_card(tmp_path, records)
    res = run(tmp_path, GitHubSession(texts_of(records)), JevSession(), Scope(fail={1}))
    assert res["scope_failed"] == [1]
    p1 = [p for p in preds(folder) if p["number"] == 1]
    assert len(p1) == 1 and "in_scope" not in p1[0]["answers"] and "scope_card_sha256" not in p1[0]["versions"]
    js = JevSession()
    res = run(tmp_path, GitHubSession(texts_of(records)), js, Scope())
    assert res["added"] == 1 and res["scope"] == 1 and js.calls == []  # só a B da issue 1
    assert preds(folder)[-1]["answers"]["in_scope"] == 0.2


def test_duas_execucoes_com_cartao_nao_repetem(tmp_path):
    records = [rec(1)]
    with_card(tmp_path, records)
    run(tmp_path, GitHubSession(texts_of(records)), JevSession(), Scope())
    sc = Scope()
    assert run(tmp_path, GitHubSession(texts_of(records)), JevSession(), sc)["added"] == 0 and sc.seen == []


def test_cartao_novo_pede_a_b_de_novo(tmp_path):
    records = [rec(1)]
    folder = with_card(tmp_path, records)
    run(tmp_path, GitHubSession(texts_of(records)), JevSession(), Scope())
    (folder / "scope.md").write_text(CARD + "\nMore.", encoding="utf-8")
    assert run(tmp_path, GitHubSession(texts_of(records)), JevSession(), Scope())["scope"] == 1


def test_cartao_grande_demais_e_erro(tmp_path):
    with_card(tmp_path, [rec(1)], card="palavra " * 301)
    with pytest.raises(scope.CardError):
        scope.load_card(tmp_path, "o/r")


def test_estado_da_chamada_b():
    assert scope.state("o/r", "CARD", "texto") == "PROJECT SCOPE (o/r):\nCARD\n\nISSUE:\ntexto"


def test_texto_longo_e_cortado_e_repetido():
    sent = []

    def ask(text):
        sent.append(len(text))
        if len(text) > 10:
            raise jev.JevError('Jev 400: {"detail":{"error_type":"max_tokens_exceeded"}}')
        return {"in_scope": {"type": "noul", "noul": 0.5}}, {"call": "B"}

    raw, prov, n = scope.ask_fitting(ask, "x" * 40)
    assert sent == [40, 20, 10] and n == 10
