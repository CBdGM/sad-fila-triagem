# Calibrador (2026-12-04)

Gerado por `python -m calibrator` (variáveis: `jev`). Regressão logística por repositório sobre as respostas do Jev (chamada A, `q1`), como na proposta. Partes no tempo: 60% mais antigas = treino, 20% seguintes = calibração (a metade mais antiga aprende a recalibração de Platt, a mais recente escolhe os cortes), 20% mais recentes = teste. Só fechamentos `no_action`/`action` dentro da janela de 6 meses.

Cortes: faixa **provavelmente sem ação** a partir do menor P em que o limite inferior de Wilson (95%) da precisão de "sem ação" na calibração é ≥ 90%; faixa **atenção primeiro** abaixo do maior P com a mesma regra para "com ação". Faixa sem corte possível fica vazia.

## microsoft/vscode

Treino 6065 (2015-12-01 a 2026-08-16) · calibração 2022 · teste 2021 (2026-10-05 a 2026-12-03)

| Métrica no teste | Valor |
|---|---|
| AUC | 0.826 |
| Precisão da faixa "sem ação" | 94% |
| Recall de "sem ação" | 46% |
| Precisão da faixa "atenção" (com ação) | — |
| Cobertura (fora da revisão humana) | 25% |
| Brier (menor é melhor) | 0.195 (sem recalibração: 0.213) |

Recalibração de Platt aprendida em 1011 issues: inclinação 1.013, intercepto -0.268.

Cortes: atenção se P < **0.000**, sem ação se P ≥ **0.857**. Faixas no teste: atenção 0, revisão humana 1524, sem ação 497.

| Variável | Coeficiente (padronizado) |
|---|---|
| actionable | -1.161 |
| is_defect | -0.738 |
| enough_info | +0.559 |
| severity | +0.387 |
| usage_question | -0.172 |

Curva de confiabilidade **sem** recalibração (P prevista × fração real de "sem ação"): 0.1–0.2: 0.19 × 0.00 (n=3); 0.2–0.3: 0.27 × 0.16 (n=57); 0.3–0.4: 0.36 × 0.14 (n=166); 0.4–0.5: 0.45 × 0.21 (n=240); 0.5–0.6: 0.55 × 0.32 (n=261); 0.6–0.7: 0.65 × 0.28 (n=239); 0.7–0.8: 0.75 × 0.49 (n=293); 0.8–0.9: 0.85 × 0.68 (n=317); 0.9–1.0: 0.94 × 0.95 (n=445).

Curva de confiabilidade **com** recalibração: 0.1–0.2: 0.18 × 0.20 (n=20); 0.2–0.3: 0.26 × 0.12 (n=123); 0.3–0.4: 0.35 × 0.20 (n=242); 0.4–0.5: 0.45 × 0.27 (n=262); 0.5–0.6: 0.55 × 0.30 (n=228); 0.6–0.7: 0.65 × 0.41 (n=239); 0.7–0.8: 0.75 × 0.53 (n=251); 0.8–0.9: 0.85 × 0.79 (n=295); 0.9–1.0: 0.94 × 0.96 (n=361).

## microsoft/TypeScript

Treino 281 (2015-05-12 a 2026-09-11) · calibração 94 · teste 94 (2026-10-13 a 2026-12-03)

| Métrica no teste | Valor |
|---|---|
| AUC | 0.565 |
| Precisão da faixa "sem ação" | — |
| Recall de "sem ação" | 0% |
| Precisão da faixa "atenção" (com ação) | — |
| Cobertura (fora da revisão humana) | 0% |
| Brier (menor é melhor) | 0.247 (sem recalibração: 0.247) |

Recalibração não aplicada: dados insuficientes (47 issues; mínimo 100, com as duas classes).

Cortes: atenção se P < **0.000**, sem ação se P ≥ **1.000**. Faixas no teste: atenção 0, revisão humana 94, sem ação 0.

| Variável | Coeficiente (padronizado) |
|---|---|
| actionable | -0.751 |
| enough_info | +0.670 |
| usage_question | +0.452 |
| severity | -0.297 |
| is_defect | -0.025 |

Curva de confiabilidade **sem** recalibração (P prevista × fração real de "sem ação"): 0.2–0.3: 0.25 × 0.00 (n=1); 0.3–0.4: 0.37 × 0.56 (n=16); 0.4–0.5: 0.45 × 0.42 (n=36); 0.5–0.6: 0.54 × 0.50 (n=22); 0.6–0.7: 0.66 × 0.56 (n=9); 0.7–0.8: 0.76 × 0.57 (n=7); 0.8–0.9: 0.83 × 1.00 (n=2); 0.9–1.0: 0.98 × 1.00 (n=1).

Curva de confiabilidade **com** recalibração: 0.2–0.3: 0.25 × 0.00 (n=1); 0.3–0.4: 0.37 × 0.56 (n=16); 0.4–0.5: 0.45 × 0.42 (n=36); 0.5–0.6: 0.54 × 0.50 (n=22); 0.6–0.7: 0.66 × 0.56 (n=9); 0.7–0.8: 0.76 × 0.57 (n=7); 0.8–0.9: 0.83 × 1.00 (n=2); 0.9–1.0: 0.98 × 1.00 (n=1).

## godotengine/godot

Treino 923 (2018-04-08 a 2026-08-06) · calibração 308 · teste 307 (2026-10-01 a 2026-12-03)

| Métrica no teste | Valor |
|---|---|
| AUC | 0.613 |
| Precisão da faixa "sem ação" | — |
| Recall de "sem ação" | 0% |
| Precisão da faixa "atenção" (com ação) | — |
| Cobertura (fora da revisão humana) | 0% |
| Brier (menor é melhor) | 0.241 (sem recalibração: 0.241) |

Recalibração não aplicada: não melhorou o Brier na validação (0.234 contra 0.233 sem ela); não aplicada.

Cortes: atenção se P < **0.000**, sem ação se P ≥ **1.000**. Faixas no teste: atenção 0, revisão humana 307, sem ação 0.

| Variável | Coeficiente (padronizado) |
|---|---|
| usage_question | +0.899 |
| actionable | -0.759 |
| is_defect | -0.396 |
| enough_info | +0.191 |
| severity | +0.118 |

Curva de confiabilidade **sem** recalibração (P prevista × fração real de "sem ação"): 0.0–0.1: 0.09 × 1.00 (n=1); 0.1–0.2: 0.16 × 0.36 (n=121); 0.2–0.3: 0.24 × 0.32 (n=102); 0.3–0.4: 0.35 × 0.40 (n=30); 0.4–0.5: 0.44 × 0.68 (n=19); 0.5–0.6: 0.56 × 0.78 (n=9); 0.6–0.7: 0.64 × 1.00 (n=10); 0.7–0.8: 0.74 × 0.67 (n=3); 0.8–0.9: 0.85 × 0.80 (n=5); 0.9–1.0: 0.97 × 1.00 (n=7).

Curva de confiabilidade **com** recalibração: 0.0–0.1: 0.09 × 1.00 (n=1); 0.1–0.2: 0.16 × 0.36 (n=121); 0.2–0.3: 0.24 × 0.32 (n=102); 0.3–0.4: 0.35 × 0.40 (n=30); 0.4–0.5: 0.44 × 0.68 (n=19); 0.5–0.6: 0.56 × 0.78 (n=9); 0.6–0.7: 0.64 × 1.00 (n=10); 0.7–0.8: 0.74 × 0.67 (n=3); 0.8–0.9: 0.85 × 0.80 (n=5); 0.9–1.0: 0.97 × 1.00 (n=7).

## Como ler

- Positivo no coeficiente = a resposta aumenta P(sem ação).
- Precisão da faixa "sem ação" abaixo de 90% no teste indica que o corte escolhido na calibração não generalizou para as issues mais recentes.
- A recalibração de Platt só é usada se melhora o Brier na metade da calibração que não a ajustou, com ao menos 100 issues. O mínimo de 100 foi escolhido depois de ver uma régua aprendida com 46 issues piorar o TypeScript no teste (0,255 → 0,293); registrado aqui por transparência.
- Faixa vazia significa que, com o sinal atual, não dá para garantir 90% de precisão: as issues ficam em revisão humana, que é o comportamento seguro.
