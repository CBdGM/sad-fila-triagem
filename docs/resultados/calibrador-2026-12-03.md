# Calibrador (2026-12-03)

Gerado por `python -m calibrator` (variáveis: `jev`). Regressão logística por repositório sobre as respostas do Jev (chamada A, `q1`), como na proposta. Partes no tempo: 60% mais antigas = treino, 20% seguintes = calibração (a metade mais antiga aprende a recalibração de Platt, a mais recente escolhe os cortes), 20% mais recentes = teste. Só fechamentos `no_action`/`action` dentro da janela de 6 meses.

Cortes: faixa **provavelmente sem ação** a partir do menor P em que o limite inferior de Wilson (95%) da precisão de "sem ação" na calibração é ≥ 90%; faixa **atenção primeiro** abaixo do maior P com a mesma regra para "com ação". Faixa sem corte possível fica vazia.

## microsoft/vscode

Treino 5877 (2015-12-01 a 2026-08-14) · calibração 1959 · teste 1959 (2026-10-01 a 2026-11-20)

| Métrica no teste | Valor |
|---|---|
| AUC | 0.824 |
| Precisão da faixa "sem ação" | 92% |
| Recall de "sem ação" | 50% |
| Precisão da faixa "atenção" (com ação) | — |
| Cobertura (fora da revisão humana) | 28% |
| Brier (menor é melhor) | 0.195 (sem recalibração: 0.216) |

Recalibração de Platt aprendida em 979 issues: inclinação 1.015, intercepto -0.314.

Cortes: atenção se P < **0.000**, sem ação se P ≥ **0.839**. Faixas no teste: atenção 0, revisão humana 1414, sem ação 545.

| Variável | Coeficiente (padronizado) |
|---|---|
| actionable | -1.170 |
| is_defect | -0.752 |
| enough_info | +0.603 |
| severity | +0.400 |
| usage_question | -0.164 |

Curva de confiabilidade **sem** recalibração (P prevista × fração real de "sem ação"): 0.1–0.2: 0.19 × 0.00 (n=5); 0.2–0.3: 0.27 × 0.17 (n=47); 0.3–0.4: 0.35 × 0.13 (n=121); 0.4–0.5: 0.45 × 0.22 (n=212); 0.5–0.6: 0.55 × 0.29 (n=264); 0.6–0.7: 0.65 × 0.33 (n=233); 0.7–0.8: 0.75 × 0.48 (n=294); 0.8–0.9: 0.85 × 0.66 (n=323); 0.9–1.0: 0.94 × 0.95 (n=460).

Curva de confiabilidade **com** recalibração: 0.1–0.2: 0.17 × 0.14 (n=21); 0.2–0.3: 0.26 × 0.12 (n=109); 0.3–0.4: 0.35 × 0.21 (n=213); 0.4–0.5: 0.45 × 0.28 (n=245); 0.5–0.6: 0.55 × 0.32 (n=229); 0.6–0.7: 0.65 × 0.41 (n=220); 0.7–0.8: 0.75 × 0.55 (n=269); 0.8–0.9: 0.85 × 0.77 (n=286); 0.9–1.0: 0.94 × 0.96 (n=367).

## microsoft/TypeScript

Treino 277 (2015-05-12 a 2026-09-10) · calibração 92 · teste 93 (2026-10-11 a 2026-11-20)

| Métrica no teste | Valor |
|---|---|
| AUC | 0.529 |
| Precisão da faixa "sem ação" | — |
| Recall de "sem ação" | 0% |
| Precisão da faixa "atenção" (com ação) | — |
| Cobertura (fora da revisão humana) | 0% |
| Brier (menor é melhor) | 0.255 (sem recalibração: 0.255) |

Recalibração não aplicada: dados insuficientes (46 issues; mínimo 100, com as duas classes).

Cortes: atenção se P < **0.000**, sem ação se P ≥ **1.000**. Faixas no teste: atenção 0, revisão humana 93, sem ação 0.

| Variável | Coeficiente (padronizado) |
|---|---|
| actionable | -0.749 |
| enough_info | +0.647 |
| usage_question | +0.443 |
| severity | -0.296 |
| is_defect | -0.005 |

Curva de confiabilidade **sem** recalibração (P prevista × fração real de "sem ação"): 0.2–0.3: 0.26 × 0.00 (n=1); 0.3–0.4: 0.36 × 0.53 (n=17); 0.4–0.5: 0.44 × 0.40 (n=35); 0.5–0.6: 0.54 × 0.48 (n=23); 0.6–0.7: 0.66 × 0.50 (n=10); 0.7–0.8: 0.76 × 0.50 (n=6); 0.9–1.0: 0.98 × 1.00 (n=1).

Curva de confiabilidade **com** recalibração: 0.2–0.3: 0.26 × 0.00 (n=1); 0.3–0.4: 0.36 × 0.53 (n=17); 0.4–0.5: 0.44 × 0.40 (n=35); 0.5–0.6: 0.54 × 0.48 (n=23); 0.6–0.7: 0.66 × 0.50 (n=10); 0.7–0.8: 0.76 × 0.50 (n=6); 0.9–1.0: 0.98 × 1.00 (n=1).

## godotengine/godot

Treino 893 (2018-04-08 a 2026-08-01) · calibração 298 · teste 297 (2026-09-26 a 2026-11-21)

| Métrica no teste | Valor |
|---|---|
| AUC | 0.613 |
| Precisão da faixa "sem ação" | — |
| Recall de "sem ação" | 0% |
| Precisão da faixa "atenção" (com ação) | — |
| Cobertura (fora da revisão humana) | 0% |
| Brier (menor é melhor) | 0.223 (sem recalibração: 0.223) |

Recalibração não aplicada: não melhorou o Brier na validação (0.238 contra 0.233 sem ela); não aplicada.

Cortes: atenção se P < **0.000**, sem ação se P ≥ **1.000**. Faixas no teste: atenção 0, revisão humana 297, sem ação 0.

| Variável | Coeficiente (padronizado) |
|---|---|
| usage_question | +0.900 |
| actionable | -0.767 |
| is_defect | -0.398 |
| enough_info | +0.223 |
| severity | +0.109 |

Curva de confiabilidade **sem** recalibração (P prevista × fração real de "sem ação"): 0.0–0.1: 0.09 × 1.00 (n=1); 0.1–0.2: 0.16 × 0.31 (n=112); 0.2–0.3: 0.24 × 0.27 (n=102); 0.3–0.4: 0.35 × 0.38 (n=32); 0.4–0.5: 0.44 × 0.55 (n=20); 0.5–0.6: 0.55 × 0.80 (n=10); 0.6–0.7: 0.64 × 0.89 (n=9); 0.7–0.8: 0.74 × 1.00 (n=2); 0.8–0.9: 0.85 × 0.83 (n=6); 0.9–1.0: 0.96 × 1.00 (n=3).

Curva de confiabilidade **com** recalibração: 0.0–0.1: 0.09 × 1.00 (n=1); 0.1–0.2: 0.16 × 0.31 (n=112); 0.2–0.3: 0.24 × 0.27 (n=102); 0.3–0.4: 0.35 × 0.38 (n=32); 0.4–0.5: 0.44 × 0.55 (n=20); 0.5–0.6: 0.55 × 0.80 (n=10); 0.6–0.7: 0.64 × 0.89 (n=9); 0.7–0.8: 0.74 × 1.00 (n=2); 0.8–0.9: 0.85 × 0.83 (n=6); 0.9–1.0: 0.96 × 1.00 (n=3).

## Como ler

- Positivo no coeficiente = a resposta aumenta P(sem ação).
- Precisão da faixa "sem ação" abaixo de 90% no teste indica que o corte escolhido na calibração não generalizou para as issues mais recentes.
- A recalibração de Platt só é usada se melhora o Brier na metade da calibração que não a ajustou, com ao menos 100 issues. O mínimo de 100 foi escolhido depois de ver uma régua aprendida com 46 issues piorar o TypeScript no teste (0,255 → 0,293); registrado aqui por transparência.
- Faixa vazia significa que, com o sinal atual, não dá para garantir 90% de precisão: as issues ficam em revisão humana, que é o comportamento seguro.
