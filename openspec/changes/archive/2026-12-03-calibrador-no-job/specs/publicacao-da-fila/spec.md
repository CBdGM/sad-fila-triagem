## MODIFIED Requirements

### Requirement: Faixa única sem calibrador

Para cada repositório com artefato do calibrador válido (`calibrators/<owner__nome>.json`), cada aberta com previsão SHALL receber P(sem ação), faixa, motivo, contribuições e evidência do calibrador, e o repositório SHALL ter `calibrator` igual à versão do artefato. Sem artefato, ou com previsão feita com modelo, perguntas ou limpeza diferentes das do artefato, o item SHALL ir para `human_review` com `p_no_action` e `reason` nulos e `evidence` vazio.

#### Scenario: Repositório com calibrador
- **WHEN** o artefato põe uma issue na faixa `likely_no_action`
- **THEN** o item tem `band: likely_no_action`, `p_no_action`, `reason` e ao menos uma evidência, e passa no `queue.schema.json`

#### Scenario: Repositório sem calibrador
- **WHEN** não existe artefato para o repositório
- **THEN** todos os itens dele ficam em `human_review` e `calibrator` é nulo

#### Scenario: Versões diferentes
- **WHEN** a previsão do Jev foi feita com perguntas diferentes das do artefato
- **THEN** o item fica em `human_review` com P nulo

#### Scenario: Contagens
- **WHEN** um repositório sem calibrador tem 5 itens na fila
- **THEN** `counts` é `{"attention": 0, "human_review": 5, "likely_no_action": 0}`

### Requirement: Ordem dos itens

Os itens SHALL vir por faixa: `attention` (severidade da mais alta para a mais baixa, depois `created_at` da mais antiga para a mais nova), `human_review` (P(sem ação) do menor para o maior, depois severidade e data; itens sem P no fim) e `likely_no_action` (P do maior para o menor).

#### Scenario: Severidade antes da data
- **WHEN** há na faixa `attention` uma issue `critical` recente e uma `low` antiga
- **THEN** a `critical` vem primeiro

#### Scenario: Revisão humana priorizada
- **WHEN** duas issues estão em revisão humana com P 0,2 e 0,7
- **THEN** a de P 0,2 vem primeiro

## ADDED Requirements

### Requirement: Métricas do calibrador publicadas

O `metrics.json` SHALL trazer uma avaliação por repositório com artefato do calibrador (`design: temporal`, `model: jev+<versão>`, tamanho do teste, AUC, precisão e recall da faixa "sem ação", cobertura e Brier), tirada do artefato.

#### Scenario: Métricas válidas
- **WHEN** a publicação monta o `metrics.json` com artefatos
- **THEN** ele tem uma avaliação por repositório e passa no `metrics.schema.json`
