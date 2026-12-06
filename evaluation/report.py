"""Relatório da avaliação final: consolida os cinco desenhos num `metrics.json` + Markdown."""

import json
import sys
from datetime import datetime, timezone
from pathlib import Path

from calibrator import VERSION
from calibrator.evaluate import evaluation_entry
from calibrator.model import TARGET_PRECISION
from calibrator.train import train_repo
from collector import store
from collector.collect import utc

from .cross_repo import all_pairs
from .data import REPOS
from .prospective import prospective_eval
from .robustness import robustness_eval


def _entry(design, repo, res, cut, trained_on=None):
    """Entrada `evaluation` do `metrics.schema.json` para um desenho não-temporal."""
    e = {
        "design": design,
        "repo": repo,
        "model": f"jev+{VERSION}",
        "n": res["n"],
        "auc": res["auc"],
        "precision_no_action": res["precision_no_action"],
        "recall_no_action": res["recall_no_action"],
        "coverage": res["coverage"],
        "brier": res["brier"],
        "reliability": res.get("reliability", []),
        "by_text_length": res.get("by_text_length", []),
        "calibrator": VERSION,
        "target_precision": TARGET_PRECISION,
        "cuts": {
            "attention_max": cut["attention_max"],
            "no_action_min": cut["no_action_min"],
        },
    }
    if trained_on:
        e["trained_on"] = trained_on
    return e


def measure(
    data_dir,
    config,
    calibrators_dir,
    *,
    skip_robustness=False,
    robustness_n=50,
    robustness_cache=None,
):
    """Mede os cinco desenhos. Devolve os resultados brutos para o relatório."""
    model = store.load_config(config)["model"]

    temporal = {}
    for repo in REPOS:
        art, res, _ = train_repo(data_dir, repo, model)
        temporal[repo] = evaluation_entry(
            repo, VERSION, res, art["cuts"], TARGET_PRECISION
        )

    cross_repo = []
    pairs = all_pairs(data_dir)
    for train_repo_name, test_repo_name in _pairs():
        res, cut, _ = pairs[(train_repo_name, test_repo_name)]
        cross_repo.append(
            _entry("cross_repo", test_repo_name, res, cut, trained_on=[train_repo_name])
        )

    prospective, prospective_ci, prospective_skipped = [], {}, []
    for repo in REPOS:
        res = prospective_eval(data_dir, repo, calibrators_dir)
        if "skipped" in res:
            prospective_skipped.append((repo, res["skipped"]))
            continue
        prospective.append(_entry("prospective", repo, res, res["cut"]))
        prospective_ci[repo] = {"auc_ci": res["auc_ci"], "n_frozen": res["n_frozen"]}

    robustness = []
    if not skip_robustness:
        try:
            for repo in REPOS:
                robustness.append(
                    robustness_eval(
                        data_dir,
                        repo,
                        model,
                        calibrators_dir,
                        n=robustness_n,
                        cache_path=robustness_cache,
                    )
                )
        except RuntimeError as e:
            print(f"robustez pulada: {e}", file=sys.stderr)

    return {
        "temporal": temporal,
        "cross_repo": cross_repo,
        "prospective": prospective,
        "prospective_ci": prospective_ci,
        "prospective_skipped": prospective_skipped,
        "robustness": robustness,
        "model": model,
    }


def _pairs():
    for tr in REPOS:
        for te in REPOS:
            if tr != te:
                yield tr, te


def build_doc(results):
    """Documento `metrics.json` a partir dos resultados de `measure`."""
    evaluations = (
        list(results["temporal"].values())
        + results["cross_repo"]
        + results["prospective"]
    )
    doc = {
        "schema_version": 1,
        "generated_at": utc(datetime.now(timezone.utc)),
        "evaluations": evaluations,
    }
    if results["robustness"]:
        doc["robustness"] = results["robustness"]
    return doc


def markdown(results, doc):
    """Relatório em Markdown."""
    lines = [
        f"# Avaliação final ({doc['generated_at'][:10]})",
        "",
        "Os cinco desenhos da proposta, medidos com o calibrador `cal-1` (`jev+cal-1`) sobre as 5 respostas "
        "da chamada A. AUC: 0,5 = acaso, 1,0 = perfeito. Brier: menor é melhor.",
        "",
        "## Temporal (60/20/20, por repositório)",
        "",
        '| Repositório | AUC (IC 95%) | Brier | Faixa "sem ação": precisão · recall · cobertura |',
        "|---|---|---|---|",
    ]
    for repo, e in results["temporal"].items():
        band = (
            (
                _f_pct(e["precision_no_action"])
                + " · "
                + _f_pct(e["recall_no_action"])
                + " · "
                + _f_pct(e["coverage"])
            )
            if e.get("precision_no_action") is not None
            else "vazia"
        )
        lines.append(f"| {repo} | {_f(e['auc'])} | {_f(e['brier'])} | {band} |")
    lines += [
        "",
        "## Entre repositórios (treinar em um, testar em outro)",
        "",
        '| Treino | Teste | AUC | Brier | Faixa "sem ação" |',
        "|---|---|---|---|---|",
    ]
    for r in results["cross_repo"]:
        band = (
            _f_pct(r["precision_no_action"])
            if r.get("precision_no_action") is not None
            else "vazia"
        )
        lines.append(
            f"| {r['trained_on'][0]} | {r['repo']} | {_f(r['auc'])} | {_f(r['brier'])} | {band} |"
        )
    lines += [
        "",
        "A AUC é a métrica primária (robusta à taxa-base); Brier e faixas refletem também o descasamento "
        "de taxa-base entre repositórios.",
        "",
        "## Prospectivo (previsões congeladas `daily` contra os desfechos)",
        "",
        '| Repositório | AUC (IC 95%) | Brier | Faixa "sem ação" |',
        "|---|---|---|---|",
    ]
    for repo, e in _prospective_rows(results):
        if e is None:
            lines.append(f"| {repo} | {e} | | |")
            continue
        band = (
            _f_pct(e["precision_no_action"])
            if e.get("precision_no_action") is not None
            else "vazia"
        )
        ci = results["prospective_ci"].get(repo, {}).get("auc_ci")
        ic = f" ({_f(ci[0])}–{_f(ci[1])})" if ci else ""
        lines.append(f"| {repo} | {_f(e['auc'])}{ic} | {_f(e['brier'])} | {band} |")
    for repo, note in results["prospective_skipped"]:
        lines.append(f"| {repo} | {note} | | |")
    lines += [
        "",
        "## Robustez (reescrita por LLM)",
        "",
        "| Repositório | n | Deslocamento médio | Máximo absoluto | Mudou de faixa |",
        "|---|---|---|---|---|",
    ]
    for r in results["robustness"]:
        lines.append(
            f"| {r['repo']} | {r['n']} | {_f(r['mean_shift'])} | {_f(r['max_shift'])} | "
            f"{_f_pct(r['band_changed'])} |"
        )
    if not results["robustness"]:
        lines.append("| — | — | robustez não medida | — | — |")
    lines += [
        "",
        "## Justiça (métricas por tamanho do texto)",
        "",
        "Cada avaliação temporal traz `by_text_length` (precisão/recall por faixa de palavras). Relatos "
        "curtos não devem ser punidos com precisão menor.",
        "",
    ]
    return "\n".join(lines)


def _prospective_rows(results):
    by_repo = {e["repo"]: e for e in results["prospective"]}
    return [(repo, by_repo.get(repo)) for repo in REPOS]


def _f(x):
    return "—" if x is None else f"{x:.3f}".replace(".", ",")


def _f_pct(x):
    return "—" if x is None else f"{100 * x:.0f}%"


def run(
    data_dir,
    config,
    out,
    calibrators_dir,
    *,
    skip_robustness=False,
    robustness_n=50,
    robustness_cache=None,
):
    """Mede os cinco desenhos e grava `metrics.json` + Markdown em `out`."""
    results = measure(
        data_dir,
        config,
        calibrators_dir,
        skip_robustness=skip_robustness,
        robustness_n=robustness_n,
        robustness_cache=robustness_cache,
    )
    doc = build_doc(results)
    store.validate("metrics", doc, "avaliação final")
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    stem = out / f"avaliacao-final-{doc['generated_at'][:10]}"
    stem.with_suffix(".json").write_text(
        json.dumps(doc, ensure_ascii=False, indent=1) + "\n", encoding="utf-8"
    )
    stem.with_suffix(".md").write_text(markdown(results, doc), encoding="utf-8")
    return results, doc, stem
