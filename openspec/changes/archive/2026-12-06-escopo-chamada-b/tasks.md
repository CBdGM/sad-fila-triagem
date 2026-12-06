# Tasks

- [x] 1.1 `evaluator/jev.py`: chamada genérica (estado, perguntas, rótulo da chamada) com as mesmas repetições e procedência; a chamada A continua igual; testes
- [x] 1.2 `evaluator/questions.py`: `SCOPE_QUESTIONS` (versão `b1`); teste do formato
- [x] 2.1 `experimentos/escopo.py rascunho`: templates de issue e wiki oficiais (fontes em `SOURCES`) e notas do treino (`GUIDANCE`), rascunho com a Claude API, entrada de terceiros tratada como dado; testes do pedido e do limite de palavras
- [x] 2.2 Revisão humana dos 3 cartões e gravação em `data/<repo>/scope.md` no branch `data` (commit `a8986ee`, aprovados em 04/12)
- [x] 3.1 `experimentos/escopo.py perguntar`: chamada B nas issues do corte do `cal-1`, cache retomável; teste do estado montado
- [x] 3.2 `experimentos/escopo.py medir`: Jev contra Jev + `in_scope`, mesmo corte e métricas do `cal-1`; relatório em `docs/resultados/`
- [x] 3.3 Registrar no `historico.md` (antes → depois) e decidir pelo critério do design: entra

## Workflow follow-up

- Arquivar o change depois do merge.
- Se aprovado: change de integração para a chamada B no job.
