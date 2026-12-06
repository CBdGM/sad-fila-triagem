"""Linha de comando da publicação.

    python -m publisher --data-dir dados/data --out public [--calibrators-dir calibrators] [--site-dir site]

Monta public/queue.json e public/metrics.json e copia o site estático (site/: a fila e o design system). Aplica o calibrador de cada repositório que
tiver artefato em --calibrators-dir. Se algum JSON (ou artefato) não passar no contrato, nada é gravado e o
comando sai com erro (o site anterior continua no ar).
"""
import argparse
import sys
from datetime import datetime, timezone

from calibrator.predict import ArtifactError
from collector import store
from collector.collect import utc

from .build import SITE_DIR, build, write


def main(argv=None, *, now=None):
    ap = argparse.ArgumentParser(prog="python -m publisher", description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--config", default="repos.yaml", help="arquivo de configuração (padrão: repos.yaml)")
    ap.add_argument("--data-dir", default="data", help="pasta dos dados (padrão: data)")
    ap.add_argument("--out", default="public", help="pasta de saída (padrão: public)")
    ap.add_argument("--calibrators-dir", default="calibrators",
                    help="pasta dos artefatos do calibrador (padrão: calibrators)")
    ap.add_argument("--site-dir", default=str(SITE_DIR),
                    help="pasta do site estático copiada para --out (padrão: site/ do repositório)")
    args = ap.parse_args(argv)
    try:
        cfg = store.load_config(args.config)
        queue, metrics, summary = build(cfg, args.data_dir, utc(now or datetime.now(timezone.utc)),
                                       args.calibrators_dir)
        write(args.out, queue, metrics, args.site_dir)
    except (OSError, store.ContractError, ArtifactError) as e:
        print(f"ERRO: {e}", file=sys.stderr)
        return 1
    for repo, s in summary.items():
        extra = f" ({s['open_without_prediction']} abertas ainda sem previsão do Jev)" if s["open_without_prediction"] else ""
        c = s["counts"]
        cal = (f" · {s['calibrator']}: {c['attention']} atenção, {c['human_review']} revisão humana, "
               f"{c['likely_no_action']} provavelmente sem ação") if s["calibrator"] else " · sem calibrador"
        if s["uncalibrated"]:
            cal += f" ({s['uncalibrated']} com versões do Jev diferentes das do calibrador)"
        print(f"{repo}: {s['items']} na fila{extra}{cal}", file=sys.stderr)
    print(f"publicado em {args.out}/: {len(queue['items'])} itens", file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main())
