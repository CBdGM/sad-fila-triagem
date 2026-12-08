"""LLM forte da Fase 1: um LLM de API, zero-shot, nas mesmas issues da amostra do LLM local.

Completa `experimentos.locais`: mesmo corte do calibrador `cal-1`, mesma amostra fixa do teste (semente 42),
mesmo pedido (PROMPT) e mesmo corte de texto. Compara, nas issues respondidas pelos LLMs, Jev +
regressão, TF-IDF + regressão, o LLM local (lido do cache de `experimentos.locais`) e os LLMs de API.

A Claude API é o padrão; a DeepSeek entra como opção em `--models` (ex.: `deepseek-chat`). Cada provedor
lê a própria chave de um .env (nunca no código): ANTHROPIC_API_KEY (Claude) e DEEPSEEK_API_KEY (DeepSeek).
Custa dinheiro: o relatório mostra os tokens e o custo estimado. Uso:

    python -m experimentos.claude --data-dir ../sad-fila-data/data --cache-dir cache-locais \\
        --env-file ../sad-fila-triagem/.env --out docs/resultados --models claude-haiku-5-5 deepseek-chat

As respostas ficam em cache (JSONL em --cache-dir): rodar de novo não paga de novo.
"""
import argparse
import json
import os
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import requests

from baselines.metrics import evaluate
from baselines.models import tfidf_lr
from calibrator import data

from .locais import (LLM_CHARS, PROMPT, REPOS, answers_matrix, calibrated, llm_sample, mean_seconds, parse_p,
                     read_cache, run_cached, table)

MODEL = "claude-haiku-5-5"
# US$ por milhão de tokens (entrada, saída). DeepSeek: entrada sem cache; conferir a tabela oficial.
PRICE = {"claude-haiku-5-5": (0.10, 0.50), "claude-sonnet-5-5": (2.0, 10.0), "claude-opus-5-5": (4.0, 20.0),
         "deepseek-chat": (0.27, 1.10), "deepseek-reasoner": (0.55, 2.19)}
# Como desligar o raciocínio estendido em cada modelo (o Opus 5.5 não permite; fica no esforço mínimo).
THINKING = {"claude-haiku-5-5": {"thinking": {"type": "disabled"}},
            "claude-sonnet-5-5": {"thinking": {"type": "between_tools"}, "output_config": {"effort": "low"}},
            "claude-opus-5-5": {"output_config": {"effort": "low"}}}
JEV_PRICE = 0.042  # US$ por milhão de tokens (preço do Jev na proposta)
DAILY_ISSUES = 225  # issues novas por dia nos 7 repositórios do job (first_seen do modo diário, 25/11 a 03/12)
SCHEMA = {"type": "object", "properties": {"p_no_action": {"type": "number"}},
          "required": ["p_no_action"], "additionalProperties": False}

# Provedores por modelo e nome de exibição. A Claude é o padrão (MODEL); a DeepSeek entra como opção.
ANTHROPIC_MODELS = {"claude-haiku-5-5", "claude-sonnet-5-5", "claude-opus-5-5"}
DEEPSEEK_MODELS = {"deepseek-chat", "deepseek-reasoner"}
DISPLAY = {"claude-haiku-5-5": "Claude Haiku 5.5", "claude-sonnet-5-5": "Claude Sonnet 5.5",
           "claude-opus-5-5": "Claude Opus 5.5", "deepseek-chat": "DeepSeek Chat (V3)",
           "deepseek-reasoner": "DeepSeek Reasoner (R1)"}
DEEPSEEK_BASE_URL = "https://api.deepseek.com"
DEEPSEEK_TIMEOUT = 300  # o reasoner raciocina antes de responder; segundos por chamada


def claude_asker(model):
    import anthropic  # import tardio: só quem roda o Claude precisa do SDK
    client = anthropic.Anthropic()  # lê ANTHROPIC_API_KEY do ambiente
    extra = THINKING.get(model, {})
    oc = {**extra.get("output_config", {}), "format": {"type": "json_schema", "schema": SCHEMA}}
    kw = {k: v for k, v in extra.items() if k != "output_config"}

    def ask(e):
        r = client.messages.create(
            model=model, max_tokens=4096, output_config=oc, **kw,
            messages=[{"role": "user", "content": PROMPT.format(repo=e.repo, text=e.text[:LLM_CHARS])}])
        text = "".join(b.text for b in r.content if b.type == "text")
        p = parse_p(text) if r.stop_reason != "refusal" else None
        return {"p_no_action": p, "raw": text[:200], "stop_reason": r.stop_reason,
                "input_tokens": r.usage.input_tokens, "output_tokens": r.usage.output_tokens}
    return ask


def asker(model):
    """Pergunta o LLM certo para `model`: Claude (padrão) ou DeepSeek."""
    if model in ANTHROPIC_MODELS:
        return claude_asker(model)
    if model in DEEPSEEK_MODELS:
        return deepseek_asker(model)
    raise ValueError(f"modelo {model!r} não suportado (use --models com {sorted(PRICE)})")


def _extract_json(text):
    """JSON devolvido pelo modelo; aceita texto com ruído ao redor (o reasoner pode explicar antes)."""
    try:
        return json.loads(text)
    except (ValueError, TypeError):
        pass
    for i, c in enumerate(text):
        if c == "{":
            for j in range(len(text), i, -1):
                if text[j - 1] == "}":
                    try:
                        return json.loads(text[i:j])
                    except ValueError:
                        break
    return None


def deepseek_asker(model, base_url=None):
    """Pergunta à DeepSeek (API compatível com OpenAI) a P(sem ação), em JSON."""
    key = os.getenv("DEEPSEEK_API_KEY")
    if not key:
        raise RuntimeError("DEEPSEEK_API_KEY não definida (coloque no .env)")
    base = (base_url or DEEPSEEK_BASE_URL).rstrip("/")
    headers = {"Authorization": f"Bearer {key}", "Content-Type": "application/json"}

    def ask(e):
        body = {"model": model,
                "messages": [{"role": "user", "content": PROMPT.format(repo=e.repo, text=e.text[:LLM_CHARS])}],
                "stream": False}
        if model == "deepseek-chat":  # o reasoner não aceita response_format nem temperature
            body["response_format"] = {"type": "json_object"}
            body["temperature"] = 0
        r = requests.post(f"{base}/chat/completions", headers=headers, json=body, timeout=DEEPSEEK_TIMEOUT)
        if r.status_code >= 400:
            raise RuntimeError(f"DeepSeek respondeu {r.status_code}: {r.text[:300]}")
        data = r.json()
        msg = data["choices"][0]["message"]
        text = (msg.get("content") or "").strip()
        doc = _extract_json(text)
        p = doc.get("p_no_action") if isinstance(doc, dict) else None
        p = float(p) if isinstance(p, (int, float)) and 0 <= p <= 1 else None
        usage = data.get("usage") or {}
        return {"p_no_action": p, "raw": text[:200], "stop_reason": data["choices"][0].get("finish_reason"),
                "input_tokens": usage.get("prompt_tokens"), "output_tokens": usage.get("completion_tokens")}
    return ask


def cost(cache, model):
    pin, pout = PRICE.get(model, (0.0, 0.0))
    tin = sum(r.get("input_tokens", 0) for r in cache.values())
    tout = sum(r.get("output_tokens", 0) for r in cache.values())
    return {"n": len(cache), "input_tokens": tin, "output_tokens": tout, "usd": (tin * pin + tout * pout) / 1e6}


def jev_usage(data_dir):
    """Tokens e latência reais de todas as chamadas ao Jev gravadas em predictions.jsonl."""
    toks, lat = [], []
    for f in sorted(Path(data_dir).glob("*/predictions.jsonl")):
        for line in f.read_text(encoding="utf-8").split("\n"):
            if line.strip():
                for c in json.loads(line).get("provenance", {}).get("calls", []):
                    toks.append(c["tokens"])
                    lat.append(c["latency_ms"] / 1000)
    return {"calls": len(toks), "tokens": float(np.mean(toks)), "seconds": float(np.median(lat)),
            "usd": float(np.mean(toks)) * JEV_PRICE / 1e6}


def local_timings(parts):
    """Tempo medido nesta máquina: treino (uma vez por repositório) e previsão por issue, no maior repositório."""
    p = max(parts.values(), key=lambda p: len(p.train))
    tr, te = p.train, p.test
    ytr = np.array([e.y for e in tr])
    t = time.perf_counter()
    s = tfidf_lr(tr, te)  # inclui a busca do C e a validação cruzada
    tfidf_total = time.perf_counter() - t
    from sklearn.feature_extraction.text import TfidfVectorizer
    from sklearn.linear_model import LogisticRegression
    from sklearn.pipeline import make_pipeline
    pipe = make_pipeline(TfidfVectorizer(ngram_range=(1, 2), min_df=3, max_df=0.9, sublinear_tf=True,
                                         max_features=100_000), LogisticRegression(max_iter=4000, solver="liblinear"))
    pipe.fit([e.text for e in tr], ytr)
    t = time.perf_counter()
    pipe.predict_proba([e.text for e in te])
    tfidf_pred = (time.perf_counter() - t) / len(te)
    jev = lambda e: e.answers  # noqa: E731
    t = time.perf_counter()
    calibrated(answers_matrix(tr, jev), ytr, answers_matrix(te, jev))
    reg_total = time.perf_counter() - t
    del s
    return {"repo": p.train[0].repo, "n_train": len(tr), "n_test": len(te), "tfidf_train_s": tfidf_total,
            "tfidf_pred_s": tfidf_pred, "regression_train_s": reg_total}


def cost_rows(jev, llms, local_s, laya_s, timings):
    """Custo e tempo por issue de cada avaliador; só valores medidos (LLMs de API: só os modelos rodados)."""
    rows = [("Jev (5 perguntas) + regressão", jev["usd"], f"{jev['seconds']:.2f} s",
             f"{jev['calls']:_} chamadas reais; {jev['tokens']:.0f} tokens por issue × US$ {JEV_PRICE}/M (proposta)")]
    for m, (c, secs) in llms.items():
        n = max(c["n"], 1)
        rows.append((DISPLAY[m], c["usd"] / n, f"{secs:.2f} s",
                     f"{n} issues reais; {c['input_tokens'] / n:.0f} + {c['output_tokens'] / n:.0f} tokens por issue"))
    rows += [("LLM local qwen2.5-coder:14b (Mac)", 0.0, f"{local_s:.2f} s", "medido; sem custo de API"),
             ("Laya (Mac)", 0.0, f"{laya_s:.2f} s", "medido; sem custo de API"),
             ("TF-IDF + regressão (Mac)", 0.0, f"{timings['tfidf_pred_s'] * 1000:.2f} ms",
              f"medido; treino {timings['tfidf_train_s']:.0f} s uma vez ({timings['n_train']:_} issues do "
              f"{timings['repo']}, com busca do C)")]
    return rows


def cost_table(rows):
    jev = rows[0][1]
    out = ["| Avaliador | US$ por issue | × Jev | US$ por mês (~225 issues/dia) | Tempo por issue | Origem |",
           "|---|---|---|---|---|---|"]
    for name, usd, t, src in rows:
        mult = f"{usd / jev:.0f}×" if usd else "—"
        nums = f" {usd:.6f} | {mult} | {usd * DAILY_ISSUES * 30:.2f} | {t} |".replace(".", ",")
        out.append(f"| {name} |{nums} {src.replace('_', '.')} |")
    return "\n".join(out)


def valid(cache, e):
    r = cache.get((e.repo, e.number))
    return r is not None and r["p_no_action"] is not None


def compare_repo(parts, n, llms):
    """Métricas na amostra, só nas issues que todos os LLMs responderam com um número válido."""
    tr, te = parts.train, parts.test
    ytr = np.array([e.y for e in tr])
    jev = lambda e: e.answers  # noqa: E731
    scores = {"Jev + regressão": calibrated(answers_matrix(tr, jev), ytr, answers_matrix(te, jev)),
              "TF-IDF + regressão": tfidf_lr(tr, te)}
    pos = {(e.repo, e.number): i for i, e in enumerate(te)}
    sample = llm_sample(te, n)
    keep = [e for e in sample if all(valid(c, e) for c in llms.values())]
    idx = [pos[(e.repo, e.number)] for e in keep]
    ys = np.array([e.y for e in keep])
    out = {m: evaluate(ys, s.test[idx], ytr, s.train_oof, s.probability) for m, s in scores.items()}
    for name, c in llms.items():
        p = np.array([c[(e.repo, e.number)]["p_no_action"] for e in keep])
        out[name] = evaluate(ys, p, np.array([]), np.array([]), True)
        out[name]["distinct_answers"] = len(set(p.tolist()))
    return {"n_train": len(tr), "n_test": len(te), "train_period": data.period(tr), "test_period": data.period(te),
            "n_sample": len(sample), "n_used": len(keep), "rows": out}


def report(results, meta):
    models = ", ".join(f"`{DISPLAY.get(m, m)}`" for m in meta["models"])
    api_names = ", ".join(DISPLAY[m] for m in meta["models"])
    lines = [f"# LLM forte: API ({meta['date']})", "",
             "Mesma amostra, mesmo pedido e mesmo corte do relatório "
             "[baselines-locais-2026-12-03.md](baselines-locais-2026-12-03.md). Gerado por `python -m experimentos.claude`.",
             "",
             f"- **LLMs de API:** {models}, zero-shot, resposta em JSON, com o mesmo pedido do "
             "LLM local." + (" O Opus 5.5 não permite desligar o raciocínio estendido; roda no esforço mínimo (`low`)."
                             if "claude-opus-5-5" in meta["models"] else ""),
             f"- **LLM local:** `{meta['local']}` (respostas do cache do relatório anterior).",
             "- As linhas usam só as issues que todos os LLMs responderam com um número válido.",
             "",
             "## Dados", "",
             "Todos os avaliadores usam as mesmas issues e o mesmo gabarito (`gab-1`), com o corte do calibrador `cal-1`: "
             "fechamentos `no_action`/`action` dos últimos 6 meses, em ordem de criação; 60% mais antigas para treino, "
             "20% mais recentes para teste (os 20% do meio não entram aqui).", "",
             "| Conjunto | " + " | ".join(results) + " | Quem usa |",
             "|---|" + "---|" * len(results) + "---|",
             "| Treino | " + " | ".join(f"{r['n_train']:_} ({r['train_period'][0]} a {r['train_period'][1]})".replace("_", ".")
                                     for r in results.values()) + " | Jev, Laya e TF-IDF aprendem com ele; os LLMs não treinam |",
             "| Teste completo | " + " | ".join(f"{r['n_test']:_} ({r['test_period'][0]} a {r['test_period'][1]})".replace("_", ".")
                                             for r in results.values()) + " | Jev, Laya e TF-IDF |",
             "| Amostra do teste (semente 42) | " + " | ".join(f"{r['n_used']} de {r['n_sample']}" for r in results.values())
             + " | **todos** (inclusive os LLMs); é a base das tabelas abaixo |", "",
             "- A amostra é a mesma lista de issues para todos; só entram as que todos os LLMs responderam com um número "
             "válido. Com até 200 issues por repositório, os intervalos de confiança são largos (veja o IC de cada AUC).",
             "- Não compare direto com relatórios anteriores: o de baselines de 24/11 usa outro corte (todo o histórico, "
             "70/30), e o do calibrador `cal-1` de 03/12 é de antes das 401 issues do backfill (teste com 1.959 / 93 / 297).",
             "",
             "## O que cada avaliador recebe", "",
             "O texto de base é o mesmo para todos: o `input_text` limpo enviado ao Jev (gravado em `predictions.jsonl`). "
             "Os três LLMs recebem exatamente o mesmo pedido e o mesmo texto; Jev, Laya e TF-IDF usam o texto de outro "
             "jeito, como a proposta prevê (o \"LLM forte\" é zero-shot, dizendo a própria confiança).", "",
             "| Avaliador | Texto | Pergunta | Aprende com o histórico do repositório? |",
             "|---|---|---|---|",
             "| Jev + regressão | inteiro | as 5 perguntas da chamada A (`q1`) | sim (regressão no treino) |",
             "| Laya + regressão | só os primeiros 512 tokens (limite do modelo) | as mesmas 5 perguntas | sim |",
             "| TF-IDF + regressão | inteiro | nenhuma (palavras e pares de palavras) | sim |",
             f"| LLM local, {api_names} | cortado em {LLM_CHARS:_} caracteres, mais o nome do repositório "
             "| o mesmo pedido: P(fechar sem ação), em JSON | não (zero-shot) |".replace("_", "."), "",
             f"- O corte de {LLM_CHARS:_} caracteres atinge menos de 0,5% das issues (56 de 12.621 no VS Code).".replace("_", "."),
             "- Diferenças de configuração entre os LLMs: o local roda com temperatura 0 e semente fixa (JSON pelo Ollama); "
             "o Claude 5.5 não aceita mudar a temperatura (fica a padrão) e responde pelo formato estruturado da API; o "
             "DeepSeek Chat responde com `response_format` JSON e temperatura 0, e o Reasoner raciocina antes de responder "
             "(sem `response_format`). Raciocínio estendido desligado no Claude (Haiku: `thinking` desligado; Sonnet: "
             "`between_tools` com esforço `low`, sem ferramentas); as respostas têm ~14 tokens.",
             "- Leitura: entre os LLMs a comparação é direta (mesma entrada). Entre o Jev e os LLMs a pergunta é diferente "
             "de propósito: o Jev responde 5 perguntas e a regressão aprende o histórico; os LLMs não têm treino.",
             "- Risco de vazamento: não dá para garantir que os modelos de API não viram essas issues (out–dez/2026) no "
             "treino; Jev + regressão e TF-IDF não têm esse risco no desenho do teste.", "",
             "## Custo e tempo de processamento", "",
             "Todos medidos: tokens e segundos reais de cada chamada, com preço de tabela. Tempos dos modelos locais "
             "medidos num Mac (Apple Silicon).", "", cost_table(meta["costs"]), "",
             f"No ritmo medido, o LLM local levaria ~{meta['local_min_day']:.0f} min por dia num Mac e não cabe no job do "
             "GitHub Actions (sem GPU). O Jev responde as 5 perguntas num pedido só.", ""]
    for repo, r in results.items():
        d = " · ".join(f"{m}: {v['distinct_answers']} valores distintos" for m, v in r["rows"].items()
                       if "distinct_answers" in v)
        lines += [f"## {repo}", "", f"{r['n_used']} de {r['n_sample']} issues da amostra. {d}.", "",
                  table(r["rows"]), ""]
    return "\n".join(lines)


def main(argv=None):
    ap = argparse.ArgumentParser(prog="python -m experimentos.claude", description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--data-dir", default="data")
    ap.add_argument("--cache-dir", required=True, help="a mesma pasta de cache de experimentos.locais")
    ap.add_argument("--env-file", default=".env", help="arquivo com ANTHROPIC_API_KEY / DEEPSEEK_API_KEY (padrão: .env)")
    ap.add_argument("--out", default="docs/resultados")
    ap.add_argument("--models", nargs="+", default=[MODEL], choices=list(PRICE),
                    help=f"modelos de API: Claude (padrão: {MODEL}) ou DeepSeek")
    ap.add_argument("--local", default="qwen2.5-coder:14b", help="LLM local a comparar (do cache)")
    ap.add_argument("--n", type=int, default=200, help="issues do teste por repositório (a mesma amostra do LLM local)")
    ap.add_argument("--limit", type=int, default=None, help="pergunta só as primeiras N issues (teste rápido)")
    args = ap.parse_args(argv)

    from dotenv import load_dotenv
    load_dotenv(args.env_file)

    cache_dir = Path(args.cache_dir)
    parts = {repo: data.split(data.load(args.data_dir, repo)[0]) for repo in REPOS}
    items = [e for p in parts.values() for e in llm_sample(p.test, args.n)][:args.limit]
    api_llms = {}
    for m in args.models:
        prefix = "claude" if m in ANTHROPIC_MODELS else "deepseek"
        api_llms[m] = run_cached(DISPLAY[m], cache_dir / f"{prefix}-{m}.jsonl", items, asker(m))
        if args.limit:
            print(DISPLAY[m], json.dumps(cost({k: api_llms[m][k] for k in ((e.repo, e.number) for e in items)}, m)),
                  file=sys.stderr)
    if args.limit:
        return 0
    local = read_cache(cache_dir / f"llm-{args.local.replace(':', '_').replace('/', '_')}.jsonl")
    compared = {"LLM local (zero-shot)": local, **{f"{DISPLAY[m]} (zero-shot)": c for m, c in api_llms.items()}}
    results = {repo: compare_repo(p, args.n, compared) for repo, p in parts.items()}
    laya = read_cache(cache_dir / "laya.jsonl")
    timings = local_timings(parts)
    jev = jev_usage(args.data_dir)
    meta = {"date": datetime.now(timezone.utc).strftime("%Y-%m-%d"), "models": args.models, "local": args.local,
            "n": args.n, "jev": jev, "timings": timings,
            "llms": {m: {**cost(c, m), "seconds": mean_seconds(c),
                         "invalid": sum(r["p_no_action"] is None for r in c.values())} for m, c in api_llms.items()},
            "local_min_day": mean_seconds(local) * DAILY_ISSUES / 60}
    meta["costs"] = cost_rows(jev, {m: (c, c["seconds"]) for m, c in meta["llms"].items()},
                              mean_seconds(local), mean_seconds(laya), timings)
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    stem = out / f"llm-forte-{meta['date']}"
    stem.with_suffix(".md").write_text(report(results, meta), encoding="utf-8")
    stem.with_suffix(".json").write_text(json.dumps({"meta": meta, "results": results}, ensure_ascii=False, indent=1),
                                         encoding="utf-8")
    for repo, r in results.items():
        print(f"{repo}: " + " · ".join(f"{m} {v['auc']:.3f}" for m, v in r["rows"].items()), file=sys.stderr)
    for m, c in meta["llms"].items():
        print(f"{DISPLAY.get(m, m)}: US$ {c['usd']:.3f}; {c['invalid']} inválidas", file=sys.stderr)
    print(f"relatório em {stem}.md", file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main())
