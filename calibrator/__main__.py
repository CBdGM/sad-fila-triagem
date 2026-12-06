"""Treina o calibrador dos repositórios principais a partir do branch data.

    python -m calibrator --data-dir ../sad-fila-data/data
    python -m calibrator --data-dir ../sad-fila-data/data --features jev+texto --repo microsoft/vscode

Grava calibrators/<owner__nome>.json (contrato calibrator.schema.json) e, em docs/resultados/,
calibrador-<data>.md (relatório) e calibrador-<data>.json (avaliações no formato do metrics.schema.json).
"""
import argparse
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

from collector import store
from collector.collect import utc

from . import VERSION
from .evaluate import evaluation_entry
from .features import SETS
from .model import TARGET_PRECISION, save
from .report import markdown
from .train import NotEnoughData, train_repo

PRINCIPAIS = ["microsoft/vscode", "microsoft/TypeScript", "godotengine/godot"]


def main(argv=None, *, now=None):
    ap = argparse.ArgumentParser(prog="python -m calibrator", description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--data-dir", required=True, help="pasta data do branch data")
    ap.add_argument("--config", default="repos.yaml")
    ap.add_argument("--repo", action="append", help="repositório (repita; padrão: os 3 principais)")
    ap.add_argument("--features", choices=sorted(SETS) + ["auto"], default="auto",
                    help="auto (padrão: jev+escopo onde há cartão de escopo, jev nos demais), jev, jev+escopo "
                         "ou jev+texto (acrescenta sinais do texto)")
    ap.add_argument("--models-dir", default="calibrators", help="onde gravar os artefatos (padrão: calibrators)")
    ap.add_argument("--report-dir", default="docs/resultados", help="onde gravar o relatório")
    args = ap.parse_args(argv)
    now = now or datetime.now(timezone.utc)
    try:
        cfg = store.load_config(args.config)
    except (OSError, store.ContractError) as e:
        print(f"ERRO: {e}", file=sys.stderr)
        return 2

    results, evals, failed = {}, [], 0
    for repo in args.repo or PRINCIPAIS:
        try:
            art, res, parts = train_repo(args.data_dir, repo, cfg["model"], args.features, now)
        except NotEnoughData as e:
            print(f"ERRO: {e}", file=sys.stderr)
            failed += 1
            continue
        save(Path(args.models_dir) / f"{repo.replace('/', '__')}.json", art)
        results[repo] = (art, res)
        evals.append(evaluation_entry(repo, VERSION, res, art["cuts"], TARGET_PRECISION))
        m = art["metrics"]
        print(f"{repo}: AUC {m['auc']:.3f} · cortes {art['cuts']} · faixas no teste {res['bands']}", file=sys.stderr)

    if evals:
        doc = {"schema_version": 1, "generated_at": utc(now), "evaluations": evals}
        store.validate("metrics", doc, "avaliações do calibrador")
        out = Path(args.report_dir)
        out.mkdir(parents=True, exist_ok=True)
        stem = out / f"calibrador-{now:%Y-%m-%d}"
        stem.with_suffix(".json").write_text(json.dumps(doc, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
        stem.with_suffix(".md").write_text(markdown(results, args.features, utc(now)), encoding="utf-8")
        print(f"artefatos em {args.models_dir}/, relatório em {stem}.md", file=sys.stderr)
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
