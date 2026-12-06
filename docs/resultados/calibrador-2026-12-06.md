# Calibrador (2026-12-06)

Gerado por `python -m calibrator` (variáveis: `auto`). Regressão logística por repositório sobre as respostas do Jev (chamada A, `q1`), como na proposta. Partes no tempo: 60% mais antigas = treino, 20% seguintes = calibração (a metade mais antiga aprende a recalibração de Platt, a mais recente escolhe os cortes), 20% mais recentes = teste. Só fechamentos `no_action`/`action` dentro da janela de 6 meses.

Cortes: faixa **provavelmente sem ação** a partir do menor P em que o limite inferior de Wilson (95%) da precisão de "sem ação" na calibração é ≥ 90%; faixa **atenção primeiro** abaixo do maior P com a mesma regra para "com ação". Faixa sem corte possível fica vazia.

## microsoft/vscode

Treino 5932 (2015-12-01 a 2026-08-17) · calibração 1977 · teste 1978 (2026-10-05 a 2026-12-03)

| Métrica no teste | Valor |
|---|---|
| AUC | 0.835 |
| Precisão da faixa "sem ação" | 93% |
| Recall de "sem ação" | 50% |
| Precisão da faixa "atenção" (com ação) | — |
| Cobertura (fora da revisão humana) | 27% |
| Brier (menor é melhor) | 0.188 (sem recalibração: 0.205) |

Recalibração de Platt aprendida em 988 issues: inclinação 0.973, intercepto -0.241.

Cortes: atenção se P < **0.000**, sem ação se P ≥ **0.844**. Faixas no teste: atenção 0, revisão humana 1436, sem ação 542.

| Variável | Coeficiente (padronizado) |
|---|---|
| actionable | -0.967 |
| is_defect | -0.669 |
| enough_info | +0.537 |
| in_scope | -0.487 |
| severity | +0.312 |
| usage_question | -0.205 |

Curva de confiabilidade **sem** recalibração (P prevista × fração real de "sem ação"): 0.1–0.2: 0.19 × 0.00 (n=3); 0.2–0.3: 0.27 × 0.15 (n=59); 0.3–0.4: 0.36 × 0.16 (n=186); 0.4–0.5: 0.45 × 0.21 (n=233); 0.5–0.6: 0.55 × 0.29 (n=250); 0.6–0.7: 0.65 × 0.37 (n=261); 0.7–0.8: 0.75 × 0.47 (n=253); 0.8–0.9: 0.85 × 0.68 (n=259); 0.9–1.0: 0.96 × 0.95 (n=474).

Curva de confiabilidade **com** recalibração: 0.1–0.2: 0.18 × 0.17 (n=12); 0.2–0.3: 0.26 × 0.12 (n=107); 0.3–0.4: 0.35 × 0.18 (n=272); 0.4–0.5: 0.45 × 0.28 (n=246); 0.5–0.6: 0.55 × 0.32 (n=257); 0.6–0.7: 0.65 × 0.39 (n=233); 0.7–0.8: 0.75 × 0.60 (n=219); 0.8–0.9: 0.85 × 0.75 (n=229); 0.9–1.0: 0.95 × 0.98 (n=403).

## microsoft/TypeScript

Treino 278 (2015-05-12 a 2026-09-12) · calibração 93 · teste 93 (2026-10-14 a 2026-12-03)

| Métrica no teste | Valor |
|---|---|
| AUC | 0.580 |
| Precisão da faixa "sem ação" | — |
| Recall de "sem ação" | 0% |
| Precisão da faixa "atenção" (com ação) | — |
| Cobertura (fora da revisão humana) | 0% |
| Brier (menor é melhor) | 0.241 (sem recalibração: 0.241) |

Recalibração não aplicada: dados insuficientes (46 issues; mínimo 100, com as duas classes).

Cortes: atenção se P < **0.000**, sem ação se P ≥ **1.000**. Faixas no teste: atenção 0, revisão humana 93, sem ação 0.

| Variável | Coeficiente (padronizado) |
|---|---|
| enough_info | +0.654 |
| actionable | -0.619 |
| in_scope | -0.473 |
| usage_question | +0.358 |
| severity | -0.250 |
| is_defect | +0.137 |

Curva de confiabilidade **sem** recalibração (P prevista × fração real de "sem ação"): 0.2–0.3: 0.26 × 0.00 (n=2); 0.3–0.4: 0.38 × 0.47 (n=17); 0.4–0.5: 0.45 × 0.49 (n=43); 0.5–0.6: 0.55 × 0.47 (n=15); 0.6–0.7: 0.67 × 0.38 (n=8); 0.7–0.8: 0.75 × 0.67 (n=3); 0.8–0.9: 0.83 × 1.00 (n=2); 0.9–1.0: 0.94 × 1.00 (n=3).

Curva de confiabilidade **com** recalibração: 0.2–0.3: 0.26 × 0.00 (n=2); 0.3–0.4: 0.38 × 0.47 (n=17); 0.4–0.5: 0.45 × 0.49 (n=43); 0.5–0.6: 0.55 × 0.47 (n=15); 0.6–0.7: 0.67 × 0.38 (n=8); 0.7–0.8: 0.75 × 0.67 (n=3); 0.8–0.9: 0.83 × 1.00 (n=2); 0.9–1.0: 0.94 × 1.00 (n=3).

## godotengine/godot

Treino 914 (2018-04-08 a 2026-08-07) · calibração 305 · teste 305 (2026-10-01 a 2026-12-03)

| Métrica no teste | Valor |
|---|---|
| AUC | 0.612 |
| Precisão da faixa "sem ação" | — |
| Recall de "sem ação" | 0% |
| Precisão da faixa "atenção" (com ação) | — |
| Cobertura (fora da revisão humana) | 0% |
| Brier (menor é melhor) | 0.242 (sem recalibração: 0.242) |

Recalibração de Platt aprendida em 152 issues: inclinação 0.891, intercepto -0.106.

Cortes: atenção se P < **0.000**, sem ação se P ≥ **1.000**. Faixas no teste: atenção 0, revisão humana 305, sem ação 0.

| Variável | Coeficiente (padronizado) |
|---|---|
| usage_question | +0.911 |
| actionable | -0.766 |
| in_scope | -0.312 |
| enough_info | +0.228 |
| is_defect | -0.131 |
| severity | +0.115 |

Curva de confiabilidade **sem** recalibração (P prevista × fração real de "sem ação"): 0.0–0.1: 0.10 × 1.00 (n=1); 0.1–0.2: 0.16 × 0.36 (n=121); 0.2–0.3: 0.24 × 0.33 (n=101); 0.3–0.4: 0.35 × 0.34 (n=29); 0.4–0.5: 0.44 × 0.75 (n=16); 0.5–0.6: 0.55 × 0.83 (n=12); 0.6–0.7: 0.64 × 0.82 (n=11); 0.7–0.8: 0.77 × 1.00 (n=1); 0.8–0.9: 0.87 × 0.67 (n=3); 0.9–1.0: 0.96 × 1.00 (n=10).

Curva de confiabilidade **com** recalibração: 0.1–0.2: 0.17 × 0.36 (n=118); 0.2–0.3: 0.24 × 0.33 (n=107); 0.3–0.4: 0.35 × 0.45 (n=31); 0.4–0.5: 0.45 × 0.69 (n=16); 0.5–0.6: 0.55 × 0.87 (n=15); 0.6–0.7: 0.62 × 0.75 (n=4); 0.7–0.8: 0.72 × 1.00 (n=1); 0.8–0.9: 0.85 × 0.83 (n=6); 0.9–1.0: 0.97 × 1.00 (n=7).

## Como ler

- Positivo no coeficiente = a resposta aumenta P(sem ação).
- Precisão da faixa "sem ação" abaixo de 90% no teste indica que o corte escolhido na calibração não generalizou para as issues mais recentes.
- A recalibração de Platt só é usada se melhora o Brier na metade da calibração que não a ajustou, com ao menos 100 issues. O mínimo de 100 foi escolhido depois de ver uma régua aprendida com 46 issues piorar o TypeScript no teste (0,255 → 0,293); registrado aqui por transparência.
- Faixa vazia significa que, com o sinal atual, não dá para garantir 90% de precisão: as issues ficam em revisão humana, que é o comportamento seguro.
