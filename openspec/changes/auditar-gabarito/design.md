## Context

Ver `proposal.md` (Why). A Fase 0 já mediu a % "sem ação" e passou no portão; falta dar ao Back uma forma barata de auditar a qualidade do **motivo**. Hoje `outcomes/run.py` tem `phase0_summary` com a distribuição de `reason`, mas sem a fração "identificável" nem o detalhe do que cai em `other`.

Definição de **motivo identificável**: `reason ∈ {duplicate, needs_info, usage_question, out_of_scope}` — os mesmos valores que `queue.schema.json` permite exibir na fila. `other` é o catch-all e não conta.

## Goals / Non-Goals

**Goals:**
- Medir o motivo identificável e listar o que cai em `other`, sem rede, sobre os arquivos já gravados.
- Reaproveitar a taxonomia já fixada em `outcomes/rules.py` (constante nova `IDENTIFIABLE_REASONS`).
- Não mudar o job diário nem o contrato de dados.

**Non-Goals:**
- Ajustar `repos.yaml`/`rules.py` para melhorar o motivo (opção A × B do plano): fica para depois dos achados.
- Mudar a taxonomia de `reason` (novo valor como `wont_fix`/`spam`): é mudança de contrato, fora deste change.
- Buscar dados novos no GitHub: a auditoria só lê o que já está em `data/`.

## Decisions

**Funções puras em `outcomes/audit.py`.** `audit(outcomes, *, issues, sample_size, seed) -> dict`, sem rede nem arquivo, como `rules.classify`. O CLI imprime; a função não imprime.

**Amostra por semente.** `random.Random(42).sample(ordenadas, k)` sobre as issues `other` ordenadas por `(number, closed_at)`, para inspeção manual reprodutível (mesmo padrão de "semente 42" dos experimentos). O tamanho vem de `--sample` (padrão 10).

**Reaproveitar o `--repo`/`--config`/`--data-dir` do CLI.** `--audit` é uma flag do `python -m outcomes` que desvia para a leitura local antes de criar a sessão do GitHub, então não há custo de token nem de rate limit.

**`IDENTIFIABLE_REASONS` em `rules.py`.** Fica junto da taxonomia de motivos; `phase0_summary` e `audit` importam daí para não divergirem.

## Risks / Trade-offs

- [Amostra não é o diagnóstico completo] → É só um ponto de partida para o Back abrir as issues `other` e decidir o mapeamento; a decisão A × B continua manual.
- [Leitura de `issues.jsonl` para o título é opcional] → Sem `issues.jsonl`, a amostra sai com `title: null`, mas o resto da auditoria continua.

## Open Questions

- Depois dos achados sobre o branch `data`, decidir entre manter os 4 motivos (opção A) ou ampliar a taxonomia (opção B, que exige nova `schema_version`).
