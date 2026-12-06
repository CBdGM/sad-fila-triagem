"""Execução do avaliador num repositório: seleção, texto, chamadas A e B e gravação.

Chamada B (cartão de escopo + issue) só nos repositórios com data/<repo>/scope.md. A previsão com B é uma linha
nova (versions.scope_card_sha256 faz parte da chave). Se a issue já tem a chamada A gravada para o mesmo texto e
as mesmas versões, a linha nova reaproveita essas respostas e a procedência da A, e só a B é feita. Se a B falhar,
uma issue que acabou de ter a A grava só a A (sem o cartão nas versões); a B fica para a próxima execução.
"""
from datetime import datetime, timezone

from collector import store
from collector.collect import is_open, body_hash, utc

from . import fetch, jev, scope
from .redact import redact
from .clean import CLEANING_VERSION, clean_issue
from .questions import QUESTIONS_VERSION

BATCH_SIZE = 50
MAX_STATE_CHARS = 120_000  # ~30 mil tokens (PoC: 32k por chamada, com folga), estimados como chars ÷ 4
TRAINING_LABELS = {"no_action", "action"}


def versions(model, card_sha=None):
    v = {"model": model, "questions": QUESTIONS_VERSION, "cleaning": CLEANING_VERSION}
    if card_sha:
        v["scope_card_sha256"] = card_sha
    return v


def _key(number, sha, v):
    return (number, sha, v["model"], v["questions"], v["cleaning"], v.get("scope_card_sha256"))


def _base_key(number, sha, v):
    return (number, sha, v["model"], v["questions"], v["cleaning"])


def select(issues, outcomes, mode):
    """Issues candidatas do modo, mais recentes primeiro.

    backfill: fechadas cujo desfecho mais recente é no_action ou action (as que treinam o calibrador).
    daily: abertas.
    """
    if mode == "daily":
        chosen = [i for i in issues.values() if is_open(i)]
    elif mode == "backfill":
        latest = {}
        for o in outcomes:  # outcomes.jsonl só acrescenta: a última linha da issue é a mais recente
            latest[o["number"]] = o
        chosen = [i for i in issues.values()
                  if i["state"] == "closed" and latest.get(i["number"], {}).get("label") in TRAINING_LABELS
                  and latest[i["number"]]["closed_at"] == i.get("closed_at")]
    else:
        raise ValueError(f"modo desconhecido: {mode}")
    return sorted(chosen, key=lambda i: (i["created_at"], i["number"]), reverse=True)


def pending(candidates, predictions, v):
    done = {_key(p["number"], p["body_sha256"], p["versions"]) for p in predictions}
    return [i for i in candidates if _key(i["number"], i["body_sha256"], v) not in done]


def build_row(repo, issue, text, answers, prov, mode, first_seen, v, predicted_at, calls=None):
    return {
        "schema_version": 1,
        "repo": repo,
        "number": issue["number"],
        "predicted_at": predicted_at,
        "mode": mode,
        "first_seen": first_seen,
        "body_sha256": issue["body_sha256"],
        "versions": v,
        "provenance": {"calls": calls or [prov]},
        "answers": answers,
        "input_text": redact(text)[0],  # o Jev recebeu `text`; o gravado vai sem credenciais
    }


def reusable_a(predictions):
    """{(número, hash, modelo, perguntas, limpeza): primeira previsão com as respostas da chamada A e o texto}."""
    out = {}
    for p in predictions:
        if p.get("input_text") and p["provenance"]["calls"][0]["call"] == "A":
            out.setdefault(_base_key(p["number"], p["body_sha256"], p["versions"]), p)
    return out


def evaluate_repo(gh, js, repo, model, data_dir, *, mode, max_items=None, batch_size=BATCH_SIZE,
                  now=None, emit=None, ask=jev.ask, ask_scope=scope.ask, **kw):
    """Avalia as issues pendentes. Devolve {"added", "tokens", "scope", "scope_failed", "skipped", "edited",
    "redacted", "other_model", "pending_left"}.

    Cada previsão é gravada logo depois das chamadas; uma falha no meio mantém as anteriores.
    """
    jev.check_model(model)
    folder = store.repo_dir(data_dir, repo)
    issues_path, preds_path = folder / "issues.jsonl", folder / "predictions.jsonl"
    if not issues_path.exists():
        raise FileNotFoundError(f"{issues_path} não existe; rode o coletor antes (python -m collector)")
    outcomes = store.read_jsonl(folder / "outcomes.jsonl") if mode == "backfill" else []
    if mode == "backfill" and not outcomes:
        raise FileNotFoundError(f"{folder / 'outcomes.jsonl'} vazio ou ausente; rode os desfechos antes (python -m outcomes)")
    predictions = store.read_jsonl(preds_path)
    card = scope.load_card(data_dir, repo)
    v = versions(model, card and card[1])
    v_a = versions(model)
    todo = pending(select(store.read_issues(issues_path), outcomes, mode), predictions, v)
    left_after = max(0, len(todo) - max_items) if max_items is not None else 0
    if max_items is not None:
        todo = todo[:max_items]

    base = reusable_a(predictions)
    seen = {p["number"] for p in predictions}
    res = {"added": 0, "tokens": 0, "scope": 0, "scope_failed": [], "skipped": [], "edited": [], "redacted": [],
           "other_model": set(), "pending_left": left_after}

    def write(issue, text, answers, calls, ver, keep_text=True):
        row = build_row(repo, issue, text, answers, calls[0], mode, issue["number"] not in seen, ver,
                        utc(now or datetime.now(timezone.utc)), calls=calls)
        if not keep_text:  # o texto já está na linha da chamada A reaproveitada (mesmo hash): não repete
            del row["input_text"]
        store.append_jsonl(preds_path, [row], "prediction", label=lambda r: f"previsão #{r['number']}")
        seen.add(issue["number"])
        res["added"] += 1

    for start in range(0, len(todo), batch_size):
        chunk = todo[start:start + batch_size]
        reuse = {i["number"]: base.get(_base_key(i["number"], i["body_sha256"], v_a)) for i in chunk}
        need = [i["number"] for i in chunk if reuse[i["number"]] is None]
        texts = fetch.fetch_texts(gh, repo, need, **kw) if need else {}
        for issue in chunk:
            prior = reuse[issue["number"]]
            if prior is not None:  # a chamada A já existe para este texto: só falta a B
                text, answers, calls = prior["input_text"], dict(prior["answers"]), [prior["provenance"]["calls"][0]]
            else:
                t = texts.get(issue["number"])
                if t is None:
                    res["skipped"].append(issue["number"])
                    continue
                if body_hash(t.get("title"), t.get("body")) != issue["body_sha256"]:
                    res["edited"].append(issue["number"])  # editada depois da coleta: fica para a próxima
                    continue
                text = clean_issue({"title": t.get("title") or "", "body": t.get("body") or ""})[:MAX_STATE_CHARS]
                answers, prov = ask(js, model, text)
                calls = [prov]
                res["tokens"] += prov["tokens"] or 0
                if prov["served_by"] != model:
                    res["other_model"].add(prov["served_by"])
                if redact(text)[1]:
                    res["redacted"].append(issue["number"])
            if card is None:
                write(issue, text, answers, calls, v)
                continue
            try:
                p_scope, prov_b, _ = ask_scope(js, model, repo, card[0], text)
            except jev.JevError as e:
                res["scope_failed"].append(issue["number"])
                if emit:
                    emit(f"chamada B falhou em #{issue['number']}: {str(e)[:120]}")
                if prior is None:
                    write(issue, text, answers, calls, v_a)  # guarda a A; a B fica para a próxima
                continue
            answers["in_scope"] = p_scope
            res["tokens"] += prov_b["tokens"] or 0
            res["scope"] += 1
            if prov_b["served_by"] != model:
                res["other_model"].add(prov_b["served_by"])
            write(issue, text, answers, calls + [prov_b], v, keep_text=prior is None)
        if emit:
            emit(f"previsões: {start + len(chunk)}/{len(todo)}")
    res["other_model"] = sorted(res["other_model"])
    return res
