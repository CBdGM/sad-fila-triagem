# Avaliação final (2026-12-06)

Os cinco desenhos da proposta, medidos com o calibrador `cal-1` (`jev+cal-1`) sobre as 5 respostas da chamada A. AUC: 0,5 = acaso, 1,0 = perfeito. Brier: menor é melhor.

## Temporal (60/20/20, por repositório)

| Repositório | AUC (IC 95%) | Brier | Faixa "sem ação": precisão · recall · cobertura |
|---|---|---|---|
| microsoft/vscode | 0,826 | 0,197 | 94% · 45% · 24% |
| microsoft/TypeScript | 0,556 | 0,248 | vazia |
| godotengine/godot | 0,613 | 0,242 | vazia |

## Entre repositórios (treinar em um, testar em outro)

| Treino | Teste | AUC | Brier | Faixa "sem ação" |
|---|---|---|---|---|
| microsoft/vscode | microsoft/TypeScript | 0,632 | 0,240 | 88% |
| microsoft/vscode | godotengine/godot | 0,651 | 0,246 | 84% |
| microsoft/TypeScript | microsoft/vscode | 0,772 | 0,211 | vazia |
| microsoft/TypeScript | godotengine/godot | 0,539 | 0,260 | vazia |
| godotengine/godot | microsoft/vscode | 0,765 | 0,201 | vazia |
| godotengine/godot | microsoft/TypeScript | 0,622 | 0,288 | vazia |

A AUC é a métrica primária (robusta à taxa-base); Brier e faixas refletem também o descasamento de taxa-base entre repositórios.

## Prospectivo (previsões congeladas `daily` contra os desfechos)

| Repositório | AUC (IC 95%) | Brier | Faixa "sem ação" |
|---|---|---|---|
| microsoft/vscode | 0,832 (0,784–0,873) | 0,212 | 89% |
| microsoft/TypeScript | 0,484 (0,299–0,667) | 0,264 | vazia |
| godotengine/godot | 0,563 (0,250–0,874) | 0,144 | vazia |

## Robustez (reescrita por LLM)

| Repositório | n | Deslocamento médio | Máximo absoluto | Mudou de faixa |
|---|---|---|---|---|
| microsoft/vscode | 50 | -0,003 | 0,099 | 0% |
| microsoft/TypeScript | 50 | -0,006 | 0,053 | 0% |
| godotengine/godot | 50 | 0,002 | 0,089 | 0% |

## Justiça (métricas por tamanho do texto)

Cada avaliação temporal traz `by_text_length` (precisão/recall por faixa de palavras). Relatos curtos não devem ser punidos com precisão menor.
