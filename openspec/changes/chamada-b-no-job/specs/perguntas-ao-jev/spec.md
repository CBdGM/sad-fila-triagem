## ADDED Requirements

### Requirement: Chamada B com o cartão de escopo

Nos repositórios com cartão de escopo aprovado (`data/<owner__nome>/scope.md`), o avaliador SHALL fazer a chamada B (cartão + issue → `in_scope`, perguntas `b1`) e gravá-la na mesma linha da chamada A, com `versions.scope_card_sha256` e a procedência das duas chamadas. Quando a issue já tem a chamada A para o mesmo texto e versões, o avaliador SHALL reaproveitar essas respostas e MUST NOT perguntar a A de novo.

#### Scenario: Issue nova com cartão
- **WHEN** uma issue aberta nova é avaliada num repositório com cartão
- **THEN** a linha gravada tem as respostas da A, `in_scope` e as duas chamadas em `provenance.calls`

#### Scenario: Issue que já tem a chamada A
- **WHEN** a issue já tem uma previsão com a A para o mesmo texto e versões, mas sem o cartão atual
- **THEN** só a chamada B é feita, e a linha nova copia as respostas e a procedência da A, com `first_seen` falso

#### Scenario: Chamada B falha
- **WHEN** a chamada B falha numa issue que acabou de ter a A
- **THEN** a A é gravada sem o cartão nas versões, o job continua, e a B é feita numa próxima execução
