# Plano — Fase 0: auditar o gabarito (motivo "sem ação" identificável)

> Branch: `auditar-gabarito` · Time: Back · Status: planejamento (aguarda decisões)

## 1. Objetivo

Auditar o gabarito da Fase 0 e melhorar a identificação do **motivo** das issues classificadas
como `no_action`, com foco em `microsoft/TypeScript` e `godotengine/godot`, sem invalidar o portão
já medido pela Integração em 21/11/2026.

## 2. Problema (o que já se sabe)

A Fase 0 mediu a % "sem ação" por repositório e o portão passou. A pendência do Back é a qualidade
do **motivo**:

| Repositório | % sem ação | Motivo identificável |
|---|---|---|
| microsoft/vscode | 68,4% | (não é o foco) |
| microsoft/TypeScript | 48,0% | **fraco: 13%** |
| godotengine/godot | 38,7% | **fraco: 11%, só duplicatas** |

Definição usada aqui para **"motivo identificável"** (a confirmar com o time):
a fração das issues `no_action` cujo `reason` é um dos valores nomeados
(`duplicate`, `needs_info`, `usage_question`, `out_of_scope`) — ou seja, **diferente de `other`**,
que é o fallback "não sei o motivo".

### Causa raiz (lida no código atual)

`outcomes/rules.py` (versão `gab-1`) deriva o `reason` assim:

1. Se houver label mapeada em `closing_labels` → usa o motivo da label.
2. Senão, se `state_reason` for `duplicate` → `duplicate`.
3. Senão (caso típico: `state_reason: not_planned` sem label mapeada) → **`other`**.

Hoje:

- **TypeScript** tem 4 labels que viram motivo nomeado (`Duplicate`, `Needs More Info`, `Question`,
  `Out of Scope`) e **8 labels que viram `other`**: `Working as Intended`, `Not a Defect`,
  `Design Limitation`, `By Design`, `Won't Fix`, `Declined`, `invalid`, `AI Spam`. Além disso, todo
  `not_planned` sem label cai em `other`.
- **Godot** só mapeia `spam` → `other`. O único motivo nomeado vem de `state_reason: duplicate`
  (11%). Todo `not_planned` recebe a label genérica `archived`, que não informa motivo → `other`.

Ou seja: não é (só) falta de dado — é que **os motivos reais existem, mas colapsam em `other`**.

### O que as specs do OpenSpec fixam (taxonomia de `reason`)

Não existe spec para "auditar o gabarito" ainda — `auditoria-dos-dados` é a checagem diária de
integridade (sem rede), outra coisa. Mas as specs atuais **fixam** o que "motivo identificável" é
e o que pode mudar:

- `contracts/outcome.schema.json` → o `reason` do gabarito só aceita
  `duplicate`, `needs_info`, `usage_question`, `out_of_scope`, `other`.
- `contracts/queue.schema.json` → o `reason` da fila aceita **só os 4 nomeados** (sem `other`); a
  faixa `likely_no_action` exige `reason` não nulo.
- `openspec/specs/contratos-de-dados/spec.md` → o cenário "Motivo fora da lista" diz
  explicitamente que um valor novo (ex.: `spam`) é **rejeitado** pelo validador.
- `openspec/specs/regras-do-gabarito/spec.md` → fallback `other` para `not_planned` sem label e
  `duplicate` para `state_reason: duplicate`; prioridade
  `duplicate → needs_info → usage_question → out_of_scope → other`.

Consequência: **"motivo identificável" = `reason ∈ {duplicate, needs_info, usage_question,
out_of_scope}`** (os únicos valores que o site consegue exibir). Ampliar a taxonomia (opção B) é
mudança incompatível de contrato (nova `schema_version`) e de spec — e a spec atual já trata valor
novo como inválido.

## 3. Não-objetivos

- Reavaliar o portão da Fase 0 nem reclassificar `no_action`/`action` (isso já passou).
- Mexer na coleta de issues, no avaliador (Jev) ou no calibrador.
- Implementar `gab-2` de classificação completo (só se a auditoria recomendar e o time aprovar).

## 4. Métricas de sucesso

- `motivo identificável` sobe de forma mensurável em TypeScript e Godot (meta a definir; ver §7).
- Os contratos `outcome.schema.json` e `repos.schema.json` continuam válidos e os testes passam.
- Reprocessar os desfechos continua idempotente (não duplica linhas; mudanças de regra ficam sob
  nova `rules_version`).

## 5. Etapas

### Etapa 1 — Obter os dados

O gabarito está no branch `data` (ignorado localmente). Preciso de um worktree:

```bash
git worktree add ../sad-fila-data data
```

A auditoria lê `../sad-fila-data/data/<owner__repo>/outcomes.jsonl` e `issues.jsonl`.

### Etapa 2 — Ferramenta de auditoria (novo, sem rede)

Criar um relatório/medidor de "motivo identificável". Opções de encaixe:

- um novo módulo `outcomes/audit.py` exposto via `python -m outcomes --audit`; ou
- um script avulso em `experimentos/` (segue o padrão de `experimentos/q2.py` e `configs.py`),
  já que a auditoria **não muda o job** nem o branch `data`.

Saída por repositório:

- distribuição de `reason` entre `no_action` e o % identificável;
- para cada `reason`, a contagem;
- as combinações `(state_reason, labels_at_close)` que caem em `other` (top N por frequência);
- amostra determinística (ex.: semente 42) de issues `other` para inspeção manual.

### Etapa 3 — Análise

Para TypeScript e Godot, responder:

- Quais labels reais de fechamento aparecem nas issues `other` e o que significam?
- O que o `not_planned` sem label representa de fato (recusado? fora do escopo? sem repro? spam?).
- A taxonomia atual de 4 motivos é suficiente, ou faltam motivos (ex.: `wont_fix`,
  `not_a_defect`, `spam`)?

Pontos de partida já conhecidos (do design do change de desfechos,
`openspec/changes/archive/2026-11-24-coleta-de-desfechos/design.md`, seção "Achados da amostra manual"):

- **Godot:** a label `archived` vai em toda não planejada → o motivo `other` não informa nada.
- **Spam fechado como `completed`** (VS Code) cai em `completed_without_pr`, mas deveria ser sem ação.
- **`no_action` com PR mesclado ligado** (ambíguo; ex.: TypeScript #65048) — candidato a `excluded`.
- **Go fora:** `closer` é `Commit` do Gerrit, não reconhecido como ação.

### Etapa 4 — Decisão de design (com o time / PR #3)

Duas direções possíveis:

- **A. Só mapear melhor (sem mudar contrato).** Mapear mais labels de TypeScript/Godot para os 4
  motivos existentes. Barato, mas de alcance limitado: labels como "Won't Fix" não cabem bem em
  `needs_info`/`usage_question`/`duplicate`/`out_of_scope` e continuariam "other" ou forçariam um
  enquadramento impreciso.
- **B. Ampliar a taxonomia de `reason` (muda contrato).** Adicionar valores ao enum (ex.:
  `wont_fix`, `not_a_defect`, `spam`) em `outcome.schema.json` + `repos.schema.json`, mapear as
  labels reais e atualizar `contracts/README.md` (convenção "na tela"). É a saída que de fato
  resolve o "motivo identificável", mas é mudança incompatível de contrato → exige nova
  `schema_version` (regra do `openspec/config.yaml`).

Recomendação preliminar: **B**, limitada aos valores que a auditoria confirmar como frequentes e
informativos, e só se o PR #3 não indicar outro rumo. Nota da spec: `contratos-de-dados` já usa
`spam` como exemplo de motivo **rejeitado** — ou seja, qualquer valor novo entra como mudança de
contrato deliberada (nova `schema_version` + atualizar `queue.schema.json`, `outcome.schema.json`,
`repos.schema.json` e a tabela de convenções em `contracts/README.md`).

### Etapa 5 — Implementar

Depende da direção aprovada:

- `repos.yaml`: revisar `closing_labels` de TypeScript e Godot.
- `outcomes/rules.py`: se a regra mudar, criar `gab-2` (novo `RULES_VERSION`), mantendo `gab-1`
  intacto para reprodutibilidade.
- Contratos (só na opção B): `outcome.schema.json`, `repos.schema.json`, `contracts/README.md`,
  exemplos em `contracts/examples/`.
- Testes: `tests/outcomes/` e validação dos contratos.

### Etapa 6 — Reexecutar e re-medir

- Reprocessar desfechos afetados e conferir a nova % de "motivo identificável".
- Garantir idempotência e que a % "sem ação" do portão não regride.

## 6. Arquivos provavelmente afetados

- `repos.yaml`
- `outcomes/rules.py` (possível `gab-2`)
- `contracts/outcome.schema.json`, `contracts/repos.schema.json`, `contracts/README.md` (opção B)
- `contracts/examples/`
- `tests/outcomes/`
- novo: ferramenta de auditoria (`outcomes/audit.py` ou `experimentos/`)
- `docs/resultados/` (relatório da auditoria)

## 7. Decisões e dúvidas abertas

1. **PR #3** — verificado via `gh`: é o PR "Desfechos das issues fechadas (gabarito gab-1)"
   (MERGED), sem comentários nem reviews. Não traz nada além do que já está no código e no design
   do change (os candidatos a `gab-2` da §5 Etapa 3). O README cobre a tabela da Fase 0. Ou seja:
   não há detalhe adicional escondido; o enunciado aponta para esses dois lugares como a fonte do
   contexto.
2. **Taxonomia** — opção A (só mapear) ou B (ampliar `reason`)? B muda contrato e exige nova
   `schema_version`.
3. **Meta de "motivo identificável"** — que % é aceitável para considerar o gabarito auditado?
4. **Escopo dos repositórios** — focar só nos 3 principais, ou incluir os secundários
   (grafana, airflow, kubernetes, elasticsearch) na auditoria de motivo?
5. **Dados** — a auditoria deve usar só o branch `data` existente, ou devo baixar de novo do GitHub
   (precisa de rede/token) para conferir labels no momento do fechamento?

## 8. Como decidimos o formato

Se este plano virar uma mudança formal, o passo natural é convertê-lo num change do OpenSpec
(`/openspec-propose auditar-gabarito`), revisado em PR antes do código. Sugiro fazer isso depois da
Etapa 3 (quando os achados definirem o escopo real).
