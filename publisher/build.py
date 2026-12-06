"""Montagem da fila e das métricas.

Com artefato do calibrador (`calibrators/<owner__nome>.json`), cada aberta recebe P(sem ação), faixa, motivo,
contribuições e evidência. Sem artefato, ou com previsão do Jev feita com versões diferentes das do artefato,
o item vai para human_review sem P. Só biblioteca padrão: roda no job, sem numpy nem scikit-learn.
"""
import json
import shutil
from pathlib import Path

from calibrator import predict
from collector import store
from collector.collect import is_open

SEVERITY_ORDER = ["critical", "high", "medium", "low"]
# O site estático (design system Sinal): copiado como está para a pasta publicada, ao lado dos JSONs.
SITE_DIR = Path(__file__).resolve().parent.parent / "site"
# Página mínima, só para quando não há pasta do site (ex.: testes ou um checkout parcial).
INDEX_HTML = """<!doctype html>
<html lang="pt-BR"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Fila de triagem</title></head>
<body style="font-family:system-ui,sans-serif;max-width:40rem;margin:2rem auto;padding:0 1rem">
<h1>Fila de triagem (SAD v3)</h1>
<p>O site da fila ainda está em construção. Os dados são atualizados todo dia pelo job:</p>
<ul><li><a href="queue.json">queue.json</a>: a fila</li><li><a href="metrics.json">metrics.json</a>: as métricas</li></ul>
<p>Gerado em {generated_at}.</p>
</body></html>
"""


def latest_predictions(predictions):
    """{número: previsão mais recente} (predicted_at maior; empate, a última do arquivo)."""
    out = {}
    for p in predictions:
        cur = out.get(p["number"])
        if cur is None or p["predicted_at"] >= cur["predicted_at"]:
            out[p["number"]] = p
    return out


def load_calibrator(calibrators_dir, repo):
    """Artefato do repositório, validado pelo contrato, ou None se não existe. Artefato inválido é erro
    (ArtifactError): é código versionado, não dado do dia, e publicar sem ele esconderia o problema."""
    if calibrators_dir is None:
        return None
    path = Path(calibrators_dir) / f"{repo.replace('/', '__')}.json"
    return predict.load(path) if path.exists() else None


def compatible(artifact, prediction):
    """A previsão foi feita com o mesmo modelo, perguntas e limpeza com que o calibrador foi treinado?"""
    d, v = artifact["data"], prediction["versions"]
    return (d["model"], d["questions"], d["cleaning"]) == (v["model"], v["questions"], v["cleaning"])


def calibrated(artifact, prediction):
    """Campos do calibrador para o item, ou os de human_review sem P quando não dá para aplicar.

    in_scope respondido com outro cartão de escopo (ou ausente) não é usado: a variável entra com a média do treino."""
    if artifact is None or not compatible(artifact, prediction):
        return {"band": "human_review", "p_no_action": None, "reason": None, "evidence": []}
    answers = prediction["answers"]
    card = artifact["data"].get("scope_card_sha256")
    if "in_scope" in answers and prediction["versions"].get("scope_card_sha256") != card:
        answers = {k: v for k, v in answers.items() if k != "in_scope"}
    return predict.explain(artifact, answers, prediction.get("input_text", ""))


def build_items(repo, issues, predictions, artifact=None):
    """Itens da fila de um repositório e quantas abertas ficaram de fora por falta de previsão."""
    latest = latest_predictions(predictions)
    items, missing = [], 0
    for i in issues.values():
        if not is_open(i):
            continue
        p = latest.get(i["number"])
        if p is None:
            missing += 1
            continue
        items.append({
            "repo": repo,
            "number": i["number"],
            "url": i["url"],
            "title": i["title"],
            "labels": i.get("labels", []),
            "created_at": i["created_at"],
            "updated_at": i["updated_at"],
            "first_seen_at": i["first_seen_at"],
            "severity": p["answers"]["severity"]["level"],
            **calibrated(artifact, p),
        })
    return items, missing


BAND_ORDER = ["attention", "human_review", "likely_no_action"]


def sort_key(it):
    """attention: severidade e data; human_review: menor P primeiro (mais chance de precisar de ação), sem P
    no fim; likely_no_action: maior P primeiro. Desempate estável por severidade, data, repo e número."""
    p = it["p_no_action"]
    if it["band"] == "human_review":
        first = (p is None, p if p is not None else 0.0)
    elif it["band"] == "likely_no_action":
        first = (False, -p)
    else:
        first = (False, 0.0)
    return (BAND_ORDER.index(it["band"]), *first, SEVERITY_ORDER.index(it["severity"]), it["created_at"],
            it["repo"], it["number"])


def sort_items(items):
    return sorted(items, key=sort_key)


def evaluation(artifact):
    """Avaliação publicada no metrics.json, tirada do artefato (teste temporal do treino do calibrador)."""
    m = artifact["metrics"]
    return {"design": "temporal", "repo": artifact["repo"], "model": f"jev+{artifact['version']}",
            "n": artifact["data"]["n_test"], "auc": m["auc"], "precision_no_action": m["precision_no_action"],
            "recall_no_action": m["recall_no_action"], "coverage": m["coverage"], "brier": m["brier"]}


def build(cfg, data_dir, generated_at, calibrators_dir=None):
    """Devolve (queue, metrics, resumo por repositório)."""
    repos, items, summary, evaluations = [], [], {}, []
    for r in cfg["repos"]:
        if not r.get("enabled", True):
            continue
        repo = r["repo"]
        folder = store.repo_dir(data_dir, repo)
        state = store.read_state(folder / "state.json") or {}
        art = load_calibrator(calibrators_dir, repo)
        its, missing = build_items(repo, store.read_issues(folder / "issues.jsonl"),
                                   store.read_jsonl(folder / "predictions.jsonl"), art)
        items += its
        counts = {b: sum(it["band"] == b for it in its) for b in BAND_ORDER}
        summary[repo] = {"items": len(its), "open_without_prediction": missing, "counts": counts,
                         "calibrator": art and art["version"],
                         "uncalibrated": sum(it["p_no_action"] is None for it in its) if art else 0}
        if art:
            evaluations.append(evaluation(art))
        repos.append({
            "repo": repo,
            "last_success_at": state.get("last_success_at"),
            "model": cfg["model"],
            "calibrator": art and art["version"],
            "counts": counts,
        })
    queue = {"schema_version": 1, "generated_at": generated_at, "repos": repos, "items": sort_items(items)}
    metrics = {"schema_version": 1, "generated_at": generated_at, "evaluations": evaluations}
    return queue, metrics, summary


def write(out_dir, queue, metrics, site_dir=SITE_DIR):
    """Valida os dois e só então grava; fora do contrato, nada é gravado (ContractError).

    Copia o site estático de `site_dir` (index.html, design-system.html e assets/) para a pasta de saída; sem a
    pasta, grava a página mínima. Os JSONs são gravados depois, então o site nunca sobrescreve os dados."""
    store.validate("queue", queue, "queue.json")
    store.validate("metrics", metrics, "metrics.json")
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    site = Path(site_dir) if site_dir is not None else None
    if site is not None and (site / "index.html").is_file():
        shutil.copytree(site, out, dirs_exist_ok=True)
    else:
        (out / "index.html").write_text(INDEX_HTML.format(generated_at=queue["generated_at"]), encoding="utf-8")
    compact = {"ensure_ascii": False, "separators": (",", ":")}  # ~30% menor; o Front formata se quiser
    (out / "queue.json").write_text(json.dumps(queue, **compact) + "\n", encoding="utf-8")
    (out / "metrics.json").write_text(json.dumps(metrics, **compact) + "\n", encoding="utf-8")
