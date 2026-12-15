import pytest

from experimentos import claude
from experimentos.claude import cost, valid


class E:
    def __init__(self, repo, number):
        self.repo, self.number = repo, number


def test_cost_soma_tokens_com_preco_de_tabela():
    cache = {
        ("r", 1): {"input_tokens": 1_000_000, "output_tokens": 0},
        ("r", 2): {"input_tokens": 0, "output_tokens": 1_000_000},
    }
    c = cost(cache, "claude-haiku-5-5")
    assert c["input_tokens"] == 1_000_000 and c["output_tokens"] == 1_000_000
    assert abs(c["usd"] - 0.60) < 1e-9


def test_valid_exige_resposta_numerica():
    cache = {("r", 1): {"p_no_action": 0.4}, ("r", 2): {"p_no_action": None}}
    assert valid(cache, E("r", 1))
    assert not valid(cache, E("r", 2))
    assert not valid(cache, E("r", 3))


def test_cost_rows_so_medidos_e_jev_primeiro():
    from experimentos.claude import cost_rows, cost_table

    jev = {"calls": 10, "tokens": 1000, "seconds": 0.2, "usd": 0.000042}
    llms = {
        "claude-haiku-5-5": (
            {"n": 2, "input_tokens": 2000, "output_tokens": 20, "usd": 0.00021},
            1.0,
        )
    }
    timings = {
        "tfidf_pred_s": 0.0001,
        "tfidf_train_s": 30.0,
        "n_train": 6000,
        "repo": "r",
    }
    rows = cost_rows(jev, llms, 6.0, 0.5, timings)
    assert rows[0][0].startswith("Jev")
    assert [r[0] for r in rows if r[0].startswith("Claude")] == [
        "Claude Haiku 5.5"
    ]  # sem estimativas
    assert not any("estimado" in r[3] for r in rows)
    assert "× Jev" in cost_table(rows)


def test_cost_deepseek_usando_preco_da_tabela():
    cache = {
        ("r", 1): {"input_tokens": 1_000_000, "output_tokens": 0},
        ("r", 2): {"input_tokens": 0, "output_tokens": 1_000_000},
    }
    c = cost(cache, "deepseek-chat")
    assert c["input_tokens"] == 1_000_000 and c["output_tokens"] == 1_000_000
    assert abs(c["usd"] - 1.37) < 1e-9  # 0.27 + 1.10


class Issue:
    def __init__(self, repo, number, text="texto"):
        self.repo, self.number, self.text = repo, number, text


def test_asker_despacha_deepseek_e_rejeita_desconhecido(monkeypatch):
    monkeypatch.setenv("DEEPSEEK_API_KEY", "k")
    assert callable(claude.asker("deepseek-chat"))
    with pytest.raises(ValueError):
        claude.asker("nao-existe")


def test_extract_json_aceita_limpo_e_com_ruido():
    assert claude._extract_json('{"p_no_action": 0.4}') == {"p_no_action": 0.4}
    assert claude._extract_json('pensando...\n```json\n{"p_no_action": 0.2}\n```') == {
        "p_no_action": 0.2
    }
    assert claude._extract_json("sem json") is None


def test_deepseek_asker_monta_pedido_e_le_resposta(monkeypatch):
    monkeypatch.setenv("DEEPSEEK_API_KEY", "k")
    sent = {}

    class R:
        status_code = 200
        text = ""

        def json(self):
            return {
                "choices": [
                    {
                        "message": {"content": '{"p_no_action": 0.3}'},
                        "finish_reason": "stop",
                    }
                ],
                "usage": {"prompt_tokens": 11, "completion_tokens": 2},
            }

    def fake_post(url, headers, json, timeout):
        sent.update(url=url, headers=headers, json=json, timeout=timeout)
        return R()

    monkeypatch.setattr(claude.requests, "post", fake_post)
    out = claude.deepseek_asker("deepseek-chat")(Issue("o/r", 1))
    assert sent["url"].endswith("/chat/completions")
    assert sent["json"]["model"] == "deepseek-chat"
    assert sent["json"]["response_format"] == {"type": "json_object"}
    assert sent["json"]["temperature"] == 0
    assert (
        out["p_no_action"] == 0.3
        and out["input_tokens"] == 11
        and out["output_tokens"] == 2
    )


def test_deepseek_reasoner_sem_response_format(monkeypatch):
    monkeypatch.setenv("DEEPSEEK_API_KEY", "k")
    sent = {}

    class R:
        status_code = 200
        text = ""

        def json(self):
            return {
                "choices": [
                    {
                        "message": {"content": '{"p_no_action": 0.7}'},
                        "finish_reason": "stop",
                    }
                ],
                "usage": {"prompt_tokens": 5, "completion_tokens": 1},
            }

    def fake_post(url, headers, json, timeout):
        sent.update(json=json)
        return R()

    monkeypatch.setattr(claude.requests, "post", fake_post)
    claude.deepseek_asker("deepseek-reasoner")(Issue("o/r", 1))
    assert "response_format" not in sent["json"] and "temperature" not in sent["json"]


def test_deepseek_sem_chave_erra_claro(monkeypatch):
    monkeypatch.delenv("DEEPSEEK_API_KEY", raising=False)
    with pytest.raises(RuntimeError, match="DEEPSEEK_API_KEY"):
        claude.deepseek_asker("deepseek-chat")
