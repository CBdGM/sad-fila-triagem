## ADDED Requirements

### Requirement: Chave de previsão com o cartão de escopo

A auditoria SHALL considerar o hash do cartão de escopo (`versions.scope_card_sha256`) na chave de previsão repetida, como o contrato de `predictions.jsonl` define.

#### Scenario: Linha com a chamada B depois da linha só com a A
- **WHEN** uma issue tem uma linha só com a A e outra com A e B, mesmo texto e versões
- **THEN** a auditoria não acusa previsão repetida
