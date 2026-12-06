# Spec Delta

## Purpose

Medir o sistema (Jev + calibrador) nos cinco desenhos de teste da avaliação final — temporal, entre
repositórios, prospectivo, robustez e justiça — e escrevê-los no relatório final, para o grupo saber se o
sistema generaliza e é honesto fora do corte de treino.

## ADDED Requirements

### Requirement: Desenho temporal consolidado

O relatório final SHALL incluir o desenho temporal — calibrar nas issues mais antigas e testar nas mais
recentes do mesmo repositório — reusando os resultados do `baselines` (70/30) e do `calibrator` (60/20/20)
no mesmo gabarito.

#### Scenario: Cada repositório avaliado

- **WHEN** o relatório final é gerado
- **THEN** cada repositório principal tem uma avaliação com `design: temporal`

### Requirement: Desenho entre repositórios

O passo SHALL medir o desenho `cross_repo`: treinar o calibrador num repositório e testar em outro, com
`trained_on` indicando o repositório de treino. A AUC SHALL ser a métrica primária (é robusta à taxa-base);
Brier e faixas SHALL ser reportados com a ressalva de que a taxa-base difere entre repositórios.

#### Scenario: Calibrado em um, testado em outro

- **WHEN** o calibrador é treinado no `microsoft/vscode` e testado no `microsoft/TypeScript`
- **THEN** o relatório traz `design: cross_repo`, `repo: microsoft/TypeScript` e `trained_on: [microsoft/vscode]`

### Requirement: Desenho prospectivo

O passo SHALL medir o desenho `prospective`: comparar as previsões congeladas do job diário (`mode: daily`
e `first_seen: true`) com o desfecho real de cada issue que fechou, sem retreinar o calibrador.

#### Scenario: Previsão congelada com desfecho

- **WHEN** uma issue avaliada como `daily` e `first_seen` fecha com desfecho `no_action` ou `action`
- **THEN** ela entra no conjunto do teste prospectivo com a previsão congelada

### Requirement: Robustez

O passo SHALL medir a robustez: reescrever uma amostra de issues com um LLM (mesmo conteúdo, texto melhor
elaborado), reavaliar no Jev e reportar `mean_shift`, `max_shift` e `band_changed` no bloco `robustness` do
`metrics.schema.json`.

#### Scenario: Issue reescrita

- **WHEN** uma issue é reescrita e reavaliada no Jev
- **THEN** o relatório registra o deslocamento médio de P(sem ação) e a fração que mudou de faixa

### Requirement: Justiça por tamanho do texto

O relatório final SHALL trazer métricas por tamanho do texto (`by_text_length`), com precisão e recall por
faixa de palavras, para mostrar se relatos curtos são punidos.

#### Scenario: Relato curto não é punido

- **WHEN** o relatório é gerado
- **THEN** cada avaliação traz precisão e recall por faixa de palavras do texto

### Requirement: Relatório consolidado

O passo SHALL gravar o relatório final em `docs/resultados/` como Markdown e como um documento válido pelo
`metrics.schema.json`, com os cinco desenhos medidos.

#### Scenario: Relatório válido

- **WHEN** o passo termina
- **THEN** o JSON gravado passa no `contracts/validate.py metrics`
