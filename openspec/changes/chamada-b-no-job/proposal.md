## Why

A chamada B (cartão de escopo + issue → `in_scope`) foi medida no change `escopo-chamada-b` e passou no critério combinado: no VS Code a AUC sobe de 0,826 para 0,835 e a faixa "sem ação" pega 555 issues no teste em vez de 497, com quase a mesma precisão. Os cartões foram aprovados e estão em `data/<repo>/scope.md`. Falta ela rodar no job e entrar no calibrador da fila.

Card da Integração "[Integração] Chamadas B e C no job" (a parte B; a C depende da Fase 4 do Back).

## What Changes

- O avaliador faz a chamada B nos repositórios que têm cartão de escopo, junto com a A, e grava as duas na mesma linha de `predictions.jsonl` (`answers.in_scope`, `provenance.calls` com A e B, `versions.scope_card_sha256`), como o contrato já previa.
- Issue que já tem a chamada A para o mesmo texto e versões não é perguntada de novo: a linha nova reaproveita as respostas e a procedência da A e só faz a B. Assim a B do histórico e das abertas entra sem repetir a A.
- Se a B falhar, uma issue que acabou de ter a A grava só a A; a B fica para a próxima execução. O job não para por causa da B.
- Calibrador `cal-2` = `cal-1` + `in_scope` nos repositórios com cartão (VS Code, TypeScript, Godot). O artefato guarda o hash do cartão; na fila, `in_scope` de outro cartão, ou ausente, entra com a média do treino (contribuição zero). Novo motivo na fila: `out_of_scope`, com evidência.
- A auditoria passa a incluir o cartão na chave de previsão repetida (a linha com B não é uma repetição da linha só com A).
- O treino junta o `in_scope` gravado depois à primeira previsão de backfill da issue (a A congelada continua a mesma).
- O histórico de treino recebe a chamada B a partir do cache da medição de 04/12 (mesmos cartões, mesmas respostas medidas), com a procedência real de cada chamada.

## Capabilities

### New Capabilities

(nenhuma)

### Modified Capabilities

- `perguntas-ao-jev`: chamada B junto com a A, reaproveitando a A.
- `calibrador`: variável `in_scope` (`cal-2`) e motivo "fora do escopo".
- `auditoria-dos-dados`: chave de previsão repetida inclui o cartão de escopo.

## Impact

- Código: `evaluator/` (novo `scope.py`, `run.py`), `calibrator/` (`features`, `predict`, `train`, `__main__`, `VERSION`), `baselines/data.py`, `publisher/build.py`, `audit/checks.py`, `experimentos/escopo.py` (reaproveita o estado e o corte do avaliador).
- Contrato: `calibrator.schema.json` aceita `in_scope` em `features` e `data.scope_card_sha256`.
- Custo: uma chamada a mais por issue nos 3 principais (cerca de 0,3 s e 750 tokens); o Jev passa de ~US$ 0,33 para ~US$ 0,70 por mês.
- Job: sem mudança no workflow; a B roda dentro do passo do Jev.
