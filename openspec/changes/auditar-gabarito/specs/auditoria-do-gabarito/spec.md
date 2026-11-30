# Spec Delta

## Purpose

Medir, sem rede, a qualidade do motivo do gabarito: a fração das issues `no_action` cujo `reason` é um motivo exibível na fila (o "motivo identificável"), e apontar as combinações que caem no catch-all `other`, para o Back decidir os ajustes de `closing_labels` e das regras.

## ADDED Requirements

### Requirement: Motivo identificável

O passo SHALL medir, entre as issues `no_action` de um repositório, a porcentagem cujo `reason` está em `duplicate`, `needs_info`, `usage_question` ou `out_of_scope`. O valor `other` SHALL ser tratado como não identificável e não SHALL entrar no numerador.

#### Scenario: Metade identificável
- **WHEN** um repositório tem 4 `no_action`, sendo 2 com `reason` identificável e 2 com `other`
- **THEN** o motivo identificável é 50% (2 de 4)

#### Scenario: Sem sem ação
- **WHEN** um repositório não tem nenhuma `no_action`
- **THEN** a porcentagem é nula

### Requirement: Combinações que caem em other

O passo SHALL listar, em ordem decrescente de contagem, as combinações de `state_reason` e `labels_at_close` das issues `no_action` com `reason: other`, para revelar quais fechamentos estão sem motivo identificável.

#### Scenario: not planned com e sem label
- **WHEN** há `no_action` com `other` vindas de `not_planned` sem label e de `not_planned` com a label `Won't Fix`
- **THEN** as duas combinações aparecem separadas, com a mais frequente primeiro

### Requirement: Amostra determinística de other

O passo SHALL mostrar uma amostra determinística (mesma semente) das issues `no_action` com `reason: other`, de tamanho limitado por opção, com número, título quando houver, `state_reason` e labels.

#### Scenario: Mesma entrada, mesma amostra
- **WHEN** a auditoria roda duas vezes sobre o mesmo `outcomes.jsonl`
- **THEN** a amostra é a mesma

#### Scenario: Amostra não passa do total
- **WHEN** há menos issues `other` que o tamanho pedido
- **THEN** a amostra traz todas as existentes

### Requirement: Sem rede

`python -m outcomes --audit` SHALL ler apenas os arquivos locais (`outcomes.jsonl` e `issues.jsonl`) e SHALL NOT chamar a API do GitHub.

#### Scenario: Roda sem token
- **WHEN** a auditoria é executada
- **THEN** nenhuma requisição é feita ao GitHub

### Requirement: Leitura do gabarito gravado

O passo SHALL auditar o `outcomes.jsonl` já gravado de cada repositório habilitado. Se um repositório não tiver `outcomes.jsonl`, o passo SHALL avisar e terminar com código de erro.

#### Scenario: Sem desfechos
- **WHEN** o repositório não tem `outcomes.jsonl`
- **THEN** o passo avisa e sai com código 1
