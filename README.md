# sad-fila-triagem

SAD v3: fila priorizada de triagem de issues com o Jev. Projeto da disciplina IF1006
(Transformação Digital com IA, CIn-UFPE).

Um job diário lê as issues de repositórios públicos do GitHub (só leitura), o Jev responde
perguntas fechadas sobre cada uma, um calibrador treinado no histórico estima a chance de a issue
ser fechada sem ação e um site estático mostra a fila em três faixas: atenção primeiro, revisão
humana e provavelmente sem ação, sempre com o motivo.

A PoC que deu origem a este projeto está em
[CBdGM/sad-poc-decisao](https://github.com/CBdGM/sad-poc-decisao) (branch `app-triagem`).

## Estrutura

```
repos.yaml      repositórios observados, labels de fechamento e bots de inatividade
collector/      coletor incremental de issues (python -m collector)
outcomes/       desfechos das issues fechadas, o gabarito (python -m outcomes)
evaluator/      chamadas A e B do Jev sobre as issues (python -m evaluator)
publisher/      monta queue.json e metrics.json para o site (python -m publisher)
audit/          auditoria diária do branch data (python -m audit)
baselines/      baselines da Fase 1: heurística e TF-IDF contra o Jev (python -m baselines)
calibrator/     calibrador: P(sem ação), faixa e motivo (python -m calibrator)
calibrators/    modelos treinados do calibrador, um JSON por repositório
experimentos/   comparações da Fase 1 e o escopo: q2, configs, locais (Laya, qwen), claude, escopo
evaluation/     avaliação final: os cinco desenhos de teste (python -m evaluation)
docs/resultados/ relatórios de cada passo e o histórico de resultados (antes → depois)
site/           site estático da fila e o design system Sinal (copiado pela publicação)
contracts/      formato de cada arquivo trocado entre as equipes (JSON Schema + exemplos)
openspec/       requisitos e mudanças no formato do OpenSpec
  specs/        o sistema como está (fonte da verdade)
  changes/      mudanças em andamento, uma pasta por mudança
tests/          testes (sem rede)
```

Os cartões de escopo de cada repositório (chamada B) ficam no branch `data`, em
`data/<owner__nome>/scope.md`; com eles, o job faz também a chamada B (veja "Avaliador (Jev)").

## Onde estão os resultados

| O quê | Onde |
|---|---|
| A fila do dia | o [site](https://cbdgm.github.io/sad-fila-triagem/), com os dados em [`queue.json`](https://cbdgm.github.io/sad-fila-triagem/queue.json) e as métricas de cada calibrador em [`metrics.json`](https://cbdgm.github.io/sad-fila-triagem/metrics.json) |
| O histórico de resultados | [`docs/resultados/historico.md`](docs/resultados/historico.md): uma linha por passo (data, PR e o antes → depois nos três repositórios principais) e, embaixo, uma seção curta com as escolhas de cada passo, inclusive as feitas depois de olhar o teste |
| O relatório de cada passo | [`docs/resultados/`](docs/resultados/), com um índice em [`docs/resultados/README.md`](docs/resultados/README.md) (a pergunta e o resultado principal de cada relatório). Cada relatório tem um `.md` (tabelas e notas) e, na maioria, um `.json` no formato de [`contracts/metrics.schema.json`](contracts/metrics.schema.json) |
| Os calibradores em uso na fila | [`calibrators/`](calibrators/), um JSON por repositório: pesos, cortes das faixas, período de treino e as métricas do teste |
| Os dados brutos | o branch [`data`](../../tree/data): `data/<owner__nome>/issues.jsonl`, `outcomes.jsonl` (o gabarito), `predictions.jsonl` (as respostas do Jev), `state.json` e `scope.md`. Cada execução do job que muda algo vira um commit, então dá para voltar aos dados de qualquer dia |
| As respostas dos LLMs nos experimentos | [`docs/resultados/caches/`](docs/resultados/caches/): as respostas do Laya, do qwen, do Claude e da chamada B usadas nos relatórios de 03 e 04/12, sem o texto das issues, para gerar esses relatórios de novo sem custo |
| O porquê de cada decisão | [`openspec/specs/`](openspec/specs/) (o sistema como está) e [`openspec/changes/archive/`](openspec/changes/archive/) (proposta, design e tarefas de cada mudança) |

## Como rodar os testes

Precisa de Python 3.11 (a versão do CI) e git; o passo do OpenSpec precisa de Node 22. Os testes não usam rede
nem chaves.

```bash
git clone https://github.com/CBdGM/sad-fila-triagem.git
cd sad-fila-triagem
python3.11 -m venv .venv
.venv/bin/pip install -r requirements-dev.txt
.venv/bin/python -m pytest -q                      # testes (233 em 07/12/2026)
.venv/bin/python contracts/validate.py             # os exemplos de contracts/ batem com os schemas
DO_NOT_TRACK=1 npx -y @fission-ai/openspec@2.1.1 validate --all --strict   # specs e changes bem formados
```

São os mesmos três passos do CI ([`.github/workflows/ci.yml`](.github/workflows/ci.yml)), que roda em todo PR.

## Como reproduzir os experimentos

Os experimentos leem o branch `data` e não mudam nada nele. Cada relatório foi gerado com os dados de um
commit desse branch: com o mesmo commit, saem os mesmos números; com os dados mais recentes, os números mudam
um pouco, porque o histórico cresce todo dia. Crie um worktree para cada commit que quiser usar:

```bash
git fetch origin data
git worktree add ../sad-fila-data data                     # os dados mais recentes
git worktree add --detach ../dados-d29defe d29defe         # os dados de um commit específico
```

**Cuidado com a saída.** Sem `--out`, `--models-dir` e `--report-dir`, os comandos gravam em `docs/resultados/`
e em `calibrators/`, e o calibrador sobrescreve os artefatos que a fila usa. Para comparar, grave numa pasta à parte
(nos exemplos, `../saida`).

### Sem chave e sem custo

Só precisam do branch `data` e do `requirements-dev.txt` (que inclui o scikit-learn). Conferidos em 07/12/2026
num clone limpo, com os commits da tabela. Cada comando grava numa pasta própria dentro de `../saida`, para um
não sobrescrever o outro:

| Relatório | Commit do branch `data` | Comando | Resultado da conferência |
|---|---|---|---|
| [`baselines-2026-11-24`](docs/resultados/baselines-2026-11-24.md) | `d29defe` | `.venv/bin/python -m baselines --data-dir ../dados-d29defe/data --out ../saida/b24` | JSON idêntico ao publicado, exceto `generated_at` (cerca de 4 min) |
| [`calibrador-2026-12-03`](docs/resultados/calibrador-2026-12-03.md) (`cal-1`) | `2bfdd00` | `.venv/bin/python -m calibrator --data-dir ../dados-2bfdd00/data --features jev --models-dir ../saida/cal-0312 --report-dir ../saida/cal-0312` | artefatos idênticos aos do commit `2e11839` do `main`, exceto `version` e `trained_at` (veja a nota abaixo) |
| [`calibrador-2026-12-04`](docs/resultados/calibrador-2026-12-04.md) (`cal-1`) | `ef7e3b8` | `.venv/bin/python -m calibrator --data-dir ../dados-ef7e3b8/data --features jev --models-dir ../saida/cal-0412 --report-dir ../saida/cal-0412` | artefatos idênticos aos do commit `067db84` do `main`, exceto `version` e `trained_at` |
| [`calibrador-2026-12-06`](docs/resultados/calibrador-2026-12-06.md) (`cal-2`, o da fila) | `0535f95` | `.venv/bin/python -m calibrator --data-dir ../dados-0535f95/data --models-dir ../saida/cal-0612 --report-dir ../saida/cal-0612` | artefatos idênticos aos de [`calibrators/`](calibrators/), exceto `trained_at` |
| [`avaliacao-final-2026-12-06`](docs/resultados/avaliacao-final-2026-12-06.md) (os quatro desenhos sem rede) | `e62a6ef` | `.venv/bin/python -m evaluation --data-dir ../dados-e62a6ef/data --calibrators-dir ../cal-1 --skip-robustness --out ../saida/ev` | mesmos números; a robustez fica de fora, porque usa rede e chaves |

Para a avaliação final, os calibradores são os `cal-1` da época, tirados do `main` antes do PR #41:

```bash
mkdir ../cal-1
for r in microsoft__vscode microsoft__TypeScript godotengine__godot; do
  git show 79fac8d:calibrators/$r.json > ../cal-1/$r.json
done
```

Nota: o código atual escreve `cal-2` como versão do calibrador nos artefatos e relatórios que gera, mesmo com
`--features jev` ou com os artefatos `cal-1`. Pesos, cortes e métricas não mudam; só esse rótulo.

`.venv/bin/python -m experimentos.configs --data-dir <pasta data> --out ../saida/configs` também roda sem chave
(cerca de 4 min), mas o relatório de 28/11 não registra o commit do branch `data` usado, então os números podem
não bater.

### A partir das respostas salvas (sem custo)

As respostas dos LLMs e da chamada B usadas nos relatórios de 03 e 04/12 estão em
[`docs/resultados/caches/`](docs/resultados/caches/) (sem o texto das issues; veja o README da pasta). Os
experimentos só perguntam o que falta no cache, então, com elas, saem os mesmos números sem chamar nenhuma API.
Conferidos em 07/12/2026:

| Relatório | Commit do branch `data` | Comando | Resultado da conferência |
|---|---|---|---|
| [`llm-forte-2026-12-04`](docs/resultados/llm-forte-2026-12-04.md) (Jev, TF-IDF, qwen, Claude Haiku e Sonnet) | `ef7e3b8` | `ANTHROPIC_API_KEY=sem-chamadas .venv/bin/python -m experimentos.claude --data-dir ../dados-ef7e3b8/data --cache-dir docs/resultados/caches/locais --models claude-haiku-5-5 claude-sonnet-5-5 --out ../saida/llm` | "494 em cache, 0 a perguntar" nos dois modelos; AUCs, custos e respostas idênticos; mudam só a data e os tempos medidos na hora (treino e previsão do TF-IDF e da regressão) |
| [`escopo-2026-12-04`](docs/resultados/escopo-2026-12-04.md) | `a8986ee` | `.venv/bin/python -m experimentos.escopo medir --data-dir ../dados-a8986ee/data --cache docs/resultados/caches/escopo-b1.jsonl --out ../saida/escopo` | resultados idênticos; mudam só a data e a frase sobre a origem dos cartões (opção `--cards-note`) |

O `experimentos.claude` precisa do pacote `anthropic` (`.venv/bin/pip install anthropic`) e de
`ANTHROPIC_API_KEY` definida, porque o SDK exige a variável ao iniciar. Com um valor inválido, como no comando,
nenhuma chamada paga é possível: se faltasse alguma resposta no cache, o comando falharia em vez de cobrar. Use os
valores padrão de `--n` e `--local`: outra amostra pediria respostas novas.

O relatório [`baselines-locais-2026-12-03`](docs/resultados/baselines-locais-2026-12-03.md) (Laya e qwen) também
lê esses caches (`--cache-dir docs/resultados/caches/locais --skip-llm`), mas o `experimentos.locais` carrega o
modelo do Laya antes de ler o cache, então precisa do pacote `laya==0.4.12` e do modelo `convaiinnovations/laya`
(do Hugging Face). Esse não foi conferido de novo.

### Com chave (custam dinheiro e não saem idênticos)

Estes não têm respostas salvas: rodar de novo pergunta de novo, custa e pode dar números um pouco diferentes (o
próprio Jev varia até 0,04 com o mesmo texto). As chaves vão num `.env` na raiz (já ignorado pelo git), nunca no
código.

| Experimento | Comando | Precisa de |
|---|---|---|
| Perguntas `q2` | `.venv/bin/python -m experimentos.q2 --data-dir <pasta data> --cache q2.jsonl --out ../saida/q2` | `TYPESAFE_API_KEY` |
| Robustez (avaliação final) | `.venv/bin/python -m evaluation --data-dir <pasta data> --calibrators-dir <pasta dos calibradores> --out ../saida/ev-completa` (sem `--skip-robustness`) | `DEEPSEEK_API_KEY` e `TYPESAFE_API_KEY`; mede também os outros quatro desenhos |
| Cartão de escopo: rascunho | `.venv/bin/python -m experimentos.escopo rascunho --out ../rascunhos` | `.venv/bin/pip install anthropic` e `ANTHROPIC_API_KEY`; baixa os templates e a wiki pelo GitHub. O rascunho só vale depois de revisado; os cartões aprovados já estão no branch `data` (`data/<owner__nome>/scope.md`) |
| Cartão de escopo: chamada B do zero | `.venv/bin/python -m experimentos.escopo perguntar --data-dir <pasta data> --cache nova-b1.jsonl` | `TYPESAFE_API_KEY`; usa os cartões do branch `data`. Em 04/12, 12.115 issues por cerca de US$ 0,68 |
| Laya e LLM local do zero | `.venv/bin/python -m experimentos.locais --data-dir <pasta data> --cache-dir novo-cache --out ../saida/locais` | o pacote `laya==0.4.12` (com o modelo `convaiinnovations/laya`) e o [Ollama](https://ollama.com) com `qwen2.5-coder:14b`; roda local, sem custo de API, mas o qwen levou cerca de 6 s por issue num Mac |
| Claude do zero | `.venv/bin/python -m experimentos.claude --data-dir <pasta data> --cache-dir novo-cache --models claude-haiku-5-5 claude-sonnet-5-5 --out ../saida/llm` | `.venv/bin/pip install anthropic` e `ANTHROPIC_API_KEY`; compara com as respostas do qwen na mesma `--cache-dir` (rode `experimentos.locais` antes). Em 04/12 custou US$ 0,07 (Haiku) + US$ 1,34 (Sonnet) |

O cabeçalho de cada módulo (`.venv/bin/python -m <módulo> -h`) descreve o desenho de cada experimento. Os
comandos desta última tabela foram conferidos com o `-h` de cada módulo, mas não foram rodados de novo, porque custam.

## Coletor

Baixa as issues dos repositórios habilitados em `repos.yaml` e grava, por repositório,
`data/<owner__nome>/issues.jsonl` (uma linha por issue) e `data/<owner__nome>/state.json` (cursor).

- **Primeira execução** (sem `state.json`): as `first_run.open_max` abertas mais recentes e as
  fechadas dos últimos `first_run.closed_months` meses.
- **Seguintes:** só as issues atualizadas desde o cursor (novas, editadas e fechadas). Uma fechada
  que o coletor nunca viu e que fechou antes da janela de `closed_months` é ignorada: assim, uma
  atualização em massa de issues antigas (como uma label nova aplicada pelo projeto) não traz anos
  de histórico. Abertas e issues já conhecidas sempre entram.
- Pull requests ficam de fora. Os arquivos são validados pelos contratos antes de gravar, e o
  cursor só avança se tudo der certo; rodar de novo não duplica nada.

```bash
python3 -m venv .venv && .venv/bin/pip install -r requirements-dev.txt
.venv/bin/python -m collector --repo apache/airflow             # um repositório
.venv/bin/python -m collector                                   # todos os habilitados
.venv/bin/python -m pytest -q                                   # testes
```

Durante a coleta, o andamento aparece a cada 10 páginas e no fim de cada etapa; o resumo final mostra
quantas requisições foram feitas e quantas restam no limite da hora. `--changes mudancas.json` grava
em JSON o que mudou (`new`, `edited`, `closed`), usado pelos próximos passos do job; `--changes` sem
arquivo imprime no stdout. Token: `GITHUB_TOKEN` (num `.env` ou no ambiente) ou o do `gh auth login`; sem token, o limite
do GitHub cai para 60 requisições por hora. Os dados locais ficam em `data/`, ignorada pelo git.

## Desfechos (gabarito)

Para cada issue fechada em `issues.jsonl` que ainda não tem desfecho, busca no GitHub (GraphQL, 50
issues por consulta) quem fechou, se foi bot e o PR mesclado ligado, classifica pelas regras do
gabarito (`outcomes/rules.py`, versão `gab-1`) e acrescenta a linha em
`data/<owner__nome>/outcomes.jsonl`. Grava a cada lote; rodar de novo não repete nada.

```bash
.venv/bin/python -m outcomes --repo apache/airflow   # um repositório (rode o coletor antes)
.venv/bin/python -m outcomes                         # todos os habilitados
.venv/bin/python -m outcomes --max 200               # no máximo 200 desfechos por repositório
```

O resumo final mostra quantas issues são sem ação, com ação e fora da conta, a porcentagem "sem
ação" usada no portão da Fase 0 (≥ 15%) e a porcentagem "motivo identificável" entre as sem ação
(`reason` em `duplicate`, `needs_info`, `usage_question` ou `out_of_scope`; o resto é `other`).
Para auditar o gabarito já gravado sem chamar a API: `.venv/bin/python -m outcomes --audit` (a
amostra de `other` sai com `--sample N`). As regras de `gab-1` são as da proposta:

| Ordem | Regra | Classe |
|---|---|---|
| 1 | Quem fechou está em `stale_bots`, ou a issue tem label de `stale_labels` | `excluded` (`stale_bot`) |
| 2 | `state_reason` `not_planned` ou `duplicate`, ou label de `closing_labels` | `no_action` (motivo da label) |
| 3 | Fechada com PR mesclado ligado | `action` |
| 4 | Fechada como `completed` sem PR | `excluded` (`completed_without_pr`) |

Para mudar as regras (ex.: contar bot + label de motivo como "sem ação"), crie uma versão nova em
`outcomes/rules.py`; cada desfecho guarda a versão usada.

### Resultado da Fase 0 (21/11/2026, últimos 6 meses, `gab-1`)

| Repositório | % sem ação | Papel |
|---|---|---|
| microsoft/vscode | 68,4% | principal |
| microsoft/TypeScript | 48,0% | principal |
| godotengine/godot | 38,7% | principal |
| grafana/grafana | 13,7% | secundário |
| apache/airflow | 12,7% | secundário |
| kubernetes/kubernetes | 10,1% | secundário |
| elastic/elasticsearch | 9,5% | secundário |

O portão (≥ 2 repositórios com ≥ 15%) passou. A avaliação usa os principais; os secundários seguem
na coleta. `golang/go` ficou de fora porque corrige por commit do Gerrit, não por PR, e o `gab-1` só
reconhece "com ação" por PR mesclado.

## Avaliador (Jev)

Faz a chamada A do Jev (proposta SAD v3) e acrescenta as respostas em `data/<owner__nome>/predictions.jsonl`.
Para cada issue, busca título e corpo no GitHub, confere que o hash bate com `issues.jsonl`, limpa o
texto (`evaluator/clean.py`, a camada 1 do `clean.py` da PoC, versão `clean-1`) e pergunta, numa única
chamada (`evaluator/questions.py`, versão `q1`): é defeito?, dá para agir?, há informação para
reproduzir?, é pergunta de uso? e a severidade em 4 níveis.

- `--mode backfill`: fechadas com desfecho `no_action` ou `action` (o treino do calibrador). Rode os desfechos antes.
- `--mode daily`: abertas.
- Mais recentes primeiro. Não repete issue já avaliada com o mesmo texto e as mesmas versões; a primeira
  previsão de cada issue fica marcada com `first_seen`. Grava a cada issue, então uma falha não perde o que já custou tokens.
- A versão do Jev é o `model` de `repos.yaml` (nunca `jev-latest`). Precisa de `TYPESAFE_API_KEY` no `.env`.
- Credenciais coladas no texto da issue (tokens do GitHub, Azure DevOps, AWS etc.) viram `[REDACTED]` no
  `input_text` gravado (`evaluator/redact.py`); o Jev recebe o texto original.
- **Chamada B (escopo):** nos repositórios com cartão de escopo (`data/<owner__nome>/scope.md`, até 300
  palavras, aprovado pelo grupo), cada issue também recebe a pergunta `in_scope` (perguntas `b1`) com o cartão
  antes do texto (`evaluator/scope.py`). As duas chamadas vão na mesma linha, com `versions.scope_card_sha256`.
  Issue que já tem a chamada A para o mesmo texto só recebe a B (a A é reaproveitada, com a procedência
  original). Se a B falhar, a A é gravada sozinha e a B fica para a próxima execução.

```bash
.venv/bin/python -m evaluator --mode backfill --repo microsoft/TypeScript --max 20   # comece pequeno
.venv/bin/python -m evaluator --mode daily
```

O resumo mostra quantas previsões foram feitas, os tokens gastos e quantas faltam.

## Job diário

`.github/workflows/daily.yml` roda todo dia às 06:00 (Brasília) e também à mão (aba Actions → "Job diário" →
"Run workflow"). Ele faz checkout do branch `data`, roda coletor → desfechos → Jev nas abertas
(`--mode daily`, no máximo 200 por repositório) e commita o que mudou em `data/` nesse branch.

- Idempotente: rodar de novo ou pular um dia não duplica nada; se nada mudou, não há commit.
- Se um passo falha, o que os anteriores concluíram é commitado e o job fica marcado como falho.
- O Jev precisa do secret `TYPESAFE_API_KEY` (`gh secret set TYPESAFE_API_KEY`); sem ele, o passo é pulado com aviso.
- O agendamento do Actions pode atrasar ou pular, e é desligado após 60 dias sem atividade no repositório.

O histórico fica no branch [`data`](../../tree/data). Para usar localmente:
`git worktree add ../sad-fila-data data` e `--data-dir ../sad-fila-data/data` nos comandos.

## Fila publicada (Pages)

Depois de atualizar o branch `data`, o job diário monta e publica no GitHub Pages:

- https://cbdgm.github.io/sad-fila-triagem/queue.json — a fila (`contracts/queue.schema.json`)
- https://cbdgm.github.io/sad-fila-triagem/metrics.json — as métricas (`contracts/metrics.schema.json`)
- https://cbdgm.github.io/sad-fila-triagem/ — o site da fila (`site/`), que lê os dois arquivos acima
- https://cbdgm.github.io/sad-fila-triagem/design-system.html — o design system Sinal ([`docs/design-system.md`](docs/design-system.md))

Entram as issues abertas que já têm previsão do Jev. Para os repositórios com artefato em `calibrators/`,
cada uma recebe P(sem ação), faixa, motivo, contribuições e evidência do calibrador; nos demais (e em
previsões feitas com modelo, perguntas ou limpeza diferentes das do artefato) fica em `human_review` sem P.
Ordem: "atenção primeiro" (severidade, depois data), revisão humana (menor P primeiro: mais chance de
precisar de ação) e "provavelmente sem ação" (maior P primeiro). O `metrics.json` traz uma avaliação por
repositório calibrado, tirada do artefato. A publicação só usa a biblioteca padrão (o job não instala
numpy nem scikit-learn). Os dois arquivos e os artefatos são validados antes de gravar; se algum falhar,
nada é publicado e o site anterior continua.

```bash
git worktree add ../sad-fila-data data                               # uma vez
.venv/bin/python -m publisher --data-dir ../sad-fila-data/data --out public   # --calibrators-dir calibrators
```

A publicação copia `site/` (a fila, o design system e `assets/`) para a pasta de saída depois de validar os
JSONs. Para ver o site com os dados: `python3 -m http.server -d public 8000`. O site é só HTML, CSS e módulos ES,
sem build; fontes e scripts são servidos pelo próprio site (nada de CDN).

## Auditoria diária

Entre a atualização do branch `data` e a publicação, o job roda `python -m audit`, que confere os
dados sem chamar nenhuma API:

- **Erros** (dado corrompido): linha fora do contrato, desfecho ou previsão repetidos, mais de um
  `first_seen` por issue, previsão de issue desconhecida. **Impedem a publicação**: o site fica com a fila anterior.
- **Atenções** (dado parado ou crescendo): última coleta há mais de 36 h, fechada sem desfecho,
  aberta há mais de 4 dias sem previsão do Jev, dados acima de 150 MB. A fila é publicada mesmo assim.

Qualquer achado deixa o job vermelho, e o GitHub avisa por e-mail. Saída: 0 sem achados, 1 só
atenções, 2 com erro. Os limites mudam por opção (`python -m audit -h`).

```bash
.venv/bin/python -m audit --data-dir ../sad-fila-data/data
```

## Baselines da Fase 1

`python -m baselines` compara, no mesmo gabarito e com o mesmo texto que o Jev recebeu, uma heurística
(regras fixas e com pesos aprendidos), TF-IDF + regressão logística e o sinal do Jev (bruto e com
regressão logística sobre as 5 respostas). Corte temporal por repositório (70% mais antigas para
treino), AUC com intervalo de 95%, precisão média, Brier e precisão/recall/cobertura no corte de
precisão ≥ 90% escolhido no treino. Também mede só issues de autores de fora da equipe.

```bash
.venv/bin/pip install -r requirements-dev.txt          # inclui scikit-learn
.venv/bin/python -m baselines --data-dir ../sad-fila-data/data --out docs/resultados
```

Resultados em [`docs/resultados/`](docs/resultados/) (Markdown e JSON no formato do `metrics.schema.json`).

## Calibrador

`python -m calibrator` treina, por repositório principal, a regressão logística da proposta sobre as
respostas do Jev e grava `calibrators/<owner__nome>.json` (contrato `calibrator.schema.json`). Versão `cal-2`:
as 5 respostas da chamada A e, nos repositórios com cartão de escopo, `in_scope` da chamada B (`--features auto`,
o padrão). Na fila, uma aberta ainda sem a chamada B recebe a média do treino nessa variável.

- **Sem vazamento:** só fechamentos `no_action`/`action` dos últimos 6 meses; 60% mais antigas para treino,
  20% seguintes para a recalibração e os cortes, 20% mais recentes para o teste.
- **Cortes das faixas:** "provavelmente sem ação" a partir do menor P em que o limite inferior de Wilson
  (95%) da precisão é ≥ 90%; "atenção primeiro" com a mesma regra para "com ação". Faixa sem corte possível
  fica vazia, e as issues ficam em revisão humana.
- **Recalibração (Platt):** corrige probabilidades exageradas quando a taxa de "sem ação" muda com o tempo.
  Aprendida na metade mais antiga da calibração e só usada se melhora o Brier na outra metade, com ao menos
  100 issues; senão, fica de fora e o artefato registra o motivo.
- **Motivo:** a pergunta ligada a motivo que mais pesou a favor de "sem ação", desde que a resposta do Jev
  aponte para ele; a evidência mostra a probabilidade do Jev.
- **Artefato seguro:** JSON validado ao gravar e ao carregar, sem `pickle`; a previsão é calculada direto
  dele só com a biblioteca padrão (`calibrator.predict.explain`), no formato dos itens do `queue.json`.
  O job diário aplica os artefatos ao montar a fila (seção da publicação).
- `--features jev+texto` soma sinais simples do texto (desligado por padrão).

```bash
.venv/bin/python -m calibrator --data-dir ../sad-fila-data/data
```

Relatório e métricas (formato do `metrics.schema.json`) em `docs/resultados/calibrador-<data>.*`.

## Como trabalhamos (OpenSpec)

Cada mudança grande começa como um change do OpenSpec, revisado pelo time antes do código:

1. No Claude Code, Cursor ou Copilot: `/openspec-propose <descrição>` gera `proposal.md`,
   `specs/`, `design.md` e `tasks.md` em `openspec/changes/<nome>/`.
2. O time revisa e ajusta o change (de preferência num PR).
3. `/openspec-apply-change` implementa seguindo o `tasks.md`.
4. Depois da revisão do código, `/openspec-archive-change` incorpora os requisitos em `openspec/specs/`.

Os comandos `/openspec-*` precisam do CLI. Sem instalar nada global:

```bash
npx @fission-ai/openspec@latest list
```

Para instalar global (Node 22.20 ou mais novo): `npm install -g @fission-ai/openspec@latest`.
O CLI coleta telemetria anônima por padrão; para desligar, `openspec config set telemetry.enabled false`
ou `export DO_NOT_TRACK=1`.

## Contratos

Veja [contracts/README.md](contracts/README.md). Para validar:

```bash
python3 -m venv .venv && .venv/bin/pip install -r requirements-dev.txt
.venv/bin/python contracts/validate.py
```

## Privacidade

O texto (título e corpo) de cada issue avaliada é enviado à TypeSafe, a empresa do Jev, pela API
`/v1/systemone`. Por isso o projeto observa **só repositórios públicos**, cujas issues já são abertas a
qualquer pessoa, e não envia comentários, nomes de autores nem dados de contas. Credenciais coladas por
engano no texto das issues são trocadas por `[REDACTED]` antes de gravar (veja "Avaliador (Jev)").

Fora do job, alguns experimentos mandaram o texto de amostras de issues (sempre de repositórios públicos)
para outros provedores, só para comparação: a Anthropic (Claude, `experimentos/claude.py`: 494 issues; e
os documentos públicos dos projetos para redigir os cartões de escopo) e a DeepSeek (robustez em
`evaluation/`: 150 issues reescritas). O job diário só fala com o GitHub e com a TypeSafe.

## Segredos

Nenhuma chave entra no código nem em commit. A chave do Jev (`TYPESAFE_API_KEY`) fica nos
*secrets* do GitHub Actions; localmente, num `.env` (já ignorado pelo `.gitignore`).
