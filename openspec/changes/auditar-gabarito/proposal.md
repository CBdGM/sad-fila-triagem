## Why

A Fase 0 mediu a porcentagem "sem ação" e o portão passou, mas a pendência do Back é a qualidade do **motivo**: em `microsoft/TypeScript` (13%) e `godotengine/godot` (11%, só duplicatas), a maioria das issues `no_action` tem `reason: other`, o catch-all que não informa o motivo real. Hoje o resumo da Fase 0 lista os motivos, mas não quantifica essa fração nem mostra o que cai em `other` — o Back precisa disso para decidir os ajustes de `closing_labels` e das regras (`gab-2`).

## What Changes

- Novo módulo `outcomes/audit.py`, com funções puras (sem rede), que medem o **motivo identificável** — a fração das `no_action` cujo `reason` é `duplicate`, `needs_info`, `usage_question` ou `out_of_scope` — e apontam as combinações `(state_reason, labels_at_close)` que caem em `other`, com uma amostra determinística.
- `python -m outcomes --audit` (com `--sample` para o tamanho da amostra) lê os arquivos já gravados e imprime a auditoria, sem chamar a API do GitHub.
- O resumo da Fase 0 (`python -m outcomes`) passa a mostrar também a porcentagem "motivo identificável".
- Constante `IDENTIFIABLE_REASONS` em `outcomes/rules.py`, que fixa os motivos exibíveis.
- Testes sem rede.

## Capabilities

### New Capabilities

- `auditoria-do-gabarito`: medição do motivo identificável e apontamento do que cai em `other`.

### Modified Capabilities

- `coleta-de-desfechos`: o resumo da Fase 0 também mostra o motivo identificável.

## Impact

- Código: `outcomes/audit.py` (novo), `outcomes/rules.py`, `outcomes/run.py`, `outcomes/__main__.py`.
- Testes: `tests/outcomes/test_audit.py` (novo), `tests/outcomes/test_run.py`, `tests/outcomes/test_cli.py`.
- Lê `outcomes.jsonl` e `issues.jsonl` já gravados; não grava nada e não chama API.
- Fora deste change: os ajustes reais de `repos.yaml`/`rules.py` (opção A × B do plano) dependem dos achados desta auditoria sobre o branch `data`.
