## ADDED Requirements

### Requirement: Variável de escopo (cal-2)

Nos repositórios com cartão de escopo, o calibrador SHALL usar `in_scope` como sexta variável e gravar o hash do cartão no artefato (`data.scope_card_sha256`). O treino MUST NOT rodar se alguma issue de treino estiver sem a chamada B. Na fila, `in_scope` ausente ou respondido com outro cartão SHALL entrar com a média do treino. "Fora do escopo" SHALL ser um motivo possível na faixa "provavelmente sem ação", com evidência.

#### Scenario: Issue aberta ainda sem chamada B
- **WHEN** a previsão mais recente de uma aberta não tem `in_scope`
- **THEN** P é calculado com a média do treino nessa variável e a issue continua com P e faixa

#### Scenario: Motivo fora do escopo
- **WHEN** a pergunta de escopo é a que mais pesa a favor de "sem ação" e o Jev aponta para fora do escopo
- **THEN** o item tem motivo `out_of_scope` e evidência com a chance estimada
