## ADDED Requirements

### Requirement: Contrato do artefato do calibrador

O contrato `calibrator.schema.json` SHALL definir o artefato do calibrador: versão, repositório, variáveis, padronização, coeficientes, cortes, precisão-alvo, versões dos dados usados e métricas, sem campos extras.

#### Scenario: Exemplo válido
- **WHEN** o validador roda sobre `contracts/examples/calibrator.json`
- **THEN** o exemplo passa no contrato
