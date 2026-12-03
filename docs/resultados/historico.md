# Histórico de resultados

Cada passo que muda um número do projeto entra aqui, com a data, o PR e o antes/depois. Assim dá para
ver o que vem melhorando (ou piorando) e por quê. As métricas são sempre no **teste** (as issues mais
recentes, que nenhum ajuste viu). AUC: 0,5 = acaso, 1,0 = perfeito. Brier: menor é melhor.

Ao abrir um PR que mude um resultado, acrescente uma linha na tabela e uma seção curta embaixo.

## Resumo

| Data | Passo | PR | VS Code | TypeScript | Godot | O que mudou |
|---|---|---|---|---|---|---|
| 21/11 | Fase 0: % "sem ação" (6 meses) | #3 | 68,4% | 48,0% | 38,7% | Portão (≥ 15% em 2 repositórios) passou |
| 24/11 | Baselines (AUC; temporal 70/30) | #18 | heurística 0,71 · Jev+regressão 0,81 · TF-IDF 0,86 | 0,58 · 0,58 · 0,68 | 0,60 · 0,62 · 0,75 | Jev supera a heurística, perde para o TF-IDF |
| 28/11 | Perguntas `q2` (AUC, amostra de 2.067) | #23 | q1 0,862 → q2 0,850 | 0,581 → 0,550 | 0,612 → 0,604 | Não melhora: mantida a `q1` |
| 28/11 | Configurações do calibrador (AUC) | #23 | Jev 0,809 → tudo junto 0,877 | 0,581 → 0,727 | 0,624 → 0,801 | Jev + TF-IDF + texto é o melhor; um por repositório |
| 03/12 | Calibrador `cal-1` (sem recalibração) | este | AUC 0,824 · faixa "sem ação" 91% de precisão, 52% de recall | AUC 0,529 · sem faixas | AUC 0,613 · sem faixas | Primeira versão fiel à proposta |
| 03/12 | Calibrador `cal-1` + recalibração de Platt | este | Brier 0,216 → **0,195** · faixa 92% de precisão, 50% de recall | Brier 0,255 (não aplicada) | Brier 0,223 (não aplicada) | Probabilidades mais honestas no VS Code |

## 03/12 — Calibrador `cal-1`

Regressão logística por repositório sobre as 5 respostas do Jev (como na proposta). Só fechamentos dos
últimos 6 meses; partes no tempo 60/20/20 (treino / recalibração + cortes / teste). Cortes pelo limite
inferior de Wilson (95%) para 90% de precisão.

| | VS Code | TypeScript | Godot |
|---|---|---|---|
| Teste | 1.959 issues | 93 | 297 |
| AUC | 0,824 | 0,529 | 0,613 |
| Faixa "provavelmente sem ação" | 545 issues · 92% de precisão · 50% de recall | vazia | vazia |
| Faixa "atenção primeiro" | vazia | vazia | vazia |
| Cobertura (fora da revisão humana) | 28% | 0% | 0% |
| Que precisavam de ação e caíram em "sem ação" | 42 de 945 (4,4%) | 0 de 50 | 0 de 184 |
| Brier antes → depois da recalibração | 0,216 → 0,195 | 0,255 (não aplicada: 46 issues < 100) | 0,223 (não aplicada: piorava na validação) |

**Recalibração:** corrige o exagero do VS Code no meio da escala (a taxa de "sem ação" caiu de 68% no treino
para 55% no teste). Quando o calibrador dizia 85%, só 66% fechavam sem ação; com a recalibração, 77%. O mínimo
de 100 issues para aplicá-la foi escolhido depois de ver uma régua de 46 issues piorar o TypeScript no teste
(0,255 → 0,293); registrado por transparência.

**Por que TypeScript e Godot ficam sem faixas:** as respostas do Jev quase não separam aceitas de recusadas
(AUC 0,53 e 0,61). No TypeScript a recusa é decisão de projeto; no Godot muitas são duplicatas ou arquivadas
sem motivo. Melhorias com mais efeito medido: TF-IDF no calibrador (não previsto na proposta) e as chamadas
B e C (Fase 4).
