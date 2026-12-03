## Decisions

**Só fechadas novas e antigas são ignoradas.** Abertas sempre entram (a fila precisa delas). Issues já conhecidas continuam sendo atualizadas, para o histórico não ficar com estado velho. A janela é a mesma da primeira coleta (`first_run.closed_months`), contada a partir do início da execução.

**Não apagar o que já entrou.** `outcomes.jsonl` é só-acrescenta pelo contrato; apagar os desfechos das ~11.000 issues antigas violaria a regra e a auditoria. Ficam como histórico; quem precisa da janela de 6 meses filtra por `closed_at` (a ferramenta `--audit` do gabarito pode ganhar esse filtro).

**Issue que reabre.** Uma issue antiga ignorada que for reaberta volta como aberta e entra normalmente.

## Risks / Trade-offs

- [Issue fechada antiga que importa para a avaliação] → fora da janela por definição da proposta (o histórico de 6 meses é a avaliação principal).
