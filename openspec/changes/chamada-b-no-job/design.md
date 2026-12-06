## Context

O contrato de `predictions.jsonl` já tinha `answers.in_scope`, `provenance.calls[].call = "B"` e `versions.scope_card_sha256`. A chave de idempotência do contrato é repo, número, hash do texto e `versions` inteiro, então uma linha com o cartão é diferente da linha só com a A.

## Decisions

- **Uma linha com A e B.** A previsão com B repete as respostas da A (copiadas da linha anterior, com a procedência original da A) e acrescenta `in_scope` e a procedência da B. Alternativa descartada: perguntar a A de novo junto com a B, que custaria o dobro e mudaria as respostas congeladas (o Jev varia até 0,04).
- **`first_seen` não muda.** A primeira previsão de cada issue continua sendo a que conta no teste prospectivo. Issue nova no job já nasce com A e B na mesma linha.
- **Treino.** `baselines.data.load_repo` usa a primeira previsão de backfill (como antes) e junta o `in_scope` da linha posterior com o mesmo texto e versões. O treino com `in_scope` recusa rodar se faltar a B em alguma issue de treino (rodar o backfill antes).
- **Ausência na fila.** Issue aberta ainda sem B (ou com B de outro cartão) recebe a média do treino em `in_scope`: o calibrador vira, para ela, o modelo só da A com o mesmo intercepto. Não vai para revisão humana sem P.
- **Histórico vindo do cache.** As 12.115 respostas da chamada B medidas em 04/12 (cache local da medição) são gravadas como linhas de backfill, com `request_id`, latência e tokens reais de cada chamada. O cartão é o mesmo (hash conferido), então refazer as chamadas custaria US$ 0,68 e trocaria as respostas medidas por outras.
- **Versão.** `cal-2` porque as variáveis mudam. O módulo `evaluation/` (avaliação final) continua medindo só com as 5 variáveis da A; re-rodar a avaliação com `cal-2` fica fora deste change.

## Risks

- A B soma cerca de 0,3 s por issue no job (no máximo 200 por repositório por dia): até ~3 minutos a mais.
- Se o cartão mudar, o hash muda e as abertas são perguntadas de novo aos poucos (teto diário); enquanto isso, elas usam a média.
