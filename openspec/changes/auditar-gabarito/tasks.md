# Tasks

## 1. Motivo identificável no resumo da Fase 0

- [x] 1.1 Constante `IDENTIFIABLE_REASONS` em `outcomes/rules.py`; verificar com teste
- [x] 1.2 `phase0_summary` calcula `identifiable` e `identifiable_pct`; verificar com teste
- [x] 1.3 `_report` mostra a linha "motivo identificável"; verificar com teste de CLI

## 2. Auditoria do gabarito (`outcomes/audit.py`)

- [x] 2.1 `audit(outcomes, *, issues, sample_size, seed)` mede o identificável, a distribuição de `reason` e o breakdown de `other`; verificar com testes
- [x] 2.2 Amostra determinística de `other` (semente 42, ordenada por número), limitada por `sample_size`; verificar com teste de determinismo e de teto
- [x] 2.3 Enriquecer a amostra com título quando houver `issues.jsonl`; verificar com teste

## 3. Linha de comando

- [x] 3.1 `python -m outcomes --audit` (com `--sample`) lê os arquivos locais sem rede e imprime a auditoria; verificar com teste de CLI
- [x] 3.2 Repositório sem `outcomes.jsonl` avisa e sai com código 1; verificar com teste

## 4. Documentação

- [x] 4.1 Seção "Desfechos (gabarito)" do README menciona `python -m outcomes --audit`

## Workflow follow-up

- Arquivar o change com `openspec archive auditar-gabarito` depois do merge.
