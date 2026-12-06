import json
from datetime import datetime, timezone

import numpy as np
import pytest
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler

from calibrator import cuts, data, features, model
from calibrator.__main__ import main
from collector import store

from ..baselines.test_baselines import write_repo
from ..evaluator.fakes import rec

NOW = datetime(2026, 11, 24, tzinfo=timezone.utc)


def answers(is_defect=0.5, actionable=0.5, enough_info=0.5, usage=0.1, sev=(0.25, 0.25, 0.25, 0.25)):
    return {"is_defect": is_defect, "actionable": actionable, "enough_info": enough_info, "usage_question": usage,
            "severity": {"probs": list(sev), "level": "low"}}


# ---------- cortes

def test_wilson_valor_conhecido():
    # (p + z²/2n − z·√(p(1−p)/n + z²/4n²)) / (1 + z²/n), z = 1,645: 0,8396 para 90 de 100
    assert cuts.wilson_lower(90, 100) == pytest.approx(0.8396, abs=0.0005)
    assert cuts.wilson_lower(0, 0) == 0.0
    assert cuts.wilson_lower(10, 10) < 1.0                      # nunca dá certeza com poucos casos


def test_cortes_separam_quando_ha_sinal():
    y = [1] * 60 + [0] * 60
    p = [0.9 + i / 1000 for i in range(60)] + [0.1 + i / 1000 for i in range(60)]
    c = cuts.choose(y, p)
    assert 0.1 < c["attention_max"] <= c["no_action_min"] <= 0.9
    bands = [cuts.band(v, c) for v in p]
    # a regra maximiza a cobertura mantendo o limite inferior da precisão ≥ 90%: cada faixa acerta ≥ 90%
    noact = [yy for yy, b in zip(y, bands) if b == "likely_no_action"]
    att = [yy for yy, b in zip(y, bands) if b == "attention"]
    assert sum(noact) / len(noact) >= 0.9 and att.count(0) / len(att) >= 0.9
    assert all(b == "likely_no_action" for b in bands[:60])    # todas as "sem ação" estão na faixa


def test_alvo_inatingivel_deixa_faixas_vazias():
    rng = np.random.default_rng(0)
    y, p = rng.integers(0, 2, 200).tolist(), rng.random(200).tolist()
    c = cuts.choose(y, p)
    assert c == {"attention_max": 0.0, "no_action_min": 1.0}
    assert {cuts.band(v, c) for v in p} == {"human_review"}


def test_faixa_pequena_nao_conta():
    y, p = [1] * 10 + [0] * 100, [0.99] * 10 + [0.5] * 100      # 10 acertos perfeitos, mas abaixo do mínimo de 20
    assert cuts.choose(y, p)["no_action_min"] == 1.0


# ---------- modelo e artefato

def _trained(names=features.JEV, n=200, seed=1):
    rng = np.random.default_rng(seed)
    X = rng.random((n, len(names)))
    y = (X[:, 1] + rng.normal(0, 0.2, n) < 0.5).astype(int)  # pouco "actionable" → sem ação
    return X, y, model.fit(names, X, y)


def test_previsao_do_json_bate_com_scikit_learn():
    X, y, (mean, scale, coef, intercept) = _trained()
    draft = {"features": features.JEV, "scaler": {"mean": mean, "scale": scale}, "coef": coef, "intercept": intercept}
    sc = StandardScaler().fit(X)
    lr = LogisticRegression(max_iter=5000, random_state=model.SEED).fit(sc.transform(X), y)
    expected = lr.predict_proba(sc.transform(X))[:, 1]
    got = np.array([model.proba(draft, x) for x in X])
    assert np.allclose(got, expected, atol=1e-9)


def _artifact(cut=None):
    X, y, (mean, scale, coef, intercept) = _trained()
    info = {"rules_version": "gab-1", "questions": "q1", "cleaning": "clean-1", "model": "jev-1.14.0",
            "window_start": "2026-05-24T00:00:00Z", "n_train": 120, "n_calibration": 40, "n_test": 40,
            "train_period": ["2026-01-01", "2026-06-01"], "calibration_period": ["2026-06-01", "2026-08-01"],
            "test_period": ["2026-08-01", "2026-11-01"]}
    metrics = {"auc": 0.8, "precision_no_action": None, "recall_no_action": 0.0, "coverage": 0.0, "brier": 0.2,
               "brier_before_recalibration": 0.21}
    return model.build("o/r", features.JEV, cut or {"attention_max": 0.2, "no_action_min": 0.8}, metrics, info, NOW,
                       mean=mean, scale=scale, coef=coef, intercept=intercept)


def test_artefato_ida_e_volta_e_valido(tmp_path):
    art = _artifact()
    path = tmp_path / "o__r.json"
    model.save(path, art)
    assert model.load(path) == art
    assert path.read_text().lstrip().startswith("{")            # JSON, nada executável


@pytest.mark.parametrize("tamper", [
    lambda a: a["coef"].pop(),                                    # tamanhos diferentes
    lambda a: a.update(extra=1),                                  # campo fora do contrato
    lambda a: a["cuts"].update(attention_max=0.9, no_action_min=0.1),
    lambda a: a["scaler"]["scale"].__setitem__(0, 0),             # divisão por zero
])
def test_artefato_adulterado_falha_ao_carregar(tmp_path, tamper):
    art = _artifact()
    tamper(art)
    path = tmp_path / "x.json"
    path.write_text(json.dumps(art))
    with pytest.raises(model.ArtifactError):
        model.load(path)


def test_explica_issue_na_faixa_sem_acao_com_motivo_e_evidencia():
    art = _artifact({"attention_max": 0.0, "no_action_min": 0.5})
    out = model.explain(art, answers(actionable=0.0, enough_info=0.05, usage=0.02))
    assert out["band"] == "likely_no_action" and out["reason"] in ("needs_info", "usage_question")
    assert out["evidence"] and out["evidence"][0]["kind"] == out["reason"]
    assert {c["question"] for c in out["contributions"]} == {"is_defect", "actionable", "enough_info",
                                                              "usage_question", "severity"}
    item = {"repo": "o/r", "number": 1, "url": "https://github.com/o/r/issues/1", "title": "t",
            "created_at": "2026-11-01T00:00:00Z", "updated_at": "2026-11-01T00:00:00Z",
            "first_seen_at": "2026-11-01T00:00:00Z", "severity": "low", **out}
    store.validate("queue", {"schema_version": 1, "generated_at": "2026-11-24T00:00:00Z", "repos": [], "items": [item]})


def test_fora_da_faixa_sem_acao_nao_tem_motivo():
    art = _artifact({"attention_max": 0.0, "no_action_min": 1.0})
    out = model.explain(art, answers(actionable=0.0))
    assert out["band"] == "human_review" and out["reason"] is None and out["evidence"] == []


def test_variaveis_de_texto_so_quando_pedidas():
    v = features.vector(features.SETS["jev+texto"], answers(), "How do I do this?")
    assert len(v) == len(features.SETS["jev+texto"]) and v[len(features.JEV) + features.TEXT.index("text_usage_question")] == 1
    assert len(features.vector(features.JEV, answers())) == 5


# ---------- dados

def test_partes_no_tempo():
    from baselines.data import Example
    ex = [Example("o/r", n, f"2026-0{1 + n // 30}-{1 + n % 28:02d}T00:00:00Z", "t", {}, n % 2) for n in range(100)]
    p = data.split(ex)
    assert (len(p.train), len(p.calibration), len(p.test)) == (60, 20, 20)
    assert max(e.created_at for e in p.train) <= min(e.created_at for e in p.calibration)
    assert max(e.created_at for e in p.calibration) <= min(e.created_at for e in p.test)


# ---------- linha de comando, ponta a ponta

def _repo_data(root, n=200):
    rows = []
    for i in range(1, n + 1):
        noact = i % 2 == 0
        rows.append((i, f"2026-0{1 + i // 40}-{1 + i % 28:02d}T00:00:00Z", "no_action" if noact else "action",
                     f"issue {i}", 0.2 if noact else 0.9, "2026-11-15T00:00:00Z"))
    folder = write_repo(root, rows)
    preds = [json.loads(line) for line in (folder / "predictions.jsonl").read_text().splitlines()]
    for p in preds:                                           # "actionable" acompanha o rótulo, com ruído
        p["answers"]["actionable"] = 0.15 if p["answers"]["is_defect"] < 0.5 else 0.85
    (folder / "predictions.jsonl").write_text("".join(json.dumps(p) + "\n" for p in preds))
    store.write_state(folder / "state.json", {"schema_version": 1, "repo": "o/r",
                                              "cursor_since": "2026-11-20T00:00:00Z",
                                              "last_success_at": "2026-11-20T00:00:00Z",
                                              "versions": {"model": "jev-1.14.0", "questions": "q1", "cleaning": "clean-1"}})


def test_cli_treina_grava_artefato_e_relatorio(tmp_path):
    import yaml
    _repo_data(tmp_path / "data")
    cfg = tmp_path / "repos.yaml"
    cfg.write_text(yaml.safe_dump({"schema_version": 1, "model": "jev-1.14.0",
                                   "first_run": {"open_max": 5, "closed_months": 6},
                                   "repos": [{"repo": "o/r", "closing_labels": {"duplicate": "duplicate"}}]}))
    code = main(["--data-dir", str(tmp_path / "data"), "--config", str(cfg), "--repo", "o/r",
                 "--models-dir", str(tmp_path / "models"), "--report-dir", str(tmp_path / "rel")], now=NOW)
    assert code == 0
    art = model.load(tmp_path / "models" / "o__r.json")
    assert art["metrics"]["auc"] > 0.95 and art["data"]["n_train"] == 120
    # a régua usa só a metade mais antiga da calibração; a outra metade fica para os cortes
    assert art["recalibration"]["n"] == art["data"]["n_calibration"] // 2
    assert art["recalibration"]["applied"] is False and "insuficientes" in art["recalibration"]["note"]  # 20 < 100
    store.validate("metrics", json.loads((tmp_path / "rel" / "calibrador-2026-11-24.json").read_text()))
    assert "## o/r" in (tmp_path / "rel" / "calibrador-2026-11-24.md").read_text()


def test_cli_com_poucos_dados_falha_com_mensagem(tmp_path, capsys):
    import yaml
    write_repo(tmp_path / "data", [(1, "2026-10-01T00:00:00Z", "action", "a", 0.9, "2026-11-15T00:00:00Z")])
    cfg = tmp_path / "repos.yaml"
    cfg.write_text(yaml.safe_dump({"schema_version": 1, "model": "jev-1.14.0",
                                   "first_run": {"open_max": 5, "closed_months": 6},
                                   "repos": [{"repo": "o/r", "closing_labels": {"duplicate": "duplicate"}}]}))
    assert main(["--data-dir", str(tmp_path / "data"), "--config", str(cfg), "--repo", "o/r",
                 "--models-dir", str(tmp_path / "m"), "--report-dir", str(tmp_path / "r")], now=NOW) == 1
    assert "mínimo" in capsys.readouterr().err


def test_usa_o_limite_inferior_e_nao_a_precisao_simples():
    # 23 de 25 no topo: precisão simples 92% (passaria), limite inferior de Wilson ~77% (não passa)
    y = [1] * 23 + [0] * 2 + [0] * 50
    p = [1 - i / 100 for i in range(75)]
    assert sum(y[:25]) / 25 >= 0.9 and cuts.wilson_lower(23, 25) < 0.9
    assert cuts.choose(y, p)["no_action_min"] == 1.0


def test_janela_de_6_meses_exclui_fechamentos_antigos(tmp_path):
    rows = [(1, "2025-01-01T00:00:00Z", "no_action", "antiga", 0.2, "2025-03-01T00:00:00Z"),
            (2, "2026-09-01T00:00:00Z", "action", "recente", 0.9, "2026-11-10T00:00:00Z")]
    folder = write_repo(tmp_path, rows)
    store.write_state(folder / "state.json", {"schema_version": 1, "repo": "o/r",
                                              "cursor_since": "2026-11-20T00:00:00Z",
                                              "last_success_at": "2026-11-20T00:00:00Z",
                                              "versions": {"model": "jev-1.14.0", "questions": "q1", "cleaning": "clean-1"}})
    examples, start = data.load(tmp_path, "o/r")
    assert start == "2026-05-20T00:00:00Z" and [e.number for e in examples] == [2]


def test_motivo_e_a_pergunta_ligada_a_motivo_que_mais_pesou():
    # média 0,5 e desvio 1: contribuição = coef × (valor − 0,5)
    art = {"features": features.JEV, "scaler": {"mean": [0.5] * 5, "scale": [1.0] * 5},
           "coef": [0.0, 0.0, -3.0, 2.0, 0.0], "intercept": 3.0,
           "cuts": {"attention_max": 0.0, "no_action_min": 0.5}}
    duvida = model.explain(art, answers(enough_info=0.9, usage=0.9))     # uso +0,8 · info −1,2
    falta_info = model.explain(art, answers(enough_info=0.0, usage=0.1))  # uso −0,8 · info +1,5
    assert duvida["reason"] == "usage_question" and duvida["evidence"][0]["kind"] == "usage_question"
    assert falta_info["reason"] == "needs_info" and "faltar informação" in falta_info["evidence"][0]["text"]


def test_motivo_nao_contradiz_a_resposta_do_jev():
    # peso positivo em enough_info (como no VS Code real): informação de sobra puxa P para cima,
    # mas o motivo não pode ser "falta informação"
    art = {"features": features.JEV, "scaler": {"mean": [0.5] * 5, "scale": [1.0] * 5},
           "coef": [0.0, 0.0, 3.0, 0.5, 0.0], "intercept": 3.0,
           "cuts": {"attention_max": 0.0, "no_action_min": 0.5}}
    out = model.explain(art, answers(enough_info=0.95, usage=0.7))   # info +1,35 (não sustentado) · uso +0,1
    assert out["reason"] == "usage_question"
    out = model.explain(art, answers(enough_info=0.95, usage=0.02))  # nenhum sustentado: o mais provável
    assert out["reason"] == "needs_info" and "5%" in out["evidence"][0]["text"]   # 1 − 0,95 > 0,02, com o número real



# ---------- recalibração

def _overconfident(n=4000, seed=3, shift=1.5):
    """Logits de um modelo que ordena bem, mas exagera: a verdade é sigmoid(logit − shift)."""
    rng = np.random.default_rng(seed)
    z = rng.normal(0, 2, n)
    y = (rng.random(n) < 1 / (1 + np.exp(-(z - shift)))).astype(int)
    return z, y


def test_platt_corrige_exagero_e_preserva_a_ordem():
    from sklearn.metrics import brier_score_loss, roc_auc_score
    z, y = _overconfident()
    half = len(z) // 2
    rc = model.fit_platt(z[:half], y[:half])                      # aprende numa metade
    assert rc["applied"] and rc["slope"] > 0
    art = {"features": ["x"], "scaler": {"mean": [0.0], "scale": [1.0]}, "coef": [1.0], "intercept": 0.0}
    before = np.array([model.proba(art, [v]) for v in z[half:]])
    after = np.array([model.proba({**art, "recalibration": rc}, [v]) for v in z[half:]])   # mede na outra
    assert brier_score_loss(y[half:], after) < brier_score_loss(y[half:], before)
    assert roc_auc_score(y[half:], after) == pytest.approx(roc_auc_score(y[half:], before))   # mesma ordem


def test_platt_recusa_ajuste_que_inverteria_a_ordem():
    z, y = _overconfident()
    rc = model.fit_platt(-z, y)                                   # sinal invertido: inclinação sairia negativa
    assert rc["applied"] is False and rc["slope"] == 1.0 and "inverteria" in rc["note"]


def test_platt_sem_dados_suficientes_nao_aplica():
    rc = model.fit_platt([0.1, 0.2], [0, 1])
    assert rc["applied"] is False and "insuficientes" in rc["note"]


def test_artefato_com_inclinacao_nao_positiva_e_recusado(tmp_path):
    art = _artifact()
    art["recalibration"] = {"method": "platt", "slope": 0.0, "intercept": 0.0, "n": 10, "applied": True, "note": ""}
    path = tmp_path / "x.json"
    path.write_text(json.dumps(art))
    with pytest.raises(model.ArtifactError):
        model.load(path)



def test_regua_que_nao_melhora_na_validacao_e_descartada():
    z, y = _overconfident()
    rc = model.fit_platt(z[:2000], y[:2000])
    assert model.keep_if_better(rc, z[2000:], y[2000:])["applied"] is True        # melhora: fica
    ruim = {**rc, "slope": 3.0, "intercept": 4.0}                                  # régua que estraga as probabilidades
    out = model.keep_if_better(ruim, z[2000:], y[2000:])
    assert out["applied"] is False and out["slope"] == 1.0 and "não melhorou" in out["note"]


# ---------- chamada B (in_scope)

def test_in_scope_ausente_vira_none_no_vetor():
    names = features.SETS["jev+escopo"]
    assert features.vector(names, answers())[-1] is None
    assert features.vector(names, {**answers(), "in_scope": 0.3})[-1] == 0.3


def test_treino_com_escopo_exige_a_chamada_b_em_todas(tmp_path):
    _repo_data(tmp_path / "data")
    (tmp_path / "data" / "o__r" / "scope.md").write_text("Um projeto de teste.", encoding="utf-8")
    from calibrator.train import NotEnoughData, train_repo
    with pytest.raises(NotEnoughData, match="sem chamada B"):
        train_repo(tmp_path / "data", "o/r", "jev-1.14.0", "auto", NOW)
    # sem cartão, "auto" treina só com a chamada A
    (tmp_path / "data" / "o__r" / "scope.md").unlink()
    art, _, _ = train_repo(tmp_path / "data", "o/r", "jev-1.14.0", "auto", NOW)
    assert "in_scope" not in art["features"] and "scope_card_sha256" not in art["data"]


def test_treino_com_escopo_usa_in_scope_e_grava_o_cartao(tmp_path):
    _repo_data(tmp_path / "data")
    folder = tmp_path / "data" / "o__r"
    (folder / "scope.md").write_text("Um projeto de teste.", encoding="utf-8")
    import hashlib
    sha = hashlib.sha256("Um projeto de teste.".encode()).hexdigest()
    preds = [json.loads(line) for line in (folder / "predictions.jsonl").read_text().splitlines()]
    extra = []
    for p in preds:  # chamada B gravada depois, como linha nova com o mesmo texto e versões
        q = json.loads(json.dumps(p))
        q["first_seen"] = False
        q["versions"]["scope_card_sha256"] = sha
        q["answers"]["in_scope"] = 0.2 if p["answers"]["is_defect"] < 0.5 else 0.9
        extra.append(q)
    (folder / "predictions.jsonl").write_text("".join(json.dumps(p) + "\n" for p in preds + extra))
    from calibrator.train import train_repo
    art, _, _ = train_repo(tmp_path / "data", "o/r", "jev-1.14.0", "auto", NOW)
    assert art["features"][-1] == "in_scope" and art["data"]["scope_card_sha256"] == sha
    assert art["coef"][-1] < 0  # no escopo → menos chance de fechar sem ação
