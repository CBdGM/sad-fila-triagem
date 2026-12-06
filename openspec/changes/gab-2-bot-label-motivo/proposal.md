## Why

O card do gabarito pede atenção aos bots: "quando um bot fecha uma issue que tinha `needs-info` ou
`duplicate`, ela provavelmente é 'sem ação' e não deveria ser descartada". A `gab-1` faz o
contrário — descarta (excluded/stale_bot) *todo* fechamento por bot de inatividade, mesmo com label
de motivo. Nos dados reais isso afeta ~58 issues (airflow 29, grafana 18, kubernetes 11).

## What Changes

- Nova versão das regras `gab-2` em `outcomes/rules.py`: uma label de `closing_labels` (motivo)
  passa a valer **antes** da regra de inatividade. Um bot de inatividade que fecha uma issue com
  label de motivo vira `no_action` (com o motivo da label), não `excluded`.
- O resto da ordem fica igual: inatividade → `excluded/stale_bot`; `not_planned`/`duplicate` →
  `no_action`; PR mesclado → `action`; `completed` sem PR → `excluded/completed_without_pr`.
- Testes por cenário atualizados e novos.

## Capabilities

### New Capabilities

(nenhuma)

### Modified Capabilities

- `regras-do-gabarito`: a label de motivo prevalece sobre a inatividade (`gab-2`).

## Impact

- Código: `outcomes/rules.py` (`RULES_VERSION = "gab-2"` e `classify`).
- Testes: `tests/outcomes/test_rules.py`, `tests/outcomes/test_run.py`.
- Cada desfecho novo grava `rules_version: gab-2`; os já gravados com `gab-1` permanecem
  (só-acrescenta). Reclassificar os antigos fica fora deste change.
