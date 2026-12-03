## ADDED Requirements

### Requirement: Janela também na coleta incremental

Na coleta incremental, o coletor SHALL ignorar uma issue fechada que ainda não está em `issues.jsonl` quando o seu `closed_at` é anterior à janela de `first_run.closed_months` meses contada do início da execução. Issues abertas e issues já conhecidas SHALL continuar sendo gravadas. O resumo SHALL informar quantas foram ignoradas.

#### Scenario: Atualização em massa de issues antigas
- **WHEN** o `since` devolve issues fechadas há dois anos que o coletor nunca viu
- **THEN** elas não entram em `issues.jsonl` e o resumo informa quantas foram ignoradas

#### Scenario: Issue já conhecida
- **WHEN** uma issue já gravada, fechada antes da janela, volta a ser atualizada
- **THEN** a linha dela é atualizada normalmente

#### Scenario: Issue antiga aberta
- **WHEN** o `since` devolve uma issue aberta criada há anos
- **THEN** ela entra em `issues.jsonl`
