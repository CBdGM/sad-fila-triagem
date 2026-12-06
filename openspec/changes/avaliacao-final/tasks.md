# Tasks

## 1. Estrutura do módulo `evaluation/`

- [ ] 1.1 Criar o pacote `evaluation/` (`__init__.py` e `__main__.py` com os subcomandos `cross-repo`, `prospective`, `robustness` e `report`); verificar que `python -m evaluation --help` lista os subcomandos
- [ ] 1.2 Criar `evaluation/data.py` reusando `calibrator.data.load`/`split` para os 3 repositórios; verificar com teste que as partes 60/20/20 batem com as do `cal-1`

## 2. Temporal e justiça (reuso)

- [ ] 2.1 Reusar `calibrator.train.train_repo` para gerar as entradas `design: temporal` (modelo `jev+cal-1`, já com `by_text_length`); verificar com teste que a entrada passa no `metrics.schema.json`
- [ ] 2.2 Confirmar que `by_text_length` (justiça) sai em cada avaliação temporal; verificar com teste que há precisão/recall por faixa de palavras

## 3. Entre repositórios (cross-repo)

- [ ] 3.1 `evaluation/cross_repo.py`: treinar o calibrador no repositório A e avaliar no teste do B, nos 6 pares dirigidos, gravando `trained_on`; verificar com teste que os 6 pares geram `design: cross_repo` com `trained_on` correto
- [ ] 3.2 Reportar AUC como métrica primária e Brier/faixas com a ressalva de taxa-base; verificar com teste que a saída passa no contrato

## 4. Prospectivo

- [ ] 4.1 `evaluation/prospective.py`: carregar as previsões `daily` + `first_seen: true` e cruzar com `outcomes.jsonl` (label `no_action`/`action`); verificar com teste que só entram previsões congeladas com desfecho
- [ ] 4.2 Aplicar o `cal-1` do repositório à previsão congelada e medir AUC/Brier/faixas com intervalo de confiança; verificar com teste que a entrada `design: prospective` passa no contrato

## 5. Robustez

- [ ] 5.1 `evaluation/robustness.py`: cliente DeepSeek de reescrita (via `requests`, `DEEPSEEK_API_KEY` do `.env`), com o texto da issue tratado como dado; verificar com teste (mocked) que o pedido monta o prompt de reescrita e lê a resposta
- [ ] 5.2 Reescrever 50 issues por repositório (semente 42), reavaliar no Jev, aplicar o `cal-1` e medir `mean_shift`/`max_shift`/`band_changed`; verificar com teste que as métricas saem no bloco `robustness` e o cache é retomável

## 6. Relatório consolidado

- [ ] 6.1 `evaluation/report.py`: consolidar os cinco desenhos num `metrics.json` válido + Markdown em `docs/resultados/`; verificar que `contracts/validate.py metrics` passa
- [ ] 6.2 Rodar `python -m evaluation --data-dir ../sad-fila-data/data` e confirmar que os cinco resultados aparecem escritos no relatório

## Workflow follow-up

- Arquivar o change com `openspec archive avaliacao-final` depois do merge.
