# Proposal

## Why

A proposta SAD v3 prevê uma avaliação final em cinco desenhos de teste — temporal, entre repositórios,
prospectivo, robustez e justiça — para dizer se o sistema (Jev + calibrador) funciona, generaliza e é
honesto fora do corte que já foi usado para treinar. Os contratos (`contracts/metrics.schema.json`) **já
definem o formato dos cinco** (`design: temporal|cross_repo|prospective`, `trained_on`, `by_text_length` e
o bloco `robustness`), mas só o temporal está implementado. Faltam o entre-repositórios, o prospectivo e a
robustez; a justiça já sai dentro das avaliações temporais, mas não consolidada. Sem essa avaliação, o
relatório final não tem como afirmar que o sistema generaliza além do que já foi medido.

## What Changes

- Novo módulo `evaluation/` que mede os cinco desenhos e escreve o relatório final:
  - **temporal** — reaproveita `baselines` (70/30) e `calibrator` (60/20/20);
  - **entre repositórios** (`cross_repo`) — calibra em um repositório e testa em outro;
  - **prospectivo** — previsões congeladas (`mode: daily`, `first_seen: true`) contra o desfecho real;
  - **robustez** — reescreve issues com um LLM (mesmo conteúdo, melhor escrita) e mede o deslocamento da nota;
  - **justiça** — métricas por tamanho do texto (consolidada a partir do `by_text_length` já existente).
- Relatório consolidado (Markdown + `metrics.json` no formato do contrato) em `docs/resultados/`.
- Sem mudança de contrato: o `metrics.schema.json` já cobre os cinco; o trabalho é implementar os desenhos
  que faltam e consolidar os resultados.

## Capabilities

### New Capabilities

- `avaliacao`: medir o sistema nos cinco desenhos de teste da avaliação final (temporal, entre
  repositórios, prospectivo, robustez e justiça) e escrevê-los no relatório.

### Modified Capabilities

(nenhuma)

## Impact

- Código: `evaluation/` (novo módulo) + `tests/evaluation/`.
- Dados: lê o branch `data`; a robustez faz chamadas a um LLM (DeepSeek) para reescrever e ao Jev para
  reavaliar.
- Documentação: `docs/resultados/` (relatório final consolidado).
- Custo: baixo — a robustez usa DeepSeek (reescrita de uma amostra) + Jev (reavaliação), ambos medidos.
