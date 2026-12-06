"""Linha de comando da avaliação final.

    python -m evaluation --data-dir ../sad-fila-data/data --out docs/resultados

Mede os cinco desenhos (temporal, entre repositórios, prospectivo, robustez e justiça) e grava o relatório.
A robustez chama DeepSeek + Jev (precisa de DEEPSEEK_API_KEY e TYPESAFE_API_KEY no .env); use --skip-robustness
para medir só os quatro desenhos sem rede.
"""

import argparse
import sys

from dotenv import load_dotenv

from . import report


def main(argv=None):
    ap = argparse.ArgumentParser(
        prog="python -m evaluation",
        description=__doc__,
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    ap.add_argument("--data-dir", required=True, help="pasta data do branch data")
    ap.add_argument("--config", default="repos.yaml")
    ap.add_argument("--out", default="docs/resultados")
    ap.add_argument("--calibrators-dir", default="calibrators")
    ap.add_argument(
        "--skip-robustness",
        action="store_true",
        help="mede só os quatro desenhos sem rede",
    )
    ap.add_argument(
        "--robustness-n", type=int, default=50, help="issues reescritas por repositório"
    )
    ap.add_argument(
        "--robustness-cache", default=None, help="JSONL retomável das reescritas"
    )
    ap.add_argument("--env-file", default=".env")
    args = ap.parse_args(argv)

    load_dotenv(args.env_file)
    results, _, stem = report.run(
        args.data_dir,
        args.config,
        args.out,
        args.calibrators_dir,
        skip_robustness=args.skip_robustness,
        robustness_n=args.robustness_n,
        robustness_cache=args.robustness_cache,
    )
    for repo, e in results["temporal"].items():
        print(f"temporal {repo}: AUC {e['auc']:.3f}", file=sys.stderr)
    for r in results["cross_repo"]:
        print(
            f"cross {r['trained_on'][0]} → {r['repo']}: AUC {r['auc']:.3f}",
            file=sys.stderr,
        )
    for r in results["prospective"]:
        print(f"prospectivo {r['repo']}: AUC {r['auc']:.3f}", file=sys.stderr)
    print(f"relatório em {stem}.md e {stem}.json", file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main())
