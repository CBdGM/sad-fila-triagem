## Why

As 5 perguntas da chamada A quase não separam as recusas do TypeScript (AUC 0,57 no teste) e do Godot (0,61): muitas são decisões de projeto ("não é algo que o projeto faz"), que nenhuma pergunta atual capta. A proposta SAD v3 prevê para isso o cartão de escopo por repositório e a chamada B do Jev ("o pedido está dentro do escopo descrito?"), na Fase 4, com a regra de que só entra se melhorar as métricas da Fase 1.

Card do Back "[Back] Cartão de escopo por repositório + chamada B".

**Ordem trocada em relação à proposta (declarado):** a proposta põe as duplicatas (chamada C) antes do escopo. Fazemos o escopo primeiro porque é mais simples (não precisa de embeddings nem de busca de candidatas) e mira a maior fraqueza medida (TypeScript).

## What Changes

- Cartão de escopo dos 3 repositórios principais (VS Code, TypeScript, Godot): até 300 palavras sobre o que o projeto faz e o que não aceita. Um LLM (Claude API) escreve um rascunho a partir do README e do CONTRIBUTING; **uma pessoa do grupo revisa e aprova**; o texto aprovado fica em `data/<owner__nome>/scope.md` no branch `data` (como já preveem a proposta e `contracts/README.md`).
- Pergunta da chamada B em `evaluator/questions.py` (`SCOPE_QUESTIONS`, versão `b1`), separada das perguntas da chamada A (`q1` não muda).
- O cliente do Jev ganha uma chamada genérica (estado + perguntas + rótulo da chamada), reaproveitando as repetições e a procedência da chamada A, que continua igual.
- Experimento `python -m experimentos.escopo` (não muda o job nem `predictions.jsonl`):
  - `rascunho`: baixa README e CONTRIBUTING e pede o rascunho do cartão;
  - `perguntar`: faz a chamada B nas issues de treino, calibração e teste do corte do `cal-1`, com cache retomável;
  - `medir`: compara, no mesmo corte, o calibrador só com o Jev e com o Jev + `in_scope`, e grava o relatório em `docs/resultados/`.
- Se melhorar, a chamada B entra no job num change separado (card "[Integração] Chamadas B e C no job").

## Capabilities

### New Capabilities

- `cartao-de-escopo`: cartão de escopo por repositório (rascunho, revisão humana, versionamento) e a medição da chamada B.

### Modified Capabilities

(nenhuma; o job diário e a chamada A não mudam)

## Impact

- Código: `evaluator/jev.py` (chamada genérica), `evaluator/questions.py` (`SCOPE_QUESTIONS`), `experimentos/escopo.py`, testes.
- Dados: 3 arquivos `scope.md` no branch `data`, escritos só depois da revisão.
- Custo: rascunhos com a Claude API (centavos); chamada B em ~9.700 issues (~15 milhões de tokens do Jev, perto de US$ 0,65).
- Segurança: chaves só no `.env`; README e CONTRIBUTING são texto de terceiros e entram no pedido ao LLM como dados, nunca como instruções, e o cartão só é usado depois da revisão humana; o texto das issues é o `input_text` já redigido.
