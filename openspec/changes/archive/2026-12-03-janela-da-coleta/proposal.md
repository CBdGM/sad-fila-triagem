## Why

A primeira coleta traz só as fechadas dos últimos `first_run.closed_months` meses, mas a coleta incremental grava toda issue atualizada desde o cursor, de qualquer idade. Em 29/11, uma mudança em massa no microsoft/vscode (label nova em issues antigas) fez o job gravar ~11.000 issues fechadas de 2022 a 2025: o `outcomes.jsonl` do VS Code foi de ~7 mil para ~16 mil "sem ação", distorcendo análises do gabarito, e o branch `data` foi de 73 para 83 MB.

## What Changes

- Na coleta incremental, uma issue **fechada** que ainda não está em `issues.jsonl` e cujo `closed_at` é anterior à janela (`first_run.closed_months` meses antes da execução) é ignorada.
- Continuam entrando: issues abertas de qualquer idade, issues já conhecidas (para manter o histórico atualizado) e fechadas recentes.
- O resumo da coleta informa quantas foram ignoradas.
- As ~11.000 issues já gravadas **ficam**: `outcomes.jsonl` só acrescenta, então apagar os desfechos quebraria o contrato. Análises que dependem da janela filtram por `closed_at`.

## Capabilities

### New Capabilities

(nenhuma)

### Modified Capabilities

- `coleta-de-issues`: janela também na coleta incremental para fechadas novas.

## Impact

- `collector/collect.py`, `collector/__main__.py`, testes, README.
- Nenhum contrato muda.
