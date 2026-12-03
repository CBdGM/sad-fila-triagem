"""Conjunto de treino do calibrador: janela de tempo e partes treino/calibração/teste."""
from dataclasses import dataclass, field

from baselines.data import load_repo
from collector import store
from collector.collect import months_ago, utc

SPLIT = (0.6, 0.2)          # treino, calibração; o resto (0,2) é teste
WINDOW_MONTHS = 6


@dataclass
class Parts:
    train: list = field(default_factory=list)
    calibration: list = field(default_factory=list)
    test: list = field(default_factory=list)


def window_start(data_dir, repo, months=WINDOW_MONTHS):
    """Início da janela: `months` meses antes da última coleta bem-sucedida do repositório."""
    from datetime import datetime, timezone
    state = store.read_state(store.repo_dir(data_dir, repo) / "state.json") or {}
    last = state.get("last_success_at")
    ref = datetime.strptime(last[:19], "%Y-%m-%dT%H:%M:%S").replace(tzinfo=timezone.utc) if last \
        else datetime.now(timezone.utc)
    return utc(months_ago(ref, months))


def load(data_dir, repo, months=WINDOW_MONTHS):
    """Exemplos rotulados (no_action = 1) com fechamento dentro da janela, e o início da janela."""
    start = window_start(data_dir, repo, months)
    return [e for e in load_repo(data_dir, repo) if e.closed_at >= start], start


def split(examples, fractions=SPLIT):
    """Mais antigas (por created_at) no treino, seguintes na calibração, mais recentes no teste."""
    ordered = sorted(examples, key=lambda e: (e.created_at, e.number))
    n = len(ordered)
    a = int(round(n * fractions[0]))
    b = a + int(round(n * fractions[1]))
    return Parts(ordered[:a], ordered[a:b], ordered[b:])


def period(xs):
    return [xs[0].created_at[:10], xs[-1].created_at[:10]] if xs else None
