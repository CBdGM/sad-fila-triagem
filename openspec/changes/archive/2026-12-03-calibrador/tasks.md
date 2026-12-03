# Tasks

- [x] 1.1 Contrato `calibrator.schema.json`, exemplo e validador
- [x] 1.2 `calibrator/data.py`: conjunto na janela e partes treino/calibração/teste no tempo; verificar com testes
- [x] 1.3 `calibrator/model.py`: treino, artefato JSON, carga validada e previsão sem scikit-learn; verificar que a previsão do JSON bate com a do scikit-learn
- [x] 1.4 `calibrator/cuts.py`: limite inferior de Wilson e escolha dos cortes; verificar com casos conhecidos e faixas vazias
- [x] 1.5 Motivo, contribuições e evidência no formato do `queue.json`; verificar com testes e com o contrato
- [x] 1.5b Recalibração de Platt com salvaguardas (inclinação > 0, mínimo de 100 issues, só se melhora na validação); verificar com testes e sabotagens
- [x] 1.6 `calibrator/evaluate.py`: métricas no formato do `metrics.schema.json`; verificar com testes
- [x] 2.1 `python -m calibrator` com artefatos, relatório e métricas
- [x] 2.2 Treinar com os dados reais e registrar o relatório em `docs/resultados/`
- [x] 2.3 README

## Workflow follow-up

- Arquivar o change depois do merge.
