## MODIFIED Requirements

### Requirement: Resumo para a Fase 0

Ao final, o passo MUST mostrar por repositório quantos desfechos existem em cada classe, a porcentagem de `no_action` entre `no_action` e `action` e a porcentagem de motivo identificável entre as `no_action` (`reason` em `duplicate`, `needs_info`, `usage_question` ou `out_of_scope`).

#### Scenario: Resumo do Airflow
- **WHEN** o passo termina para `apache/airflow`
- **THEN** o resumo mostra os totais de `no_action`, `action` e `excluded`, a porcentagem "sem ação" e a porcentagem "motivo identificável"
