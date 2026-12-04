from types import SimpleNamespace

from calibrator import features
from experimentos.locais import laya_answers, llm_sample, parse_p


def test_resposta_do_laya_no_formato_do_jev():
    raw = {"is_defect": {"type": "noul", "noul": 0.8}, "actionable": {"type": "noul", "noul": 0.6},
           "enough_info": {"type": "noul", "noul": 0.3}, "usage_question": {"type": "noul", "noul": 0.1},
           "severity": {"type": "score", "probabilities": {"0": 0.1, "1": 0.2, "2": 0.3, "3": 0.4}}}
    a = laya_answers(raw)
    assert a["is_defect"] == 0.8 and a["severity"] == {"probs": [0.1, 0.2, 0.3, 0.4]}
    assert features.vector(features.JEV, a) == [0.8, 0.6, 0.3, 0.1, 2.0]


def test_p_do_llm_so_entre_0_e_1():
    assert parse_p('{"p_no_action": 0.25}') == 0.25
    assert parse_p('{"p_no_action": 1.5}') is None
    assert parse_p("não sei") is None
    assert parse_p('{"p": 0.2}') is None


def test_amostra_fixa_e_na_ordem():
    xs = [SimpleNamespace(number=i) for i in range(50)]
    a, b = llm_sample(xs, 10), llm_sample(xs, 10)
    assert [e.number for e in a] == [e.number for e in b] == sorted(e.number for e in a) and len(a) == 10
    assert llm_sample(xs[:5], 10) == xs[:5]
