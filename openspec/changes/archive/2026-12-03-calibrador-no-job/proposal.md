## Why

O calibrador `cal-1` (PR #28) já transforma as respostas do Jev em P(sem ação), faixa e motivo, mas a fila publicada continua com tudo em "revisão humana" e o `metrics.json` vazio. O card "[Integração] Ligar o calibrador no job" pede a fila com as três faixas, motivo e evidência, e as métricas do calibrador publicadas.

## What Changes

- A publicação (`python -m publisher`) carrega o artefato `calibrators/<owner__nome>.json` de cada repositório (validado pelo contrato) e calcula, para cada aberta com previsão, P(sem ação), faixa, motivo, contribuições e evidência.
- Repositório sem artefato, ou previsão feita com versões diferentes das do artefato (modelo do Jev, perguntas, limpeza), continua em "revisão humana" com P nulo, como hoje.
- Ordem da fila: "atenção primeiro" (severidade, depois data), "revisão humana" ordenada pela chance de precisar de ação (menor P primeiro), "provavelmente sem ação" (maior P primeiro).
- `repos[].calibrator` passa a ser a versão do calibrador (`cal-1`).
- `metrics.json` passa a trazer uma avaliação por repositório, tirada do artefato (métricas no teste temporal do treino).
- A previsão do calibrador deixa de depender do scikit-learn e do numpy, que o job não instala: o caminho de previsão usa só a biblioteca padrão.

## Capabilities

### New Capabilities

(nenhuma)

### Modified Capabilities

- `publicacao-da-fila`: faixas e ordem a partir do calibrador; métricas publicadas.

## Impact

- `publisher/build.py`, `publisher/__main__.py`, `calibrator/` (separação treino × previsão), `baselines/features.py` (import do numpy só onde é usado), testes, README.
- Nenhum contrato muda. O job não muda (o `montar` já faz checkout do `main`, onde estão os artefatos).
