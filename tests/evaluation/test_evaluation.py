import pytest

from baselines.data import Example
from calibrator import VERSION, data as cdata
from evaluation import cross_repo, prospective, report, robustness


def _answers(p):
    return {
        "is_defect": 1 - p,
        "actionable": 1 - p,
        "enough_info": 1 - p,
        "usage_question": p,
        "severity": {"probs": [0.25, 0.25, 0.25, 0.25], "level": "medium"},
    }


def _examples(repo, n, seed=0):
    import random

    rng = random.Random(seed)
    out = []
    for i in range(n):
        y = int(rng.random() < 0.5)
        out.append(
            Example(
                repo,
                i,
                "2026-01-01T00:00:00Z",
                "texto",
                _answers(0.75 if y else 0.25),
                y,
            )
        )
    return out


def test_cross_repo_treina_em_a_e_testa_em_b(monkeypatch):
    a = _examples("a/r", 150, seed=1)
    b = _examples("b/r", 150, seed=2)
    monkeypatch.setattr(
        cdata, "load", lambda data_dir, repo: ((a if repo == "a/r" else b), "start")
    )
    res, cut, meta = cross_repo.cross_repo_eval("data", "a/r", "b/r")
    assert meta["train_repo"] == "a/r" and meta["test_repo"] == "b/r"
    assert res["n"] == 30  # teste de B (20% de 150)
    assert res["auc"] is not None and res["auc"] > 0.5
    assert cut["no_action_min"] is not None


def test_all_pairs_tem_seis_pares(monkeypatch):
    a = _examples("a/r", 150, seed=1)
    b = _examples("b/r", 150, seed=2)
    c = _examples("c/r", 150, seed=3)
    monkeypatch.setattr(
        cdata,
        "load",
        lambda data_dir, repo: (
            (a if repo == "a/r" else b if repo == "b/r" else c),
            "start",
        ),
    )
    monkeypatch.setattr(cross_repo, "REPOS", ["a/r", "b/r", "c/r"])
    assert len(cross_repo.all_pairs("data")) == 6


def test_frozen_daily_filtra():
    preds = [
        {"mode": "daily", "first_seen": True, "number": 1},
        {"mode": "daily", "first_seen": False, "number": 2},
        {"mode": "backfill", "first_seen": True, "number": 3},
        {"mode": "daily", "first_seen": True, "number": 1},
    ]
    assert list(prospective.frozen_daily(preds)) == [1]


def test_sample_nao_passa_do_total():
    assert robustness._sample(list(range(3)), 50) == [0, 1, 2]


def test_rewrite_client_monta_pedido_e_le_resposta(monkeypatch):
    monkeypatch.setenv("DEEPSEEK_API_KEY", "k")
    sent = {}

    class R:
        status_code = 200
        text = ""

        def json(self):
            return {"choices": [{"message": {"content": "texto reescrito"}}]}

    def fake_post(url, headers, json, timeout):
        sent.update(url=url, json=json, headers=headers, timeout=timeout)
        return R()

    monkeypatch.setattr(robustness.requests, "post", fake_post)
    rewrite = robustness.rewrite_client()
    assert rewrite("issue original") == "texto reescrito"
    assert sent["url"].endswith("/chat/completions")
    assert sent["json"]["messages"][0]["role"] == "system"
    assert "response_format" not in sent["json"]


def test_rewrite_client_sem_chave_erra(monkeypatch):
    monkeypatch.delenv("DEEPSEEK_API_KEY", raising=False)
    with pytest.raises(RuntimeError, match="DEEPSEEK_API_KEY"):
        robustness.rewrite_client()


def test_entry_cross_repo_com_trained_on():
    res = {
        "n": 10,
        "auc": 0.7,
        "precision_no_action": 0.9,
        "recall_no_action": 0.5,
        "coverage": 0.3,
        "brier": 0.2,
        "reliability": [],
        "by_text_length": [],
    }
    cut = {"attention_max": 0.0, "no_action_min": 1.0}
    e = report._entry("cross_repo", "b/r", res, cut, trained_on=["a/r"])
    assert (
        e["design"] == "cross_repo"
        and e["repo"] == "b/r"
        and e["trained_on"] == ["a/r"]
    )
    assert e["model"] == f"jev+{VERSION}"
