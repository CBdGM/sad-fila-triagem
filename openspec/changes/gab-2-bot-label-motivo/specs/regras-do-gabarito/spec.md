# Spec Delta

## Purpose

Definir, de forma versionada e testável, como um fechamento de issue vira classe do gabarito (`no_action`, `action` ou `excluded`) com motivo, conforme a proposta SAD v3 e a correção do card sobre bots.

## MODIFIED Requirements

### Requirement: Regras versionadas
Cada classificação MUST registrar a versão das regras usadas (`rules_version`). Esta versão é `gab-2`: uma label de motivo (`closing_labels`) prevalece sobre a inatividade, então um bot de inatividade que fecha uma issue com `needs-info`/`duplicate` vira `no_action`.

#### Scenario: Versão registrada
- **WHEN** um desfecho é classificado
- **THEN** a linha traz `rules_version: gab-2`

### Requirement: Inatividade fica fora da conta
Um fechamento MUST ser `excluded` com `exclusion_reason: stale_bot` quando quem fechou está em `stale_bots` do repositório ou quando a issue tem uma label de `stale_labels`, EXCETO quando a issue tem uma label de `closing_labels` (motivo): nesse caso, o motivo prevalece e o fechamento é `no_action`.

#### Scenario: Bot de inatividade com label de motivo
- **WHEN** `github-actions[bot]` (em `stale_bots`) fecha uma issue que tinha a label `pending-response` (em `closing_labels`)
- **THEN** o desfecho é `no_action` com motivo `needs_info`, não `excluded`

#### Scenario: Bot de inatividade sem label de motivo
- **WHEN** `github-actions[bot]` (em `stale_bots`) fecha uma issue sem label de `closing_labels`
- **THEN** o desfecho é `excluded` com `stale_bot`

#### Scenario: Label de inatividade com bot que também fecha a pedido
- **WHEN** `kubernetes-prow[bot]` fecha uma issue com a label `lifecycle/rotten` (em `stale_labels`) e sem label de motivo
- **THEN** o desfecho é `excluded` com `stale_bot`

### Requirement: Sem ação
Fora os casos de inatividade, um fechamento MUST ser `no_action` quando a issue tem uma label de `closing_labels` (com o motivo da label), ou quando o `state_reason` é `not_planned` ou `duplicate`. O motivo MUST vir da label mapeada; sem label, `duplicate` para `state_reason: duplicate` e `other` para `not_planned`.

#### Scenario: Duplicata pelo GitHub
- **WHEN** a issue fecha com `state_reason: duplicate` e sem label de fechamento
- **THEN** o desfecho é `no_action` com motivo `duplicate`

#### Scenario: Completed com label de motivo
- **WHEN** a issue fecha como `completed`, mas tem a label `info-needed` mapeada para `needs_info`
- **THEN** o desfecho é `no_action` com motivo `needs_info`

#### Scenario: Not planned sem label
- **WHEN** a issue fecha como `not_planned` sem label de fechamento
- **THEN** o desfecho é `no_action` com motivo `other`
