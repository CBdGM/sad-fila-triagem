"""Chamada B do Jev: cartão de escopo do projeto + issue → in_scope.

O cartão fica em data/<owner__nome>/scope.md no branch data (revisado e aprovado pelo grupo). Repositório sem
cartão não tem chamada B. O texto da issue entra depois do cartão; se o Jev recusar por tamanho
(max_tokens_exceeded), o texto da issue é cortado pela metade e a chamada é repetida.
"""
import hashlib
from pathlib import Path

from collector import store

from . import jev
from .questions import SCOPE_QUESTIONS

MAX_WORDS = 300
TRIES = 4


class CardError(ValueError):
    pass


def card_path(data_dir, repo):
    return store.repo_dir(data_dir, repo) / "scope.md"


def load_card(data_dir, repo):
    """(texto, sha256) do cartão aprovado, ou None se o repositório não tem cartão."""
    path = Path(card_path(data_dir, repo))
    if not path.exists():
        return None
    text = path.read_text(encoding="utf-8").strip()
    n = len(text.split())
    if n == 0 or n > MAX_WORDS:
        raise CardError(f"{path}: cartão de escopo com {n} palavras (precisa ter de 1 a {MAX_WORDS})")
    return text, hashlib.sha256(text.encode("utf-8")).hexdigest()


def state(repo, card, text):
    """Estado da chamada B: cartão de escopo + issue, num texto só."""
    return f"PROJECT SCOPE ({repo}):\n{card}\n\nISSUE:\n{text}"


def ask_fitting(ask, text, tries=TRIES):
    """Chama `ask(text)`; se o Jev recusar por tamanho, corta o texto pela metade e tenta de novo, até `tries`
    vezes. Devolve (respostas, procedência, caracteres enviados)."""
    for _ in range(tries):
        try:
            raw, prov = ask(text)
            return raw, prov, len(text)
        except jev.JevError as err:
            if "max_tokens_exceeded" not in str(err):
                raise
            text = text[:len(text) // 2]
    raise jev.JevError(f"max_tokens_exceeded mesmo com o texto cortado para {len(text)} caracteres")


def ask(s, model, repo, card, text, **kw):
    """Chamada B. Devolve (in_scope, procedência da chamada, caracteres do texto da issue enviados)."""
    raw, prov, sent = ask_fitting(
        lambda t: jev.call(s, model, state(repo, card, t), SCOPE_QUESTIONS, label="B", **kw), text)
    return jev.noul(raw, "in_scope"), prov, sent
