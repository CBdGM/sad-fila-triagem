## Decisions

**Artefato no `main`, não no `data`.** Os artefatos são pequenos (~2 KB), versionados e revisados em PR; o job de montagem já faz checkout do `main`. Treinar de novo = rodar `python -m calibrator` e abrir PR.

**Previsão sem dependências pesadas.** O job instala só `requirements.txt` (sem scikit-learn nem numpy). A previsão vai para `calibrator/predict.py`, só com a biblioteca padrão e a validação do contrato; o treino continua em `calibrator/model.py`. O `import numpy` dos sinais de texto passa a ser feito só na função que precisa dele.

**Versões precisam bater.** Se a previsão do Jev foi feita com modelo, perguntas ou limpeza diferentes das do artefato, o calibrador não se aplica a ela (a escala das respostas pode mudar); a issue fica em revisão humana com P nulo.

**Ordem.** O contrato fixa "atenção" (severidade, depois data) e "sem ação" (maior P). Para a revisão humana, que o contrato não fixa, menor P primeiro (mais provável de precisar de ação), depois severidade e data; sem P, no fim da faixa. É a forma de a fila priorizar mesmo onde o calibrador não tem segurança para carimbar uma faixa.

**Métricas.** `metrics.json → evaluations[]`: uma entrada por repositório com `design: temporal`, `model: jev+cal-1`, `n` = tamanho do teste, AUC, precisão, recall, cobertura e Brier, tiradas do artefato. Cortes e precisão-alvo ficam no próprio artefato: o `metrics.schema.json` não tem campo para eles e não vale mudar o contrato só por isso.

## Risks / Trade-offs

- [Artefato desatualizado em relação aos dados] → as métricas publicadas são as do treino; retreinar periodicamente fica a cargo de quem cuida do calibrador.
- [Artefato inválido] → a publicação falha (como qualquer arquivo fora do contrato) e o site anterior continua.
