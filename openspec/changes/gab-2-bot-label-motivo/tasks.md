# Tasks

## 1. Regras `gab-2`

- [x] 1.1 `RULES_VERSION = "gab-2"` e `classify` com a label de motivo antes da inatividade
- [x] 1.2 Docstring do módulo com a nova ordem e as decisões adiadas

## 2. Testes

- [x] 2.1 Atualizar o cenário "bot de inatividade com label de motivo" para `no_action`
- [x] 2.2 Novo cenário "bot de inatividade sem label de motivo" → `excluded/stale_bot`
- [x] 2.3 Atualizar `rules_version` esperado em `tests/outcomes/test_run.py`

## 3. OpenSpec

- [x] 3.1 Change `gab-2-bot-label-motivo` com spec delta `regras-do-gabarito` (MODIFIED)

## Workflow follow-up

- Arquivar o change com `openspec archive gab-2-bot-label-motivo` depois do merge.
- Follow-up (fora deste change): amostrar a Decisão 2 e reclassificar os desfechos antigos.
