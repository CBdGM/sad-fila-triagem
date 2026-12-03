"""Variáveis do calibrador: respostas do Jev (sempre) e, por opção, sinais simples do texto."""
from baselines import features as text_signals

JEV = ["is_defect", "actionable", "enough_info", "usage_question", "severity_expected"]
TEXT = [f"text_{n}" for n in text_signals.NAMES]
SETS = {"jev": JEV, "jev+texto": JEV + TEXT}

# Pergunta do contrato (queue.json → contributions[].question) para cada variável do Jev.
QUESTION = {"is_defect": "is_defect", "actionable": "actionable", "enough_info": "enough_info",
            "usage_question": "usage_question", "severity_expected": "severity"}


def severity_expected(answers):
    """Severidade esperada, de 0 (low) a 3 (critical): soma de nível × probabilidade."""
    return sum(i * p for i, p in enumerate(answers["severity"]["probs"]))


def vector(names, answers, text=""):
    """Valores das variáveis `names` para uma issue (respostas do Jev e texto enviado a ele)."""
    jev = {k: float(answers[k]) for k in JEV[:4]}
    jev["severity_expected"] = severity_expected(answers)
    sig = text_signals.signals(text or "") if any(n.startswith("text_") for n in names) else {}
    return [float(jev[n]) if n in jev else float(sig[n[len("text_"):]]) for n in names]
