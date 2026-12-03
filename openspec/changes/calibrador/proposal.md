## Why

Sem calibrador, toda issue da fila cai em "revisão humana", o portão da Fase 1 não fecha e o site não tem as três faixas. O card "[Back] Calibrador: P(sem ação), motivo e cortes das faixas" pede: dada uma issue, devolver P(sem ação), o motivo e a faixa, com os cortes definidos e documentados. Os dados para treinar já existem (backfill do Jev `q1` e gabarito `gab-1` no branch `data`).

## What Changes

- Novo módulo `calibrator/` (`python -m calibrator`) que, por repositório:
  - treina uma regressão logística com as respostas do Jev à chamada A (como na proposta), padronizadas;
  - escolhe os dois cortes das faixas num conjunto de calibração separado, pelo limite inferior de confiança da precisão (alvo 90%, como na proposta);
  - avalia num conjunto de teste separado, com as métricas do `metrics.schema.json` (AUC, precisão e recall da faixa "sem ação", cobertura, Brier, curva de confiabilidade e métricas por tamanho do texto);
  - grava o modelo num artefato JSON (sem `pickle`), validado por um contrato novo, e um relatório.
- Função de previsão para uma issue: P(sem ação), faixa, motivo (a pergunta ligada a motivo que mais pesou), contribuições de cada pergunta e evidência em português, no formato dos itens do `queue.json`.
- Opção, desligada por padrão, de somar sinais simples do texto às respostas do Jev (os experimentos indicaram ganho); a decisão de ligar fica com o grupo.
- Contrato novo `calibrator.schema.json` para o artefato.

## Capabilities

### New Capabilities

- `calibrador`: treino, cortes, previsão, motivo e avaliação.

### Modified Capabilities

- `contratos-de-dados`: contrato do artefato do calibrador.

## Impact

- Código novo: `calibrator/`, `tests/calibrator/`; contrato e exemplo novos em `contracts/`.
- Só lê o branch `data`. Não muda o job nem a fila: ligar o calibrador no job é o card "[Integração] Ligar o calibrador no job".
