## 1. Avaliador

- [x] 1.1 `evaluator/scope.py`: cartão (`scope.md`, até 300 palavras, hash), estado da chamada B e corte por tamanho
- [x] 1.2 `evaluator/run.py`: chamada B junto com a A, reaproveitando a A já gravada; B que falha não para o job
- [x] 1.3 Testes: linha com A e B, reaproveitamento, falha da B, idempotência, cartão novo, cartão grande

## 2. Calibrador, fila e auditoria

- [x] 2.1 `in_scope` nas variáveis (`jev+escopo`, `auto`), `cal-2`, motivo e evidência `out_of_scope`, média quando falta
- [x] 2.2 Treino junta o `in_scope` gravado depois e grava o hash do cartão no artefato
- [x] 2.3 Fila ignora `in_scope` de outro cartão; auditoria inclui o cartão na chave
- [x] 2.4 Contrato do calibrador e testes

## 3. Dados e resultado

- [x] 3.1 Gravar a chamada B do histórico a partir do cache da medição e completar as que faltam com o backfill
- [x] 3.2 Chamada B nas abertas dos 3 principais
- [x] 3.3 Retreinar (`cal-2`), comparar com `cal-1` nos mesmos dados e na fila; registrar no histórico
