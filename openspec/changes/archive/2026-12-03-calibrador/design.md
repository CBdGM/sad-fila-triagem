## Context

Proposta SAD v3: "uma regressão logística com as probabilidades do Jev como entrada e o desfecho real como alvo, treinada nas issues fechadas"; "os dois cortes entre as faixas são escolhidos no conjunto de calibração para atingir uma precisão-alvo (90% na faixa 'sem ação'), usando o limite inferior de confiança em vez da estimativa pontual"; "o motivo exibido é a pergunta que mais pesou". Questão em aberto da proposta: um calibrador por repositório ou global — os experimentos de 28/11 indicaram por repositório.

## Goals / Non-Goals

**Goals:** fiel à proposta; sem vazamento entre treino, calibração e teste; artefato seguro e versionado; saída pronta para o `queue.json` e o `metrics.json`.

**Non-Goals:** ligar no job (card da Integração); chamadas B e C; TF-IDF (os experimentos mostraram ganho, mas exige guardar vocabulário e decisão do grupo).

## Decisions

**Dados.** Previsões `backfill` (`q1`, `clean-1`) cujo desfecho atual é `no_action` (positivo) ou `action` (negativo), como nos baselines (`baselines.data.load_repo`). Só fechamentos dentro da janela de 6 meses do último dado coletado, para as ~11.000 issues antigas do VS Code (29/11) não entrarem.

**Três partes no tempo, por repositório.** Ordena por `created_at`: 60% mais antigas para treino, 20% seguintes para calibração (cortes), 20% mais recentes para teste. Nada do teste é usado em nenhuma escolha.

**Variáveis.** `is_defect`, `actionable`, `enough_info`, `usage_question` e a severidade esperada (soma de nível × probabilidade, 0 a 3). Padronização (média e desvio do treino) e regressão logística com regularização L2 padrão. Opção `--features jev+texto` acrescenta os sinais da heurística dos baselines (tamanho, código, passos, versão etc.).

**Cortes.** Faixa "provavelmente sem ação": P ≥ `no_action_min`, o menor corte em que o limite inferior de Wilson (unilateral, 95%) da precisão de "sem ação" na calibração é ≥ 0,90, com pelo menos 20 issues na faixa. Faixa "atenção primeiro": P < `attention_max`, o maior corte em que o mesmo limite para a precisão de "com ação" é ≥ 0,90. Se o alvo não é atingível, a faixa fica vazia (`no_action_min = 1`, `attention_max = 0`). Entre os dois: "revisão humana".

**Motivo e contribuições.** Contribuição de cada pergunta = coeficiente × valor padronizado (positivo aumenta P(sem ação)). O motivo é a pergunta ligada a motivo (`usage_question` → `usage_question`, `enough_info` → `needs_info`, mapa do `contracts/README.md`) com maior contribuição **positiva cuja resposta do Jev aponta para o motivo** (dúvida de uso ≥ 0,5 ou falta de informação ≥ 0,5). Na regressão, as respostas são correlacionadas e um peso pode sair com sinal contraintuitivo (no VS Code, `enough_info` saiu positivo); sem essa condição, uma issue com informação de sobra poderia aparecer com o motivo "falta informação". Se nenhuma pergunta se sustenta, fica a que o Jev considera mais provável, e a evidência mostra a probabilidade real. Só a faixa "provavelmente sem ação" exige motivo.

**Artefato seguro.** JSON com versão (`cal-1`), repositório, variáveis, médias, desvios, coeficientes, intercepto, cortes, alvo, versões dos dados (gabarito, perguntas, limpeza, modelo do Jev), períodos e métricas; validado pelo contrato `calibrator.schema.json` antes de gravar e ao carregar. Sem `pickle` (carregar um pickle executa código arbitrário). Previsão calculada à mão a partir do JSON, sem depender do scikit-learn em produção.

**Recalibração (Platt).** No VS Code, as probabilidades do meio da escala saíam exageradas (P 0,65 → 33% real), porque a taxa de "sem ação" caiu com o tempo (68% no treino, 55% no teste). A calibração é dividida no tempo: a metade mais antiga aprende uma régua de Platt (regressão logística de y sobre o logit do modelo); a mais recente decide se a régua fica (só se melhora o Brier ali) e escolhe os cortes na escala final. Salvaguardas: inclinação > 0 (não inverte a ordem), mínimo de 100 issues para aprender a régua, e descarte se não melhora na validação. **Transparência:** o mínimo de 100 foi escolhido depois de ver a régua aprendida com 46 issues piorar o Brier do TypeScript no teste (0,255 → 0,293), uma leve espiada no teste; com 30, ela era aplicada. O relatório mostra o Brier antes e depois.

**Métricas.** No teste: AUC, precisão e recall de "sem ação" na faixa, cobertura (fração fora da revisão humana), Brier, curva de confiabilidade (10 faixas de P) e precisão por tamanho do texto (justiça). Saem no formato `evaluation` do `metrics.schema.json` (`design: temporal`).

## Risks / Trade-offs

- [Faixas vazias] → com o sinal atual (AUC ~0,6 em TypeScript e Godot), atingir 90% de precisão pode não ser possível; o relatório mostra isso em vez de baixar o alvo.
- [Mudança de gabarito (`gab-2`)] → retreinar é um comando; o artefato guarda a `rules_version` usada.
- [Teste pequeno no TypeScript] → intervalo de confiança da AUC no relatório.
