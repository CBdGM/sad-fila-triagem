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
docs/entrega/   relatório final e slides da apresentação, em PDF
site/           site estático da fila e o design system Sinal (copiado pela publicação)
contracts/      formato de cada arquivo trocado entre as equipes (JSON Schema + exemplos)
openspec/       requisitos e mudanças no formato do OpenSpec
  specs/        o sistema como está (fonte da verdade)
  changes/      mudanças em andamento, uma pasta por mudança
tests/          testes (sem rede)
```

Os cartões de escopo de cada repositório (chamada B) ficam no branch `data`, em
`data/<owner__nome>/scope.md`; com eles, o job faz também a chamada B (veja "Avaliador (Jev)").

## Relatório e apresentação

| O quê | PDF no repositório | Original (editável) |
|---|---|---|
| Relatório final (IF1006, 2026.2) | [`docs/entrega/relatorio-final.pdf`](docs/entrega/relatorio-final.pdf) | [Google Docs](https://docs.google.com/document/d/19Rx9DUmsyGfPTasV9SGJsSyB7Aqb-SE-6mqyIVxtICo/edit) |
| Slides da apresentação de 07/12/2026 | [`docs/entrega/slides.pdf`](docs/entrega/slides.pdf) | [Google Slides](https://docs.google.com/presentation/d/1VsmECYyNm8_6DY7tE45fGTb3ivbWnLaJFAL48dBs3kY/edit) |
| Outra versão dos slides (17 slides) | — | [Claude](https://claude.ai/artifact/VUbnxebivqFuaQRZ8BdTXg) |

Os PDFs são cópias de 15/12/2026; se o original mudar depois disso, vale o original.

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

Há quatro níveis, do mais barato ao mais completo. Todos começam pelo passo 1 e foram seguidos ao pé da letra
num clone limpo em 08/12/2026 (macOS, Python 3.11):

| Nível | O que se refaz | O que se reaproveita | Precisa de | Passos |
|---|---|---|---|---|
| 1. Reanalisar | baselines, calibradores, avaliação final e comparativos | issues, gabarito e respostas do Jev do branch `data`, e as respostas salvas dos LLMs | nada (sem chave, sem custo); sai igual ao publicado | 1 a 6 |
| 2. Dados parciais | as respostas do Jev | issues e gabarito do branch `data` | chave do Jev (cerca de US$ 0,03 no TypeScript) | 1 e 7 |
| 3. Do zero | coleta, gabarito, respostas do Jev, calibrador e baselines | só o código | chave do Jev e login do GitHub (cerca de US$ 0,03 no TypeScript) | 1, 7a e 8 |
| 4. Outro repositório | tudo, num repositório que o projeto não observa | só o código | o mesmo do nível 3, mais o mapa de rótulos do repositório | 1, 7a e 9 |

Nos níveis 2 a 4 os números saem parecidos com os publicados, não iguais. O passo 10 reúne os outros experimentos
que usam APIs pagas.

Como funciona o nível 1: os experimentos leem o branch `data` (as issues, o gabarito e as respostas do Jev) e não mudam
nada nele. Cada relatório foi gerado com os dados de um commit desse branch. Com o mesmo commit, saem os mesmos
números; com os dados de hoje, os números mudam um pouco, porque o histórico cresce todo dia.

### 1. Clonar e instalar

Precisa de Python 3.11 e git, e de cerca de 1 GB livre (o ambiente Python tem ~300 MB e cada pasta de dados
do passo 2, de 70 a 100 MB). Os passos 1 a 5 levaram cerca de 8 minutos num Mac, metade nos baselines.

```bash
git clone https://github.com/CBdGM/sad-fila-triagem.git
cd sad-fila-triagem
python3.11 -m venv .venv
.venv/bin/pip install -r requirements-dev.txt
.venv/bin/pip install anthropic
```

O pacote `anthropic` só é usado no comparativo com o Claude (passos 5 e 10). Todos os comandos dos próximos
passos rodam de dentro da pasta `sad-fila-triagem`.

### 2. Baixar os dados de cada relatório

```bash
git fetch origin data
git worktree add --detach ../dados-d29defe d29defe
git worktree add --detach ../dados-2bfdd00 2bfdd00
git worktree add --detach ../dados-ef7e3b8 ef7e3b8
git worktree add --detach ../dados-0535f95 0535f95
git worktree add --detach ../dados-e62a6ef e62a6ef
git worktree add --detach ../dados-a8986ee a8986ee
```

Cada linha cria, ao lado do clone, uma pasta com os dados do branch `data` num commit (a tabela do passo 6 diz
qual relatório usa qual). Para usar os dados mais recentes em vez disso: `git worktree add ../sad-fila-data data`.

### 3. Separar os calibradores da época da avaliação final

A avaliação final de 06/12 usou os calibradores `cal-1`, que estavam no `main` antes do PR #41:

```bash
mkdir ../cal-1
for r in microsoft__vscode microsoft__TypeScript godotengine__godot; do
  git show 79fac8d:calibrators/$r.json > ../cal-1/$r.json
done
```

### 4. Rodar os experimentos que só usam os dados

```bash
# baselines (heurística, TF-IDF, Jev sem calibrador), cerca de 4 min
.venv/bin/python -m baselines --data-dir ../dados-d29defe/data --out ../saida/b24
# calibradores de 03/12 e 04/12 (cal-1) e de 06/12 (cal-2, o da fila)
.venv/bin/python -m calibrator --data-dir ../dados-2bfdd00/data --features jev --models-dir ../saida/cal-0312 --report-dir ../saida/cal-0312
.venv/bin/python -m calibrator --data-dir ../dados-ef7e3b8/data --features jev --models-dir ../saida/cal-0412 --report-dir ../saida/cal-0412
.venv/bin/python -m calibrator --data-dir ../dados-0535f95/data --models-dir ../saida/cal-0612 --report-dir ../saida/cal-0612
# avaliação final: temporal, entre repositórios, prospectiva e justiça (a robustez fica para o passo 10)
.venv/bin/python -m evaluation --data-dir ../dados-e62a6ef/data --calibrators-dir ../cal-1 --skip-robustness --out ../saida/ev
```

**Não tire `--out`, `--models-dir` nem `--report-dir`.** Sem essas opções, os comandos gravam em
`docs/resultados/` e em `calibrators/`, e o calibrador sobrescreve os artefatos que a fila usa.

### 5. Rodar os experimentos a partir das respostas salvas

As respostas dos LLMs e da chamada B do Jev usadas em 03 e 04/12 estão em
[`docs/resultados/caches/`](docs/resultados/caches/). Os experimentos só perguntam o que falta no cache; como
nada falta, nenhuma API é chamada:

```bash
# Jev x TF-IDF x qwen x Claude Haiku e Sonnet
ANTHROPIC_API_KEY=sem-chamadas .venv/bin/python -m experimentos.claude --data-dir ../dados-ef7e3b8/data --cache-dir docs/resultados/caches/locais --models claude-haiku-5-5 claude-sonnet-5-5 --out ../saida/llm
# cartão de escopo + chamada B
.venv/bin/python -m experimentos.escopo medir --data-dir ../dados-a8986ee/data --cache docs/resultados/caches/escopo-b1.jsonl --out ../saida/escopo
```

O primeiro deve mostrar "494 em cache, 0 a perguntar" para cada modelo. O SDK do Claude exige
`ANTHROPIC_API_KEY` ao iniciar; o valor `sem-chamadas` é de propósito inválido, para que nada seja cobrado.

### 6. Comparar com os relatórios publicados

Cada comando grava um `.md` e um `.json` com a data do dia no nome (por exemplo,
`../saida/b24/baselines-2026-12-08.md`). Para comparar:

```bash
diff docs/resultados/baselines-2026-11-24.md ../saida/b24/baselines-*.md
```

| Relatório publicado | Dados (passo 2) | Saída | O que muda no `diff` (conferido em 08/12/2026) |
|---|---|---|---|
| [`baselines-2026-11-24`](docs/resultados/baselines-2026-11-24.md) | `dados-d29defe` | `../saida/b24/baselines-*.md` | só a data do título |
| [`calibrador-2026-12-03`](docs/resultados/calibrador-2026-12-03.md) | `dados-2bfdd00` | `../saida/cal-0312/calibrador-*.md` | só a data do título |
| [`calibrador-2026-12-04`](docs/resultados/calibrador-2026-12-04.md) | `dados-ef7e3b8` | `../saida/cal-0412/calibrador-*.md` | só a data do título |
| [`calibrador-2026-12-06`](docs/resultados/calibrador-2026-12-06.md) | `dados-0535f95` | `../saida/cal-0612/calibrador-*.md` | só a data do título |
| [`avaliacao-final-2026-12-06`](docs/resultados/avaliacao-final-2026-12-06.md) | `dados-e62a6ef` | `../saida/ev/avaliacao-final-*.md` | a data do título e a tabela da robustez, que fica "não medida" |
| [`llm-forte-2026-12-04`](docs/resultados/llm-forte-2026-12-04.md) | `dados-ef7e3b8` | `../saida/llm/llm-forte-*.md` | a data do título e a linha do TF-IDF, cujos tempos de treino e previsão são medidos na hora |
| [`escopo-2026-12-04`](docs/resultados/escopo-2026-12-04.md) | `dados-a8986ee` | `../saida/escopo/escopo-*.md` | a data do título e a frase sobre a origem dos cartões (opção `--cards-note`) |

Os artefatos dos calibradores (`../saida/cal-*/<owner__nome>.json`) também saem iguais aos publicados, exceto
`trained_at` e, nos de 03 e 04/12, `version`: o código atual escreve `cal-2` mesmo com `--features jev`. Pesos,
cortes e métricas não mudam. Os de 03/12 estão no commit `2e11839` do `main`, os de 04/12 no `067db84`, e os de
06/12 em [`calibrators/`](calibrators/).

Ficaram de fora dos passos 4 e 5:

- `experimentos.configs` (relatório de 28/11) roda sem chave (`.venv/bin/python -m experimentos.configs
  --data-dir <pasta data> --out ../saida/configs`, cerca de 4 min), mas o relatório não registra o commit do
  branch `data` usado, então os números podem não bater.
- [`baselines-locais-2026-12-03`](docs/resultados/baselines-locais-2026-12-03.md) (Laya e qwen) também lê os
  caches (`--cache-dir docs/resultados/caches/locais --skip-llm`), mas o `experimentos.locais` carrega o modelo
  do Laya antes de ler o cache, então precisa do pacote `laya==0.4.12` e do modelo `convaiinnovations/laya` (do
  Hugging Face). Esse não foi conferido de novo.

### 7. Perguntar ao Jev de novo (nível 2, precisa da chave do Jev)

Os passos 4 a 6 usam as respostas do Jev já gravadas no branch `data`. Para testar o próprio Jev, este passo
pergunta de novo, compara com as respostas gravadas e treina o calibrador com as respostas novas. Foi seguido
duas vezes em 08/12/2026, ao pé da letra, no `microsoft/TypeScript`, com o branch `data` de 07/12: cada vez, 522
issues em cerca de 2 minutos, 612.010 tokens, cerca de US$ 0,03 (a US$ 0,042 por milhão de tokens, o preço
usado no relatório do escopo).

**a) Chave.** Crie uma chave em [console.typesafe.ai/keys](https://console.typesafe.ai/keys) e coloque num
arquivo `.env` na raiz do clone (o git já o ignora; a chave nunca vai para o código nem para um commit):

```
TYPESAFE_API_KEY=sua-chave
```

O avaliador também baixa o título e o corpo de cada issue do GitHub, para conferir que o texto é o mesmo do
`issues.jsonl`. Ele usa o `GITHUB_TOKEN` (no `.env` ou no ambiente) ou, se não houver, o login do `gh`
(`gh auth login`). Sem nenhum dos dois, o GitHub limita a 60 requisições por hora.

**b) Uma pasta com as issues e o gabarito, sem as respostas do Jev.** O avaliador não pergunta de novo o que já
está respondido, então a pasta nova leva só as issues (`issues.jsonl`), o gabarito (`outcomes.jsonl`) e o
`state.json` (que fixa a janela de 6 meses usada pelo calibrador):

```bash
git worktree add ../sad-fila-data data
mkdir -p ../jev-teste/microsoft__TypeScript
cp ../sad-fila-data/data/microsoft__TypeScript/issues.jsonl ../sad-fila-data/data/microsoft__TypeScript/outcomes.jsonl ../sad-fila-data/data/microsoft__TypeScript/state.json ../jev-teste/microsoft__TypeScript/
```

**c) Teste com 5 issues.**

```bash
.venv/bin/python -m evaluator --mode backfill --repo microsoft/TypeScript --max 5 --data-dir ../jev-teste
```

Deve terminar com algo como `5 previsões novas (6379 tokens, média 1275 por issue); faltam 520`. As respostas
ficam em `../jev-teste/microsoft__TypeScript/predictions.jsonl`, uma linha por issue: em `answers`, as
probabilidades de 0 a 1 de `is_defect`, `actionable`, `enough_info` e `usage_question`, e a `severity` em 4
níveis; em `provenance`, a versão do Jev que respondeu, o `request_id`, a latência e os tokens. A versão
perguntada é o `model` de [`repos.yaml`](repos.yaml) (`jev-1.14.0`).

**d) Comparar com as respostas gravadas.** Para cada issue com o mesmo texto, mostra a resposta de agora e a
gravada no branch `data` ("—" quando o Jev ainda não tinha respondido aquele texto):

```bash
.venv/bin/python - <<'EOF'
import json
antes = {}
for linha in open("../sad-fila-data/data/microsoft__TypeScript/predictions.jsonl"):
    p = json.loads(linha)
    antes[(p["number"], p["body_sha256"])] = p["answers"]
for linha in open("../jev-teste/microsoft__TypeScript/predictions.jsonl"):
    p = json.loads(linha)
    a = antes.get((p["number"], p["body_sha256"]))
    for q in ["is_defect", "actionable", "enough_info", "usage_question"]:
        print(p["number"], q, "agora", p["answers"][q], "gravado", a[q] if a else "—")
EOF
```

O Jev não é determinístico: nas 518 issues que deu para parear em 08/12, a diferença média foi 0,007 nas duas
rodadas, a maior foi 0,07 e 0,09, e 99% das respostas variaram no máximo 0,04.

**e) Perguntar todas e treinar o calibrador com as respostas novas.** Rodar o avaliador de novo continua de onde
parou. Depois, o calibrador é treinado duas vezes, com as respostas novas e com as gravadas, para comparar:

```bash
.venv/bin/python -m evaluator --mode backfill --repo microsoft/TypeScript --data-dir ../jev-teste
.venv/bin/python -m calibrator --data-dir ../jev-teste --repo microsoft/TypeScript --features jev --models-dir ../saida/jev-teste --report-dir ../saida/jev-teste
.venv/bin/python -m calibrator --data-dir ../sad-fila-data/data --repo microsoft/TypeScript --features jev --models-dir ../saida/jev-gravado --report-dir ../saida/jev-gravado
diff ../saida/jev-gravado/calibrador-*.md ../saida/jev-teste/calibrador-*.md
```

Em 08/12: AUC 0,579 e 0,589 com as respostas novas (uma por rodada) e 0,566 com as gravadas; Brier 0,245, 0,244 e
0,246; em todos, nenhuma issue do teste caiu nas faixas "sem ação" ou "atenção" (o TypeScript tem poucos dados para os cortes de 90%).
Os conjuntos não são os mesmos: o calibrador só usa respostas do modo `backfill`, e no branch `data` as issues
que o Jev avaliou ainda abertas (modo `daily`) e que fecharam depois não têm essa resposta. Por isso a pasta nova
tem mais issues (treino 305 contra 278).

Para outro repositório, troque `microsoft/TypeScript` e `microsoft__TypeScript` nos comandos. Pela mesma taxa
do TypeScript (cerca de 1.200 tokens e 0,27 s por issue), o `godotengine/godot` (cerca de 1.700 issues) custaria
uns US$ 0,08 e 8 minutos, e o `microsoft/vscode` (cerca de 21.000) uns US$ 1 e 1h30; essas duas contas são
estimativas, não foram rodadas. Para incluir a chamada B (escopo), copie também o `scope.md` do repositório para a
pasta nova: o avaliador faz a chamada B em toda issue de um repositório que tem cartão.

### 8. Do zero: coletar tudo de novo (nível 3)

Refaz, numa pasta local, o caminho do job diário: baixa as issues do GitHub, monta o gabarito, pergunta ao Jev e
treina o calibrador. Nada vem do branch `data`. Foi seguido duas vezes em 08/12/2026 no `microsoft/TypeScript`,
cada uma em cerca de 4 minutos e com 599.645 tokens do Jev (cerca de US$ 0,03). Precisa da chave do Jev e do login do GitHub, como no
passo 7a.

```bash
.venv/bin/python -m collector --repo microsoft/TypeScript --data-dir ../zero
.venv/bin/python -m outcomes --repo microsoft/TypeScript --data-dir ../zero
.venv/bin/python -m evaluator --mode backfill --repo microsoft/TypeScript --data-dir ../zero
.venv/bin/python -m calibrator --data-dir ../zero --repo microsoft/TypeScript --features jev --models-dir ../saida/zero --report-dir ../saida/zero
.venv/bin/python -m baselines --data-dir ../zero --repo microsoft/TypeScript --out ../saida/zero-baselines
```

| Comando | O que faz | Em 08/12/2026 |
|---|---|---|
| `collector` | baixa as abertas mais recentes (até 500) e as fechadas dos últimos 6 meses (`first_run` de [`repos.yaml`](repos.yaml)) e grava `issues.jsonl` e `state.json` | 1.391 issues (891 fechadas), 39 requisições ao GitHub |
| `outcomes` | busca quem fechou cada issue e se há PR mesclado ligado, e classifica pelas regras do gabarito (`gab-1`); grava `outcomes.jsonl` | 233 sem ação (45,7%), 277 com ação, 381 fora da conta |
| `evaluator` | faz a chamada A do Jev em cada fechada com gabarito e grava `predictions.jsonl` | 510 respostas, cerca de 2 minutos |
| `calibrator` | treina a regressão sobre as respostas do Jev e escolhe os cortes das faixas | AUC 0,584 e 0,575 (uma por rodada), Brier 0,243 e 0,246; nenhuma issue do teste nas faixas |
| `baselines` | compara, nas mesmas issues, com a heurística, o TF-IDF e o Jev com e sem regressão | TF-IDF 0,666 · heurística com pesos 0,660 · Jev + regressão 0,601 e 0,585 · Jev bruto 0,575 nas duas |

Os números não são os publicados, e não devem ser: a janela de 6 meses agora termina hoje, algumas issues foram
editadas ou apagadas, e o Jev varia um pouco a cada rodada. Para comparar, o calibrador só com o Jev publicado em
04/12 teve AUC 0,565 no TypeScript.

Para os outros repositórios principais, troque `--repo` (`godotengine/godot`, `microsoft/vscode`). Sem `--repo`,
o coletor e os desfechos rodam para todos os 7 habilitados em `repos.yaml`. Do zero, só o TypeScript foi testado;
o VS Code é muito maior (cerca de 21.000 issues com gabarito no branch `data`) e leva bem mais tempo. Para incluir a
chamada B, copie o `scope.md` do repositório (passo 7) para a pasta antes do `evaluator`.

### 9. Outro repositório (nível 4)

O mesmo caminho do passo 8, num repositório que o projeto não observa. Foi seguido duas vezes em 08/12/2026
com o `biomejs/biome`, cada uma em cerca de 5 minutos e com 733.815 tokens do Jev (cerca de US$ 0,03).

**a) Escolher o repositório.** Ele precisa usar as issues do GitHub, corrigir por PR ligado à issue (o gabarito
só reconhece "com ação" por PR mesclado; o `golang/go` ficou de fora por corrigir por commit no Gerrit) e ter
algumas centenas de issues fechadas nos últimos 6 meses. Para ver os rótulos que ele usa:

```bash
gh label list --repo biomejs/biome --limit 100
```

**b) Uma configuração só sua.** Não é preciso mudar o [`repos.yaml`](repos.yaml): crie um arquivo à parte, fora
do clone, por exemplo `../meus-repos.yaml`:

```yaml
schema_version: 1
model: jev-1.14.0
first_run:
  open_max: 500
  closed_months: 6

repos:
  - repo: biomejs/biome
    closing_labels:
      S-Needs repro: needs_info
      S-Needs response: needs_info
```

`closing_labels` liga cada rótulo de fechamento sem ação a um motivo (`duplicate`, `needs_info`,
`usage_question`, `out_of_scope` ou `other`). Uma issue fechada como "not planned" ou "duplicate" conta como sem
ação mesmo sem rótulo, com motivo `other` ou `duplicate`. Também há `stale_bots` e `stale_labels` (opcionais):
as contas e os rótulos de fechamento só por inatividade, que ficam fora da conta. O formato está em
[`contracts/repos.schema.json`](contracts/repos.schema.json), e as regras, na seção [Desfechos](#desfechos-gabarito).

No Biome, a conta `biome-cookie` fecha sozinha, depois de 3 dias, as issues com `S-Needs repro` que não
receberam reprodução. Ela não foi posta em `stale_bots`: essas issues contam como sem ação por falta de
informação (`needs_info`), e não como inatividade. Essa foi uma escolha; outro critério muda o gabarito.

**c) Coletar e conferir o gabarito.**

```bash
.venv/bin/python -m collector --config ../meus-repos.yaml --data-dir ../novo
.venv/bin/python -m outcomes --config ../meus-repos.yaml --data-dir ../novo
.venv/bin/python -m outcomes --config ../meus-repos.yaml --data-dir ../novo --audit
```

O resumo do `outcomes` mostra a porcentagem "sem ação". Abaixo de 15% (o portão da Fase 0), sobram poucos
exemplos para aprender. No Biome, foram 1.014 issues (720 fechadas): 154 sem ação (24,6%), 473 com ação e 93 fora
da conta. O `--audit` lista, para as sem ação de motivo `other`, as combinações de estado e rótulos. Se aparecer
ali um rótulo que indica motivo, ponha-o em `closing_labels`, apague `../novo/biomejs__biome/outcomes.jsonl` e rode
o `outcomes` de novo: ele só classifica as issues que ainda não têm desfecho.

**d) Jev, calibrador e baselines.**

```bash
.venv/bin/python -m evaluator --mode backfill --config ../meus-repos.yaml --data-dir ../novo
.venv/bin/python -m calibrator --config ../meus-repos.yaml --data-dir ../novo --repo biomejs/biome --features jev --models-dir ../saida/novo --report-dir ../saida/novo
.venv/bin/python -m baselines --data-dir ../novo --repo biomejs/biome --out ../saida/novo-baselines
```

No Biome, em 08/12 (duas rodadas): 627 respostas do Jev; calibrador com AUC 0,530 e 0,527 e Brier 0,202 e 0,203,
sem nenhuma issue do teste nas faixas; baselines com TF-IDF 0,709, heurística com pesos 0,706, Jev + regressão 0,567
e 0,569 e Jev bruto 0,488 e 0,497. A coleta e o gabarito saíram idênticos nas duas rodadas; só os números que
dependem do Jev mudaram. Ou seja,
nesse repositório as perguntas do Jev quase não separam o que fecha sem ação do que fecha com ação, e o TF-IDF e a
heurística vão bem melhor. Essa distância é maior que nos três repositórios principais.

**O que ainda só aceita os três repositórios principais.** A avaliação final (`evaluation`) e os experimentos
`locais`, `claude`, `q2` e `configs` têm a lista de repositórios fixa no código. O rascunho do cartão de escopo
(`experimentos.escopo rascunho`) também tem no código as páginas de cada repositório. Para um repositório novo,
o cartão pode ser escrito à mão, como `scope.md` na pasta do repositório (até 300 palavras: o que o projeto faz e
o que não aceita).

### 10. Outros experimentos com chave (custam dinheiro e não saem idênticos)

Estes não têm respostas salvas: rodar de novo pergunta de novo, custa e pode dar números um pouco diferentes (o
próprio Jev varia com o mesmo texto: até 0,04 em 99% das respostas, como mostra o passo 7). Crie um arquivo `.env` na raiz do clone (o git já o ignora) só
com as chaves que for usar:

```
TYPESAFE_API_KEY=...
ANTHROPIC_API_KEY=...
DEEPSEEK_API_KEY=...
```

| Experimento | Comando | Precisa de |
|---|---|---|
| Perguntas `q2` | `.venv/bin/python -m experimentos.q2 --data-dir <pasta data> --cache q2.jsonl --out ../saida/q2` | `TYPESAFE_API_KEY` |
| Robustez (avaliação final) | `.venv/bin/python -m evaluation --data-dir ../dados-e62a6ef/data --calibrators-dir ../cal-1 --out ../saida/ev-completa` (sem `--skip-robustness`) | `DEEPSEEK_API_KEY` e `TYPESAFE_API_KEY`; mede também os outros quatro desenhos |
| Cartão de escopo: rascunho | `.venv/bin/python -m experimentos.escopo rascunho --out ../rascunhos` | `ANTHROPIC_API_KEY`; baixa os templates e a wiki pelo GitHub. O rascunho só vale depois de revisado; os cartões aprovados já estão no branch `data` (`data/<owner__nome>/scope.md`) |
| Cartão de escopo: chamada B do zero | `.venv/bin/python -m experimentos.escopo perguntar --data-dir <pasta data> --cache nova-b1.jsonl` | `TYPESAFE_API_KEY`; usa os cartões do branch `data`. Em 04/12, 12.115 issues por cerca de US$ 0,68 |
| Laya e LLM local do zero | `.venv/bin/python -m experimentos.locais --data-dir <pasta data> --cache-dir novo-cache --out ../saida/locais` | o pacote `laya==0.4.12` (com o modelo `convaiinnovations/laya`) e o [Ollama](https://ollama.com) com `qwen2.5-coder:14b`; roda local, sem custo de API, mas o qwen levou cerca de 6 s por issue num Mac |
| Claude do zero | `.venv/bin/python -m experimentos.claude --data-dir <pasta data> --cache-dir novo-cache --models claude-haiku-5-5 claude-sonnet-5-5 --out ../saida/llm` | `ANTHROPIC_API_KEY`; compara com as respostas do qwen na mesma `--cache-dir` (rode `experimentos.locais` antes). Em 04/12 custou US$ 0,07 (Haiku) + US$ 1,34 (Sonnet) |

`<pasta data>` é uma das pastas do passo 2 seguida de `/data` (por exemplo, `../dados-ef7e3b8/data`). O
cabeçalho de cada módulo (`.venv/bin/python -m <módulo> -h`) descreve o desenho do experimento. Os comandos deste
passo foram conferidos com o `-h` de cada módulo, mas não foram rodados de novo, porque custam.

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
- A versão do Jev é o `model` de `repos.yaml` (nunca `jev-latest`). Precisa de `TYPESAFE_API_KEY` no `.env` (crie a chave em
  [console.typesafe.ai/keys](https://console.typesafe.ai/keys); o passo 7 de [Como reproduzir os experimentos](#como-reproduzir-os-experimentos) mostra um teste completo).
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
