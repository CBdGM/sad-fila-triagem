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
| 03/12 | Calibrador ligado no job (fila de abertas) | este | "sem ação" 0 → **325** de 1.561 (21%) · revisão humana 1.561 → 1.236 | 552 em revisão humana (sem faixas) | 666 em revisão humana (sem faixas) | Primeira fila com faixas; `metrics.json` com 3 avaliações |
| 03/12 | Laya e LLM local (AUC no teste do `cal-1`) | este | Jev 0,826 · Laya 0,641 · TF-IDF 0,855 · qwen 14B 0,674 (amostra) | 0,565 · 0,476 · 0,658 · 0,604 | 0,613 · 0,515 · 0,699 · 0,404 (amostra) | Jev supera Laya e LLM local; TF-IDF segue à frente |

## 03/12 — Calibrador ligado no job

A montagem da fila aplica os artefatos de `calibrators/` (só biblioteca padrão; o job não instala numpy nem
scikit-learn). Rodada com os dados reais do branch `data` de 03/12, 5.239 abertas com previsão:

| | Antes (todas em revisão humana) | Depois |
|---|---|---|
| VS Code (1.561 abertas) | 1.561 revisão humana | 325 "provavelmente sem ação" · 1.236 revisão humana · 0 atenção |
| TypeScript (552) e Godot (666) | revisão humana, sem P | revisão humana, **com P** (ordenadas do menor P para o maior) |
| 4 secundários (2.460) | revisão humana | igual (sem calibrador) |
| `metrics.json → evaluations` | vazio | 3 avaliações (`jev+cal-1`, teste temporal do artefato) |
| `queue.json` | 2,30 MB | 2,99 MB (contribuições por item) |

**O que esperar:** no teste, a faixa "sem ação" do VS Code acertou 92%; nas 325 abertas, umas 26 devem
precisar de ação. **Pontos para o grupo decidir:** 182 das 325 têm severidade `high` ou `critical` segundo o
Jev (proposta: nunca pôr essas em "sem ação"); 320 das 325 têm motivo `needs_info` e, quando nenhuma resposta
do Jev passa de 50%, a evidência mostra a porcentagem baixa (ex.: "36% de chance de faltar informação").
Nenhuma escolha foi ajustada olhando a fila.

**Regra da severidade (medida, não aplicada):** no teste do VS Code, as `high`/`critical` da faixa "sem ação"
acertam 89% (176 de 197) e as `low`/`medium`, 94% (327 de 348). Tirando as `high`/`critical` da faixa, os erros
caem de 42 para 21 e a precisão sobe de 92% para 94%, mas o recall cai de 50% para 32%. Medido depois de ver o
teste; fica para o grupo decidir.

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

## 03/12 — Laya e LLM local

Comparação pedida pela proposta, no mesmo teste do calibrador `cal-1` (6 meses, 60/20/20), já com as 401 issues
do backfill (por isso o teste tem 2.021 / 94 / 307 issues em vez de 1.959 / 93 / 297, e o Jev muda um pouco).
Relatório: [baselines-locais-2026-12-03.md](baselines-locais-2026-12-03.md).

| AUC no teste | VS Code | TypeScript | Godot |
|---|---|---|---|
| Jev + regressão | **0,826** | 0,565 | 0,613 |
| Laya + regressão (mesmas 5 perguntas) | 0,641 | 0,476 | 0,515 |
| TF-IDF + regressão | 0,855 | 0,658 | 0,699 |
| Amostra (200 / 94 / 200 issues): Jev · LLM local `qwen2.5-coder:14b` zero-shot | 0,781 · 0,674 | 0,565 · 0,604 | 0,545 · 0,404 |

**Leitura:** o Jev ganha do Laya nos 3 repositórios e do LLM local no VS Code e no Godot; no TypeScript o LLM
local fica um pouco acima (0,604 contra 0,565), mas com só 94 issues os intervalos se sobrepõem por completo.
No Godot o LLM local fica abaixo do acaso (0,404). O TF-IDF continua o melhor em AUC.

**Limitações e escolhas (declaradas):**
- O `qwen2.5-coder:14b` foi escolhido depois de um teste rápido com 2 issues; o `glm-4.7-flash` foi descartado
  por levar 75 a 258 s por issue. Nenhum dos dois é o "LLM forte" da proposta; isso continua em aberto.
- O LLM local responde quase sempre os mesmos valores: 0,3 em 59% das issues e 0,2 em 24%. Isso limita a AUC
  dele. Nenhuma resposta inválida (494 de 494 em JSON válido).
- Amostra de 200 issues por repositório (semente 42) por causa do tempo: 6,4 s por issue no LLM local contra
  0,47 s no Laya.
- O Laya lê só os primeiros 512 tokens de cada issue; o Jev lê o texto inteiro.

