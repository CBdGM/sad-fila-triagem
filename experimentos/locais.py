"""Baselines locais da Fase 1: Laya e um LLM local, contra o Jev, nas mesmas issues e no mesmo gabarito.

Não grava em predictions.jsonl nem muda o job. Precisa do pacote `laya==0.4.12` (com o modelo
`convaiinnovations/laya` baixado do Hugging Face) e do Ollama com o LLM escolhido. Uso:

    python -m experimentos.locais --data-dir ../sad-fila-data/data --cache-dir cache-locais --out docs/resultados

Desenho (o mesmo do calibrador `cal-1`, calibrator/data.py):
- Só fechamentos `no_action`/`action` dos últimos 6 meses; partes no tempo 60/20/20; treino nos 60% mais
  antigos, teste nos 20% mais recentes (a parte do meio não é usada aqui).
- Laya: as mesmas 5 perguntas da chamada A (`q1`), no mesmo texto enviado ao Jev; a mesma regressão
  logística sobre as 5 respostas. Assim, Jev e Laya só diferem no avaliador. O Laya lê só os primeiros
  512 tokens (limite do modelo).
- LLM local: zero-shot, sem treino, devolvendo a própria P(sem ação) (como a proposta define o "LLM forte").
  É lento, então roda numa amostra fixa do teste (semente 42).
- TF-IDF + regressão no mesmo treino, como régua.
Métricas dos baselines: AUC com IC de 95% (bootstrap), precisão média, Brier e a faixa de 90% de precisão
com o corte escolhido no treino.

As respostas ficam em cache (JSONL por modelo em --cache-dir): rodar de novo retoma de onde parou.
"""
import argparse
import json
import random
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import requests
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

from baselines.metrics import evaluate
from baselines.models import Scores, _proba, tfidf_lr
from calibrator import data, features
from evaluator.questions import QUESTIONS

REPOS = ["microsoft/vscode", "microsoft/TypeScript", "godotengine/godot"]
LAYA_ID = "convaiinnovations/laya"
OLLAMA = "http://localhost:11434"
LLM_CHARS = 12_000  # ~3 mil tokens: cabe com folga no contexto de 8.192 pedido ao Ollama
SEED = 42

PROMPT = """You are helping triage GitHub issues of the repository {repo}.
Estimate the probability that the maintainers will close this issue WITHOUT ACTION: closed as not planned, \
duplicate, invalid, won't fix, needs more info, or a usage question, with no merged pull request fixing it. \
The alternative is that it gets fixed or implemented by a merged pull request.
Answer only with a JSON object: {{"p_no_action": <number between 0 and 1>}}.

ISSUE:
{text}"""


# ------------------------------------------------------------------------------------------------ cache

def read_cache(path):
    out = {}
    if path.exists():
        for line in path.read_text(encoding="utf-8").split("\n"):
            if line.strip():
                r = json.loads(line)
                out[(r["repo"], r["number"])] = r
    return out


def run_cached(name, path, items, ask):
    """Pergunta `ask(e)` para cada issue ainda fora do cache e grava uma linha por resposta."""
    cache = read_cache(path)
    todo = [e for e in items if (e.repo, e.number) not in cache]
    print(f"{name}: {len(cache)} em cache, {len(todo)} a perguntar", file=sys.stderr, flush=True)
    path.parent.mkdir(parents=True, exist_ok=True)
    t0 = time.time()
    with open(path, "a", encoding="utf-8") as f:
        for i, e in enumerate(todo, 1):
            t = time.time()
            r = {"repo": e.repo, "number": e.number, **ask(e), "seconds": round(time.time() - t, 3)}
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
            f.flush()
            cache[(e.repo, e.number)] = r
            if i % 100 == 0 or i == len(todo):
                rate = (time.time() - t0) / i
                print(f"{name}: {i}/{len(todo)} ({rate:.2f}s por issue, faltam ~{rate * (len(todo) - i) / 60:.0f} min)",
                      file=sys.stderr, flush=True)
    return cache


# ------------------------------------------------------------------------------------------------ Laya

def laya_answers(raw):
    """Resposta do Laya no formato das respostas do Jev em predictions.jsonl (para reaproveitar features)."""
    out = {}
    for qid, q in QUESTIONS.items():
        a = raw[qid]
        if q["type"] == "noul":
            out[qid] = float(a["noul"])
        else:
            probs = [float(a["probabilities"][str(i)]) for i in range(len(q["criteria"]))]
            out[qid] = {"probs": probs}
    return out


def laya_asker():
    import laya  # import tardio: só quem roda o Laya precisa do torch
    agent = laya.load(LAYA_ID)
    rev = (getattr(agent, "revision", None) or "?")[:12]
    served = f"{agent.model_id}@{rev}"
    print(f"laya: {served} em {agent.device}", file=sys.stderr, flush=True)
    return served, lambda e: {"answers": laya_answers(agent.predict(e.text, QUESTIONS)["answers"])}


# ------------------------------------------------------------------------------------------------ LLM local

def parse_p(text):
    """P(sem ação) do JSON do LLM, ou None se a resposta não for um número entre 0 e 1."""
    try:
        p = float(json.loads(text)["p_no_action"])
    except (ValueError, TypeError, KeyError, json.JSONDecodeError):
        return None
    return p if 0 <= p <= 1 else None


def llm_asker(model):
    def ask(e):
        r = requests.post(f"{OLLAMA}/api/generate", timeout=900, json={
            "model": model, "prompt": PROMPT.format(repo=e.repo, text=e.text[:LLM_CHARS]), "format": "json",
            "stream": False, "think": False, "options": {"temperature": 0, "num_ctx": 8192, "seed": SEED}})
        r.raise_for_status()
        body = r.json()
        return {"p_no_action": parse_p(body.get("response", "")), "raw": body.get("response", "")[:200],
                "prompt_tokens": body.get("prompt_eval_count")}
    return ask


def llm_sample(test, n, seed=SEED):
    """Amostra fixa do teste (todas, se couberem), na ordem original."""
    if len(test) <= n:
        return list(test)
    keep = set(random.Random(seed).sample(range(len(test)), n))
    return [e for i, e in enumerate(test) if i in keep]


# ------------------------------------------------------------------------------------------------ comparação

def answers_matrix(xs, get):
    return np.array([features.vector(features.JEV, get(e)) for e in xs], dtype=float)


def calibrated(Xtr, ytr, Xte):
    return _proba(make_pipeline(StandardScaler(), LogisticRegression(max_iter=5000)), Xtr, ytr, Xte)


def compare_repo(parts, laya, llm):
    tr, te = parts.train, parts.test
    ytr, yte = np.array([e.y for e in tr]), np.array([e.y for e in te])
    jev = lambda e: e.answers  # noqa: E731
    lay = lambda e: laya[(e.repo, e.number)]["answers"]  # noqa: E731
    scores = {"Jev + regressão": calibrated(answers_matrix(tr, jev), ytr, answers_matrix(te, jev)),
              "Laya + regressão": calibrated(answers_matrix(tr, lay), ytr, answers_matrix(te, lay)),
              "TF-IDF + regressão": tfidf_lr(tr, te)}
    full = {m: evaluate(yte, s.test, ytr, s.train_oof, s.probability) for m, s in scores.items()}

    # Amostra do LLM: os mesmos modelos restritos às issues que o LLM respondeu com um número válido.
    idx = [i for i, e in enumerate(te) if (e.repo, e.number) in llm and llm[(e.repo, e.number)]["p_no_action"] is not None]
    asked = sum((e.repo, e.number) in llm for e in te)
    sample = {}
    if idx:
        ys = yte[idx]
        for m, s in scores.items():
            sample[m] = evaluate(ys, s.test[idx], ytr, s.train_oof, s.probability)
        p = np.array([llm[(te[i].repo, te[i].number)]["p_no_action"] for i in idx])
        sample["LLM local (zero-shot)"] = evaluate(ys, p, np.array([]), np.array([]), True)
    return {"n_train": len(tr), "n_test": len(te), "train_period": data.period(tr), "test_period": data.period(te),
            "full": full, "sample": sample, "llm_asked": asked, "llm_invalid": asked - len(idx)}


# ------------------------------------------------------------------------------------------------ relatório

def _f(x, pct=False):
    if x is None:
        return "—"
    return f"{100 * x:.0f}%" if pct else f"{x:.3f}".replace(".", ",")


def table(rows):
    out = ["| Modelo | AUC (IC 95%) | Precisão média | Brier | Faixa 90%: precisão · recall · cobertura |",
           "|---|---|---|---|---|"]
    for m, r in rows.items():
        band = (f"{_f(r['precision_no_action'], True)} · {_f(r['recall_no_action'], True)} · {_f(r['coverage'], True)}"
                if r["coverage"] is not None else "sem corte no treino")
        out.append(f"| {m} | {_f(r['auc'])} ({_f(r['auc_ci'][0])}–{_f(r['auc_ci'][1])}) | "
                   f"{_f(r['average_precision'])} | {_f(r['brier'])} | {band} |")
    return "\n".join(out)


def report(results, meta):
    lines = [f"# Baselines locais: Laya e LLM local ({meta['date']})", "",
             "Mesmo gabarito (`gab-1`), mesmas issues e mesmo corte do calibrador `cal-1` (últimos 6 meses, 60% mais "
             "antigas para treino, 20% mais recentes para teste). Gerado por `python -m experimentos.locais`.", "",
             f"- **Laya:** `{meta['laya']}`, as mesmas 5 perguntas da chamada A (`q1`) e a mesma regressão logística "
             "do Jev. Lê só os primeiros 512 tokens de cada issue.",
             f"- **LLM local:** `{meta['llm']}` no Ollama, zero-shot (sem treino), temperatura 0, devolvendo a própria "
             f"P(sem ação). Texto cortado em {LLM_CHARS:,} caracteres. Amostra fixa de até {meta['llm_n']} issues do "
             "teste por repositório (semente 42).".replace(",", "."),
             "- **TF-IDF + regressão:** régua, treinada no mesmo treino.",
             "- AUC: 0,5 = acaso, 1,0 = perfeito. Brier: menor é melhor. A faixa de 90% usa o corte escolhido no treino "
             "(o LLM não tem treino, então não tem faixa).", ""]
    for repo, r in results.items():
        lines += [f"## {repo}", "",
                  f"Treino: {r['n_train']} issues ({r['train_period'][0]} a {r['train_period'][1]}). "
                  f"Teste: {r['n_test']} ({r['test_period'][0]} a {r['test_period'][1]}).", "",
                  "**Teste completo**", "", table(r["full"]), ""]
        if r["sample"]:
            n = next(iter(r["sample"].values()))["n"]
            inv = f"; {r['llm_invalid']} respostas inválidas ficaram de fora" if r["llm_invalid"] else ""
            lines += [f"**Amostra do LLM local** ({n} issues do teste{inv})", "", table(r["sample"]), ""]
    lines += ["## Tempo", "", f"- Laya: {meta['laya_s']:.2f} s por issue (5 perguntas).",
              f"- LLM local: {meta['llm_s']:.1f} s por issue.", ""]
    return "\n".join(lines)


def mean_seconds(cache):
    xs = [r["seconds"] for r in cache.values() if "seconds" in r]
    return sum(xs) / len(xs) if xs else 0.0


def main(argv=None):
    ap = argparse.ArgumentParser(prog="python -m experimentos.locais", description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--data-dir", default="data")
    ap.add_argument("--cache-dir", required=True, help="pasta dos JSONL com as respostas (retoma de onde parou)")
    ap.add_argument("--out", default="docs/resultados")
    ap.add_argument("--llm", default="qwen2.5-coder:14b", help="modelo do Ollama (padrão: qwen2.5-coder:14b)")
    ap.add_argument("--llm-n", type=int, default=300, help="issues do teste por repositório para o LLM (padrão: 300)")
    ap.add_argument("--skip-llm", action="store_true", help="só o Laya (o LLM é o passo lento)")
    args = ap.parse_args(argv)

    cache_dir = Path(args.cache_dir)
    parts = {repo: data.split(data.load(args.data_dir, repo)[0]) for repo in REPOS}

    laya_served, ask = laya_asker()
    laya = run_cached("laya", cache_dir / "laya.jsonl", [e for p in parts.values() for e in p.train + p.test], ask)
    llm_path = cache_dir / f"llm-{args.llm.replace(':', '_').replace('/', '_')}.jsonl"
    if args.skip_llm:
        llm = read_cache(llm_path)
    else:
        llm = run_cached(args.llm, llm_path, [e for p in parts.values() for e in llm_sample(p.test, args.llm_n)],
                         llm_asker(args.llm))

    results = {repo: compare_repo(p, laya, llm) for repo, p in parts.items()}
    now = datetime.now(timezone.utc)
    meta = {"date": now.strftime("%Y-%m-%d"), "laya": laya_served, "llm": args.llm, "llm_n": args.llm_n,
            "laya_s": mean_seconds(laya), "llm_s": mean_seconds(llm)}
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    stem = out / f"baselines-locais-{meta['date']}"
    stem.with_suffix(".md").write_text(report(results, meta), encoding="utf-8")
    stem.with_suffix(".json").write_text(json.dumps({"meta": meta, "results": results}, ensure_ascii=False, indent=1),
                                         encoding="utf-8")
    for repo, r in results.items():
        row = " · ".join(f"{m} {v['auc']:.3f}" for m, v in {**r["full"], **r["sample"]}.items())
        print(f"{repo}: {row}", file=sys.stderr)
    print(f"relatório em {stem}.md", file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main())
