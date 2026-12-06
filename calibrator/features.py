"""Variáveis do calibrador: respostas do Jev (chamada A sempre; a B, in_scope, quando o repositório tem cartão de
escopo) e, por opção, sinais simples do texto."""
from baselines import features as text_signals

JEV = ["is_defect", "actionable", "enough_info", "usage_question", "severity_expected"]
TEXT = [f"text_{n}" for n in text_signals.NAMES]
SCOPE = ["in_scope"]
SETS = {"jev": JEV, "jev+escopo": JEV + SCOPE, "jev+texto": JEV + TEXT}

# Pergunta do contrato (queue.json → contributions[].question) para cada variável do Jev.
QUESTION = {"is_defect": "is_defect", "actionable": "actionable", "enough_info": "enough_info",
            "usage_question": "usage_question", "severity_expected": "severity", "in_scope": "in_scope"}


def severity_expected(answers):
    """Severidade esperada, de 0 (low) a 3 (critical): soma de nível × probabilidade."""
    return sum(i * p for i, p in enumerate(answers["severity"]["probs"]))


def vector(names, answers, text=""):
    """Valores das variáveis `names` para uma issue (respostas do Jev e texto enviado a ele). in_scope ausente
    (issue ainda sem chamada B) vira None; quem chama decide o que fazer (o treino recusa, a previsão usa a média)."""
    jev = {k: float(answers[k]) for k in JEV[:4]}
    jev["severity_expected"] = severity_expected(answers)
    jev["in_scope"] = float(answers["in_scope"]) if answers.get("in_scope") is not None else None
    sig = text_signals.signals(text or "") if any(n.startswith("text_") for n in names) else {}
    return [jev[n] if n in jev else float(sig[n[len("text_"):]]) for n in names]
