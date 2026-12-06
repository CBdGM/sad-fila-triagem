"""O site estático (design system Sinal) publicado junto com a fila.

Sem navegador: confere que a publicação copia o site, que todo arquivo local referenciado existe, que nada é
carregado de outro domínio e que o vocabulário do site bate com os valores do contrato queue.schema.json.
"""
import json
import re
from pathlib import Path

from publisher.build import SITE_DIR, write

ROOT = Path(__file__).resolve().parents[2]
NOW = "2026-11-24T09:00:00Z"
EMPTY_QUEUE = {"schema_version": 1, "generated_at": NOW, "repos": [], "items": []}
EMPTY_METRICS = {"schema_version": 1, "generated_at": NOW, "evaluations": []}
PAGES = sorted(SITE_DIR.glob("*.html"))
SCRIPTS = sorted((SITE_DIR / "assets" / "js").glob("*.js"))
STYLES = sorted((SITE_DIR / "assets" / "css").glob("*.css"))


def test_publicacao_copia_o_site(tmp_path):
    out = tmp_path / "public"
    write(out, EMPTY_QUEUE, EMPTY_METRICS)
    for rel in ("index.html", "design-system.html", "assets/css/tokens.css", "assets/js/fila.js",
                "assets/fonts/OFL.txt", "queue.json", "metrics.json"):
        assert (out / rel).is_file(), rel
    assert json.loads((out / "queue.json").read_text()) == EMPTY_QUEUE


def test_sem_pasta_do_site_grava_pagina_minima(tmp_path):
    out = tmp_path / "public"
    write(out, EMPTY_QUEUE, EMPTY_METRICS, site_dir=tmp_path / "nao-existe")
    assert "queue.json" in (out / "index.html").read_text()
    assert not (out / "assets").exists()


def _local_refs(page):
    html = page.read_text(encoding="utf-8")
    refs = re.findall(r'(?:href|src)="([^"#?]+)', html)
    return [r for r in refs if not r.startswith(("http://", "https://", "mailto:", "data:"))]


def test_referencias_locais_existem():
    assert PAGES, "site/ sem páginas"
    for page in PAGES:
        for ref in _local_refs(page):
            if ref in ("./", "queue.json", "metrics.json"):  # a raiz e os dados vêm da publicação
                continue
            assert (SITE_DIR / ref).exists(), f"{page.name}: {ref}"
    for script in SCRIPTS:
        for imp in re.findall(r'from "(\./[^"]+)"', script.read_text(encoding="utf-8")):
            assert (script.parent / imp).is_file(), f"{script.name}: {imp}"
    for css in STYLES:
        for url in re.findall(r'url\("(\.\./[^"]+)"\)', css.read_text(encoding="utf-8")):
            assert (css.parent / url).resolve().is_file(), f"{css.name}: {url}"


def test_nada_carregado_de_outro_dominio():
    """Fontes, estilos e scripts são auto-hospedados: o site não chama CDN nem rastreador."""
    for page in PAGES:
        html = page.read_text(encoding="utf-8")
        for tag in re.findall(r"<(?:script|link|img|iframe)\b[^>]*>", html):
            assert not re.search(r'(?:src|href)="https?://', tag), f"{page.name}: {tag}"
    for css in STYLES:
        assert not re.search(r"url\(\s*[\"']?https?://", css.read_text(encoding="utf-8")), css.name
        assert "@import" not in css.read_text(encoding="utf-8"), css.name


def _keys(js, const):
    body = re.search(rf"export const {const} = \{{(.*?)\n\}};", js, re.S).group(1)
    return set(re.findall(r"^\s{2}(\w+):", body, re.M))


def test_vocabulario_bate_com_o_contrato():
    schema = json.loads((ROOT / "contracts" / "queue.schema.json").read_text())
    item = schema["$defs"]["item"]["properties"]
    js = (SITE_DIR / "assets" / "js" / "ui.js").read_text(encoding="utf-8")
    assert _keys(js, "BANDS") == set(item["band"]["enum"])
    assert re.findall(r'"(\w+)"', re.search(r"BAND_ORDER = \[(.*?)\]", js).group(1)) == item["band"]["enum"]
    sev = re.search(r"export const SEVERITIES = \{(.*?)\};", js).group(1)
    assert set(re.findall(r"(\w+):", sev)) == set(item["severity"]["enum"])
    reasons = {r for r in item["reason"]["enum"] if r} | {"other"}  # other: kind da evidência
    assert _keys(js, "REASONS") == reasons
    questions = item["contributions"]["items"]["properties"]["question"]["enum"]
    assert _keys(js, "QUESTIONS") == set(questions)


def test_tokens_cobrem_os_dois_temas():
    css = (SITE_DIR / "assets" / "css" / "tokens.css").read_text(encoding="utf-8")
    dark = re.search(r":root \{(.*?)\n\}", css, re.S).group(1)
    light = re.search(r':root\[data-theme="light"\] \{(.*?)\n\}', css, re.S).group(1)
    semantic = {"--bg", "--fg", "--line", "--accent", "--band-attention", "--band-review", "--band-noaction",
                "--sev-critical", "--sev-high", "--sev-medium", "--sev-low", "--fresh-ok", "--fresh-stale"}
    for var in semantic:
        assert re.search(rf"{var}:", dark), f"tema escuro sem {var}"
        assert re.search(rf"{var}:", light), f"tema claro sem {var}"
    media = re.search(r'@media \(prefers-color-scheme: light\) \{\s*:root:not\(\[data-theme="dark"\]\) \{(.*?)\n  \}',
                      css, re.S).group(1)
    norm = lambda block: sorted(line.strip() for line in block.strip().splitlines())  # noqa: E731
    assert norm(media) == norm(light), "o tema claro automático e o forçado divergiram"
