"""Desenho de robustez: reescrever issues com um LLM (mesmo conteúdo, melhor escrita) e medir o quanto a
nota muda. O Jev pode ser enganado por texto bem escrito; este desenho mede esse deslocamento.

A reescrita usa um cliente próprio e mínimo da DeepSeek (via `requests`), desacoplado do experimento do
"LLM forte", e o texto da issue entra como dado — nunca como instrução. Depois reavalia a reescrita no Jev
(chamada A), aplica o `cal-1` e compara P(sem ação) e faixa. O cache é retomável para não repagar chamadas.
"""

import json
import os
import random
from pathlib import Path

import requests

from calibrator import VERSION, data, predict
from evaluator import jev

DEEPSEEK_BASE_URL = "https://api.deepseek.com"
REWRITE_MODEL = "deepseek-chat"
REWRITE_SYSTEM = (
    "Rewrite the GitHub issue below so it is clearer and better written, but convey exactly "
    "the same content: the same problem or request, the same facts, versions and symptoms, and "
    "no new information. Do not invent details. Reply with only the rewritten issue text."
)


def rewrite_client(model=REWRITE_MODEL, base_url=None):
    """Devolve `rewrite(texto) -> texto reescrito`, usando a API da DeepSeek."""
    key = os.getenv("DEEPSEEK_API_KEY")
    if not key:
        raise RuntimeError("DEEPSEEK_API_KEY não definida (coloque no .env)")
    base = (base_url or DEEPSEEK_BASE_URL).rstrip("/")
    headers = {"Authorization": f"Bearer {key}", "Content-Type": "application/json"}

    def rewrite(text):
        body = {
            "model": model,
            "messages": [
                {"role": "system", "content": REWRITE_SYSTEM},
                {"role": "user", "content": text},
            ],
            "stream": False,
            "temperature": 0,
            "max_tokens": 4000,
        }
        r = requests.post(
            f"{base}/chat/completions", headers=headers, json=body, timeout=300
        )
        if r.status_code >= 400:
            raise RuntimeError(f"DeepSeek respondeu {r.status_code}: {r.text[:300]}")
        return (r.json()["choices"][0]["message"].get("content") or "").strip()

    return rewrite


def _sample(xs, n, seed=42):
    if len(xs) <= n:
        return list(xs)
    keep = set(random.Random(seed).sample(range(len(xs)), n))
    return [e for i, e in enumerate(xs) if i in keep]


def read_cache(path):
    out = {}
    if path and Path(path).exists():
        for line in Path(path).read_text(encoding="utf-8").split("\n"):
            if line.strip():
                r = json.loads(line)
                out[(r["repo"], r["number"])] = r
    return out


def robustness_eval(
    data_dir,
    repo,
    jev_model,
    calibrators_dir="calibrators",
    n=50,
    cache_path=None,
    seed=42,
):
    """Reescreve uma amostra do teste, reavalia no Jev e mede o deslocamento. Devolve a entrada `robustness`."""
    artifact = predict.load(Path(calibrators_dir) / f"{repo.replace('/', '__')}.json")
    examples, _ = data.load(data_dir, repo)
    parts = data.split(examples)
    sample = _sample(parts.test, n, seed)

    s = jev.session()
    rewrite = rewrite_client()
    cache = read_cache(cache_path)
    rows = [cache[(repo, e.number)] for e in sample if (repo, e.number) in cache]
    todo = [e for e in sample if (repo, e.number) not in cache]

    for e in todo:
        rewritten = rewrite(e.text)
        new_answers, _ = jev.ask(s, jev_model, rewritten)
        exp_orig = predict.explain(artifact, e.answers, e.text)
        exp_new = predict.explain(artifact, new_answers, rewritten)
        row = {
            "repo": repo,
            "number": e.number,
            "p_orig": exp_orig["p_no_action"],
            "p_new": exp_new["p_no_action"],
            "shift": round(exp_new["p_no_action"] - exp_orig["p_no_action"], 4),
            "band_orig": exp_orig["band"],
            "band_new": exp_new["band"],
        }
        rows.append(row)
        if cache_path:
            with open(cache_path, "a", encoding="utf-8") as f:
                f.write(json.dumps(row, ensure_ascii=False) + "\n")

    shifts = [r["shift"] for r in rows]
    band_changed = sum(1 for r in rows if r["band_orig"] != r["band_new"]) / max(
        1, len(rows)
    )
    return {
        "repo": repo,
        "model": f"jev+{VERSION}",
        "n": len(rows),
        "mean_shift": round(sum(shifts) / max(1, len(shifts)), 4),
        "max_shift": round(max((abs(x) for x in shifts), default=0.0), 4),
        "band_changed": round(band_changed, 4),
        "rewriter": REWRITE_MODEL,
    }
