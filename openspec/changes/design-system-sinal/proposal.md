## Why

A fila é publicada todo dia no Pages, mas o `index.html` ainda é uma página provisória com dois links para os JSONs. O relatório da Integração lista "Site da fila lendo o `queue.json`" como pendência do Front. Antes de montar telas, o Front precisa de um vocabulário visual fixo para os conceitos do produto (três faixas, severidade do Jev, P(sem ação), motivo, evidência, contribuições, frescor da coleta), senão cada tela inventa o seu e a fila perde o que a torna útil: ler de relance o que pede olhar e por quê.

## What Changes

- **Design system "Sinal"** em `site/assets/`: tokens em CSS (primitivos, semânticos e de domínio, tema escuro e claro), base tipográfica e de layout, e componentes (botões, faixa, severidade, motivo, frescor, régua de P, contribuições divergentes, número da fila, repositório, métrica, item da fila, avisos, vazio, carregando). Fontes Geist e Geist Mono auto-hospedadas (SIL OFL).
- **Página da fila** (`site/index.html`): lê `queue.json` e `metrics.json`, mostra contadores por faixa (que também filtram), o espectro de P, os repositórios com frescor e calibrador, a fila com busca e filtros na URL, o detalhe de cada issue (evidência, datas, régua e contribuições) e as métricas do calibrador.
- **Documentação viva** (`site/design-system.html`): princípios, referências, cores lidas ao vivo dos tokens, tipografia, espaço, movimento e cada componente montado com as mesmas funções da fila. Guia em `docs/design-system.md`.
- **Publicação:** `python -m publisher` passa a copiar `site/` para a pasta publicada (`--site-dir`), depois da validação dos contratos e antes de gravar os JSONs. Sem a pasta, grava a página mínima de antes.
- Sem build e sem dependência nova: HTML, CSS e módulos ES; o job continua sem Node.

## Capabilities

### New Capabilities

- `site-da-fila`: o site estático que mostra a fila e as métricas, com o design system Sinal.

### Modified Capabilities

- `publicacao-da-fila`: a publicação diária passa a incluir o site estático, não só a página mínima.

## Impact

- Código: `site/` (novo), `publisher/build.py` e `publisher/__main__.py` (cópia do site), `tests/publisher/test_site.py`.
- Documentação: `docs/design-system.md`, README.
- Contratos: nenhum muda. O site só lê `queue.json` (`schema_version` 1) e `metrics.json`; um teste confere que o vocabulário do site bate com os `enum` do `queue.schema.json`.
- Tamanho publicado: ~110 KB de fontes e ~60 KB de CSS/JS a mais. O `queue.json` atual tem ~3,2 MB; a fila renderiza 50 itens por vez.
- Privacidade: nada é carregado de outro domínio (sem CDN, sem fontes do Google, sem analytics); um teste garante isso.
