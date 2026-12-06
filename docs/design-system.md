# Sinal: o design system da fila

Sinal é o vocabulário visual do site da fila de triagem (SAD v3). Uma fila separa sinal de ruído; o design
system existe para que essa separação seja lida de relance, com o motivo sempre à vista.

- Código: [`site/assets/`](../site/assets/) (tokens, base, componentes e funções JS)
- Documentação viva: `design-system.html` no site publicado (https://cbdgm.github.io/sad-fila-triagem/design-system.html)
- Página da fila: `index.html` no site publicado (https://cbdgm.github.io/sad-fila-triagem/)

| Fila, tema escuro | Fila, tema claro | Documentação viva |
|---|---|---|
| ![Fila no tema escuro](design-system/fila-escuro.jpg) | ![Fila no tema claro](design-system/fila-claro.jpg) | ![Página do design system](design-system/design-system.jpg) |

## Princípios

1. **O motivo vem junto.** Nenhuma faixa aparece sem dizer por quê: P, motivo e evidência fazem parte do item.
2. **Cor é reforço, não código.** Faixa, severidade e frescor sempre aparecem escritos. A severidade também tem
   barras de altura crescente.
3. **Um acento, um alarme.** Cobalto é a marca e o humano no circuito ("revisão humana"). Laranja só existe para
   "atenção primeiro". O resto é tinta neutra.
4. **Incerteza visível.** Sem calibrador não há P: a régua fica tracejada e o valor vira "—", com uma frase
   dizendo por quê. Nunca inventamos confiança.
5. **Estático e leve.** HTML, CSS e módulos ES servidos pelo Pages. Sem build, sem framework, sem CDN.

## Referências

| Referência | O que levamos | O que deixamos |
|---|---|---|
| [21st.dev](https://21st.dev/) | Neutro quase preto (`#09090b`) com tinta fria, componentes no estilo shadcn, botão primário com brilho que atravessa, holofote que segue o cursor nos cartões, atalhos de teclado à vista | Fundos com shader e heróis animados, que competem com os dados |
| [Lusion](https://lusion.co/) | Um azul cobalto saturado como assinatura, branco-lavanda (`#f0f1fa`) no tema claro, botões em pílula com ponto, rótulos curtos em caixa alta, marcas de registro "+" nos cantos, painéis com raio grande | 3D em WebGL; virou o **espectro de P**, um campo de pontos que carrega dado de verdade |
| [Aura](https://www.aura.build/) | Malha fina de fundo, títulos grandes com espaçamento negativo, revelação com desfoque ao rolar, busca como barra de comando | Vidro e brilho por toda parte; o vidro fica só na barra superior |

## Tokens

Três camadas, em [`tokens.css`](../site/assets/css/tokens.css):

1. **Primitivos** (`--sinal-ink-*`, `--sinal-cobalt-*`, `--sinal-signal-*`, vermelho, âmbar, verde; escalas de tipo,
   espaço, raio e movimento). Não use direto em componente.
2. **Semânticos** (`--bg`, `--bg-raised`, `--fg`, `--fg-muted`, `--fg-subtle`, `--line`, `--accent`...). Mudam com o tema.
3. **Domínio**: o vocabulário do produto. Um componente novo usa esta camada sempre que puder.

| Token | Significado | Campo do contrato |
|---|---|---|
| `--band-attention` (laranja) | Atenção primeiro | `band: attention` |
| `--band-review` (cobalto) | Revisão humana | `band: human_review` |
| `--band-noaction` (cinza) | Provavelmente sem ação | `band: likely_no_action` |
| `--sev-critical` / `-high` / `-medium` / `-low` | Severidade do Jev | `severity` |
| `--fresh-ok` / `-warn` / `-stale` | Coleta ≤ 24 h / ≤ 36 h / > 36 h (limite da auditoria) | `repos[].last_success_at` |
| `--p-gradient` | Régua de P, do cobalto (precisa de ação) ao cinza (sem ação) | `p_no_action` |

**Temas.** Escuro é o padrão. O claro vem de `prefers-color-scheme: light` ou de `data-theme="light"` no `<html>`
(o botão da barra superior grava a escolha no navegador). Os dois blocos do tema claro precisam ser iguais; um
teste confere.

**Tipografia.** Geist (texto) e Geist Mono (números, versões, `#número`), auto-hospedadas sob SIL OFL 1.1. Títulos
fecham o espaçamento (−0,045em); rótulos em caixa alta abrem (+0,08em); números usam algarismos tabulares.

**Espaço e forma.** Passos de 4 px (`--space-1` = 4 px ... `--space-24` = 96 px). Raio `xs` 4, `sm` 6, `md` 10,
`lg` 16, `xl` 24 e `pill`. Elevação é quase só contorno: linha de 1 px por dentro e sombra curta.

**Movimento.** `--ease-out` para quase tudo; `--ease-spring` só no interruptor. Durações de 90 a 640 ms. Com
"reduzir movimento" no sistema, todas viram zero, o pulso da faixa para e o espectro aparece pronto.

## Componentes

CSS em [`components.css`](../site/assets/css/components.css). Os que dependem de dado são funções em
[`ui.js`](../site/assets/js/ui.js) que devolvem HTML; todo texto vindo do `queue.json` passa por `esc`.

| Componente | Classe / função | Uso |
|---|---|---|
| Botão | `.btn` + `--primary`, `--secondary`, `--ghost`, `--inverse`; `--sm`, `--lg`, `--icon`; `.btn__dot` | Um primário por vista. O ponto marca ação que leva para outro lugar |
| Tecla | `.kbd` | Atalhos (`/`, `Esc`) |
| Faixa | `bandTag(band)` → `.band--attention`, `--review`, `--noaction` | Sempre com o nome escrito |
| Severidade | `sevTag(severity)` → `.sev--critical` ... | 4 barras + texto |
| Motivo | `reasonTag(reason)` → `.reason` | Ícone + texto; só quando há motivo |
| Frescor | `.fresh`, `--warn`, `--stale` | Idade da coleta |
| Chip | `.chip`, `.chip--mono` | Labels do GitHub, versão do calibrador |
| Régua de P | `pMeter(p)`, `pMeter(p, { large: true })` | Compacta na linha, larga no detalhe; tracejada sem P |
| Contribuições | `contributions(item.contributions)` | Barras divergentes: à direita aumentam P, à esquerda diminuem |
| Número da fila | `.stat` + `--attention`, `--review`, `--noaction` | Também é filtro (`aria-pressed`) |
| Repositório | `.repo`, `.repo__split` | Distribuição por faixa, calibrador e frescor |
| Métrica | `.metric`, `.metric__bar` com `<b style="--ref:…">` | Valor com traço de referência (0,5 na AUC, 90% na precisão) |
| Item da fila | `<details class="issue issue--{severity}">` | Linha resume, detalhe explica; fio à esquerda para severidade alta/crítica |
| Controles | `.command`, `.segmented`, `.select`, `.toggle` | Busca, faixa, filtros |
| Superfícies | `.card`, `.spotlight`, `.marks` + `.mark--tl/tr/bl/br` | Holofote no cursor; marcas "+" nos painéis de destaque |
| Estados | `.callout` (`--warn`, `--danger`, `--signal`), `.empty`, `.skeleton` | Vazio sempre diz o que fazer em seguida |
| Espectro | `createSpectrum(canvas).draw(items)` em `spectrum.js` | Cada issue com P como ponto no eixo 0–1 |

## Escrita

- Faixas: **Atenção primeiro**, **Revisão humana**, **Provavelmente sem ação**. Nunca `attention`, "P1", "spam".
- Probabilidade: "P(sem ação) = 0,97". Nunca "97% de certeza".
- Números e datas em pt-BR: 5.688; 0,82; 06 de dez. de 2026.
- Motivos: Falta informação, Dúvida de uso, Duplicata, Fora do escopo.
- Sem dado: "—" e uma frase dizendo por quê.

## Acessibilidade

- Contraste AA nos dois temas para todo texto (o rótulo mais fraco, `--fg-subtle`, tem 5,8:1 no escuro e 5,7:1 no claro).
  `--fg-faint` é só para ícones, fios e marcas.
- Foco visível em tudo que é clicável (`--focus-ring`).
- Teclado: `/` busca, `Esc` limpa, `Enter` abre o item.
- O espectro é um `canvas` com descrição; os mesmos números estão nos contadores e na lista.

## Como mexer

```bash
# Gera a fila com os dados reais e serve o site (o publisher copia site/ para a saída)
git worktree add ../sad-fila-data data
.venv/bin/python -m publisher --data-dir ../sad-fila-data/data --out public
python3 -m http.server -d public 8000   # http://localhost:8000 e /design-system.html

.venv/bin/python -m pytest -q tests/publisher   # referências, domínio externo, vocabulário e temas
```

- Cor nova: primitivo em `tokens.css`, depois o papel semântico ou de domínio nos **três** blocos de tema.
- Componente novo: CSS em `components.css`, função em `ui.js` se depender de dado, exemplo em `design-system.html`.
- Valor novo num `enum` do `queue.schema.json`: atualize `BANDS`, `SEVERITIES`, `REASONS` ou `QUESTIONS` em `ui.js`
  (o teste `test_vocabulario_bate_com_o_contrato` falha até lá).
