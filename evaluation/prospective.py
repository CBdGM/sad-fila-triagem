"""Desenho prospectivo: previsões congeladas do job diário contra os desfechos reais.

Usa a primeira previsão de cada issue (`mode: daily`, `first_seen: true`), congelada, e cruza com o
desfecho real (`outcomes.jsonl`) das issues que fecharam como `no_action`/`action`. Aplica o artefato
`cal-1` do repositório à resposta congelada, sem retreinar.
"""

from pathlib import Path

import numpy as np

from baselines.metrics import auc_ci
from calibrator import predict
from calibrator.evaluate import evaluate
from collector import store


def frozen_daily(predictions):
    """Primeira previsão (`first_seen`) de cada issue, só do modo `daily`."""
    seen, out = set(), {}
    for p in predictions:
        if p.get("mode") != "daily" or not p.get("first_seen"):
            continue
        if p["number"] in seen:
            continue
        seen.add(p["number"])
        out[p["number"]] = p
    return out


def prospective_eval(data_dir, repo, calibrators_dir="calibrators"):
    """Avalia o `cal-1` do repositório nas previsões congeladas que já fecharam. Devolve o resultado."""
    folder = store.repo_dir(data_dir, repo)
    frozen = frozen_daily(store.read_jsonl(folder / "predictions.jsonl"))
    outcomes = {}
    for o in store.read_jsonl(folder / "outcomes.jsonl"):
        outcomes[o["number"]] = o

    artifact = predict.load(Path(calibrators_dir) / f"{repo.replace('/', '__')}.json")
    ys, ps, words = [], [], []
    for number, p in frozen.items():
        o = outcomes.get(number)
        if o is None or o.get("label") not in ("no_action", "action"):
            continue
        ys.append(1 if o["label"] == "no_action" else 0)
        ps.append(
            predict.explain(artifact, p["answers"], p.get("input_text") or "")[
                "p_no_action"
            ]
        )
        words.append(len((p.get("input_text") or "").split()))

    if len(set(ys)) < 2:
        return {"skipped": f"{repo}: sem desfechos prospectivos com as duas classes"}
    res = evaluate(ys, ps, artifact["cuts"], words)
    res["cut"] = artifact["cuts"]
    lo, hi = auc_ci(np.array(ys), np.array(ps))
    res["auc_ci"] = [lo, hi]
    res["n_frozen"] = len(frozen)
    return res
