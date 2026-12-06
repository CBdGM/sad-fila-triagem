# cartao-de-escopo Specification

## Purpose

Dar ao Jev, na chamada B, um cartão curto e revisado do que cada projeto aceita, para estimar se uma issue está fora do escopo, e medir essa pergunta antes de colocá-la no job.

## Requirements

### Requirement: Cartão de escopo revisado

Cada repositório avaliado com a chamada B SHALL ter um cartão de escopo de até 300 palavras em `data/<owner__nome>/scope.md`, dizendo o que o projeto faz e o que não aceita. O cartão SHALL ser aprovado por uma pessoa do grupo antes de ser gravado; um rascunho gerado por LLM MUST NOT ser usado sem essa aprovação.

#### Scenario: Rascunho não aprovado
- **WHEN** existe só o rascunho gerado pelo LLM
- **THEN** a chamada B não roda para aquele repositório

#### Scenario: Limite de tamanho
- **WHEN** o cartão tem mais de 300 palavras
- **THEN** ele é recusado com uma mensagem dizendo o tamanho

### Requirement: Entrada de terceiros como dado

O rascunho SHALL ser pedido com o README e o CONTRIBUTING delimitados como documento de referência, com a instrução de usá-los só como fonte de informação. O pedido MUST NOT dar ferramentas ao LLM.

#### Scenario: Instrução escondida no README
- **WHEN** o README contém um texto dirigido ao modelo
- **THEN** o texto segue dentro do bloco de documento, e o cartão ainda passa pela revisão humana

### Requirement: Chamada B medida antes de entrar

A pergunta `in_scope` (versão `b1`) SHALL ser medida no mesmo corte e com as mesmas métricas do calibrador `cal-1`, comparando o calibrador com e sem `in_scope`. Ela SHALL entrar no job só se a AUC subir em pelo menos um repositório sem cair nos outros e sem piorar a faixa "sem ação" do VS Code.

#### Scenario: Sem melhora
- **WHEN** a AUC com `in_scope` não sobe em nenhum repositório
- **THEN** o resultado é registrado no histórico e o job não muda
