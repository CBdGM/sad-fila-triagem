# calibrador Specification

## Purpose

Transformar as respostas do Jev em P(fechada sem ação), faixa da fila, motivo e evidência, com cortes que garantem a precisão-alvo e um artefato seguro e versionado por repositório.

## Requirements

### Requirement: Treino sem vazamento

O calibrador SHALL treinar uma regressão logística por repositório com as respostas do Jev à chamada A, usando as 60% issues mais antigas (por `created_at`); SHALL escolher os cortes nas 20% seguintes e SHALL avaliar nas 20% mais recentes. Só entram fechamentos `no_action` ou `action` dentro da janela de 6 meses.

#### Scenario: Partes no tempo
- **WHEN** o calibrador separa os dados
- **THEN** toda issue do treino foi criada antes de toda issue da calibração, e esta antes de toda issue do teste

### Requirement: Cortes pela precisão-alvo

O corte `no_action_min` SHALL ser o menor em que o limite inferior de Wilson (95%, unilateral) da precisão de "sem ação" na calibração é ≥ 0,90, com pelo menos 20 issues na faixa; `attention_max` SHALL seguir a mesma regra para a precisão de "com ação". Se o alvo não é atingível, a faixa SHALL ficar vazia.

#### Scenario: Alvo inatingível
- **WHEN** nenhum corte atinge o limite inferior de 0,90 na calibração
- **THEN** `no_action_min` é 1 e nenhuma issue cai na faixa "provavelmente sem ação"

### Requirement: Previsão de uma issue

Dadas as respostas do Jev de uma issue e um artefato, o calibrador SHALL devolver P(sem ação), a faixa, as contribuições de cada pergunta e, na faixa "provavelmente sem ação", o motivo (pergunta ligada a motivo com maior contribuição positiva cuja resposta do Jev aponta para o motivo; sem nenhuma, a mais provável segundo o Jev) e ao menos uma evidência, no formato dos itens do `queue.json`.

#### Scenario: Issue na faixa sem ação
- **WHEN** P(sem ação) passa de `no_action_min`
- **THEN** o resultado tem faixa `likely_no_action`, motivo não nulo e evidência, e passa no `queue.schema.json`

### Requirement: Artefato seguro

O modelo SHALL ser gravado em JSON validado pelo contrato `calibrator.schema.json`, sem serialização executável, e SHALL ser validado ao carregar. A previsão a partir do JSON SHALL coincidir com a do modelo treinado.

#### Scenario: Artefato adulterado
- **WHEN** o artefato não passa no contrato
- **THEN** a carga falha com erro claro

### Requirement: Métricas

O calibrador SHALL medir, no teste, AUC, precisão e recall de "sem ação" na faixa, cobertura, Brier, curva de confiabilidade e precisão por tamanho do texto, no formato do `metrics.schema.json`.

#### Scenario: Métricas válidas
- **WHEN** o treino termina
- **THEN** as avaliações gravadas passam no `metrics.schema.json`

### Requirement: Recalibração das probabilidades

O calibrador SHALL aprender uma recalibração de Platt (inclinação > 0) na metade mais antiga da calibração e SHALL usá-la só se ela melhora o Brier na metade mais recente, com pelo menos 100 issues para aprendê-la; caso contrário, SHALL registrar no artefato por que não foi aplicada. O teste SHALL NOT participar dessa decisão.

#### Scenario: Régua que não ajuda
- **WHEN** a régua aprendida piora o Brier na metade de validação
- **THEN** o artefato fica sem recalibração, com o motivo em `note`

#### Scenario: Poucos dados
- **WHEN** a metade usada para aprender a régua tem menos de 100 issues
- **THEN** a recalibração não é aplicada
