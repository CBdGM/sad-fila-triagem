## Context

O Jev responde perguntas sobre um estado de texto (`POST /v1/systemone` com `state` e `questions`). A chamada A manda a issue; a chamada B manda o cartão de escopo do projeto junto com a issue. O contrato de previsões já tem `answers.in_scope` e `provenance.calls[].call = "B"`, e o motivo `out_of_scope` já existe na fila. Falta o cartão, a pergunta e a medição.

## Goals / Non-Goals

**Goals:** cartão revisado por repositório; resposta `in_scope` para as issues do corte do `cal-1`; medir se o calibrador melhora com ela.

**Non-Goals:** mudar o job diário, o `predictions.jsonl` ou a fila (fica para o change de integração, se a medição aprovar); chamada C (duplicatas).

## Decisions

- **Estado da chamada B.** Texto único: `PROJECT SCOPE (<repo>):` + cartão + `ISSUE:` + `input_text`. Simples e no formato que o Jev já recebe.
- **Pergunta.** Uma só, tipo `noul`: "Is what this issue asks for (a fix, a change or a feature) within the scope of the project described above?". Versão `b1`; mudar o texto exige subir a versão, como em `q1`.
- **Rascunho por LLM, decisão humana.** O LLM só escreve um rascunho; o cartão vale depois que uma pessoa do grupo o aprova e ele é gravado no branch `data`. O rascunho fica fora do branch `data` até lá.
- **Fontes do rascunho.** README, CONTRIBUTING e, por repositório, as fontes oficiais de triagem listadas no código (`SOURCES`): templates de issue (`config.yml` com os redirecionamentos, pedido de funcionalidade, `lib_change` no TypeScript) e as páginas da wiki que eles citam (VS Code: Issues-Triaging; TypeScript: Design Goals, No-New-Utility-Types, FAQ). A primeira versão usava só README e CONTRIBUTING e ficou com metade do texto sobre regras de pull request; foi refeita depois da revisão.
- **Foco no assunto da issue.** O cartão não fala de pull request, processo, falta de informação nem duplicatas (outras perguntas e a chamada C cobrem isso), para `in_scope` medir algo novo.
- **Orientação do treino (escolha declarada).** Uma nota curta por repositório (`GUIDANCE`), escrita a partir das labels das recusas do **treino** do `cal-1` (nunca do teste), diz ao LLM quais tipos de recusa acontecem de fato (TypeScript: "Working as Intended", "Design Limitation"; VS Code: extensão, "as-designed", fora do roadmap). Vai fora dos documentos e só orienta o foco, não vira política.
- **Tamanho.** Pede até 220 palavras; se passar de 300, um segundo pedido só encurta (sem reenviar os documentos); o limite é conferido antes de gravar.
- **Entrada de terceiros.** README e CONTRIBUTING vão no pedido ao LLM delimitados como documento, com a instrução de tratá-los só como fonte de informação; cortados em 30 mil caracteres cada (a FAQ do TypeScript é maior e fica cortada). Sem ferramentas, sem execução de nada que venha deles.
- **Medição.** Mesmo corte 60/20/20 e mesma regressão do `cal-1`; variável nova `in_scope`. Métricas no teste: AUC com IC, Brier, faixa de 90% (precisão, recall, cobertura). Critério: só entra se a AUC subir em pelo menos um repositório sem cair nos outros, e sem piorar a faixa do VS Code.
- **Cache.** Respostas da chamada B em JSONL fora do repositório (retomável; só número, resposta e procedência, sem texto).

## Risks / Trade-offs

- Expectativa medida no treino: no Godot quase todas as recusas são bugs arquivados (130 das 132 do teste têm a label `archived`), não pedidos fora do escopo; o ganho esperado ali é pequeno. O maior ganho esperado é no TypeScript ("Working as Intended", "Not a Defect", "Design Limitation" em ~metade das recusas "other" do treino).

- Cartão ruim ou enviesado → a revisão humana e a medição pegam; o cartão é versionado.
- Ganho pequeno não justifica o custo extra no job (uma chamada a mais por issue) → o critério acima decide.
- Instrução escondida no README → tratada como dado no pedido; o texto final passa por revisão humana.
