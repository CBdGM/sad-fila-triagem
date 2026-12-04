from experimentos.claude import cost, valid


class E:
    def __init__(self, repo, number):
        self.repo, self.number = repo, number


def test_cost_soma_tokens_com_preco_de_tabela():
    cache = {("r", 1): {"input_tokens": 1_000_000, "output_tokens": 0},
             ("r", 2): {"input_tokens": 0, "output_tokens": 1_000_000}}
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
    claudes = {"claude-haiku-5-5": ({"n": 2, "input_tokens": 2000, "output_tokens": 20, "usd": 0.00021}, 1.0)}
    timings = {"tfidf_pred_s": 0.0001, "tfidf_train_s": 30.0, "n_train": 6000, "repo": "r"}
    rows = cost_rows(jev, claudes, 6.0, 0.5, timings)
    assert rows[0][0].startswith("Jev")
    assert [r[0] for r in rows if r[0].startswith("Claude")] == ["Claude claude-haiku-5-5"]  # sem estimativas
    assert not any("estimado" in r[3] for r in rows)
    assert "× Jev" in cost_table(rows)
