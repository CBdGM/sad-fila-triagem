# Resultados

Relatórios gerados a partir do branch `data` (gabarito `gab-1`, Jev `jev-1.14.0` com as perguntas `q1`).
Métrica principal: AUC de "fechada sem ação" no teste temporal (70% das issues mais antigas de cada repositório
para treino, 30% mais recentes para teste). 0,5 = acaso, 1,0 = perfeito.

O [histórico de resultados](historico.md) registra, passo a passo, o antes e o depois de cada número.

| Relatório | O que responde | Resultado principal |
|---|---|---|
| Fase 0 (seção "Resultado da Fase 0" no [README](../../README.md)) | Os repositórios têm gabarito utilizável? | VS Code 68%, TypeScript 48% e Godot 39% de "sem ação": passam no portão (≥ 15%) |
| [baselines-2026-11-24.md](baselines-2026-11-24.md) | O Jev supera métodos simples? | Jev + calibrador 0,78 · heurística 0,70 · TF-IDF 0,83 (3 repositórios juntos) |
| [experimento-q2-2026-11-28.md](experimento-q2-2026-11-28.md) | Perguntas ajustadas melhoram o Jev? | Não: 0,707 contra 0,718 da q1; manter a q1 |
| [experimento-configs-2026-11-28.md](experimento-configs-2026-11-28.md) | O que mais entra no calibrador? Um por repositório ou global? | Jev + TF-IDF + sinais do texto: 0,88 VS Code, 0,73 TypeScript, 0,80 Godot; melhor um calibrador por repositório |
| [calibrador-2026-12-03.md](calibrador-2026-12-03.md) | O calibrador da proposta separa as faixas? | VS Code: AUC 0,82, faixa "sem ação" com 92% de precisão e 50% de recall, Brier 0,216 → 0,195 com a recalibração; TypeScript e Godot sem faixas (não atingem 90%) |
| [calibrador-2026-12-04.md](calibrador-2026-12-04.md) | O retreino com o backfill muda o calibrador? | Pouco: VS Code AUC 0,826, faixa "sem ação" com 94% de precisão e 46% de recall (antes 92% e 50%); na fila, 326 → 257 "sem ação" |
| [baselines-locais-2026-12-03.md](baselines-locais-2026-12-03.md) | O Jev supera o Laya e um LLM local? | Sim, exceto TF-IDF: VS Code Jev 0,83 · Laya 0,64 · TF-IDF 0,86; LLM local `qwen2.5-coder:14b` 0,67 contra 0,78 do Jev na mesma amostra |
| [llm-forte-2026-12-04.md](llm-forte-2026-12-04.md) | O Jev fica perto de um LLM forte? | Do Haiku sim (VS Code 0,78 contra 0,79); do Sonnet não (0,89 no VS Code, à frente nos 3). Custo e tempo de cada avaliador, todos medidos: Jev US$ 0,33/mês · Haiku 0,92 · Sonnet 18. Os dois ficam como comparação: Haiku = LLM barato, Sonnet = teto |
| [escopo-2026-12-04.md](escopo-2026-12-04.md) | O cartão de escopo (chamada B) melhora o calibrador? | Pouco, mas entra pelo critério: VS Code AUC 0,826 → 0,835 e faixa "sem ação" 497 → 555 issues com 93% de precisão; TypeScript 0,565 → 0,587 (incerto, sem faixa); Godot igual |
| [avaliacao-final-2026-12-06.md](avaliacao-final-2026-12-06.md) | O sistema se sustenta nos cinco desenhos da proposta? | No VS Code sim: prospectivo 0,832 (previsões congeladas do job), robustez com deslocamento máximo de 0,10; TypeScript e Godot seguem fracos |
| [calibrador-2026-12-06.md](calibrador-2026-12-06.md) | A chamada B no calibrador (`cal-2`) muda a fila? | VS Code: AUC 0,825 → 0,835, fila de abertas 340 → 375 em "sem ação" (232 com motivo "fora do escopo"); TypeScript e Godot sem faixa |

Para gerar de novo: `python -m baselines`, `python -m experimentos.q2`, `python -m experimentos.configs`, `python -m experimentos.locais`, `python -m experimentos.claude`, `python -m experimentos.escopo`, `python -m calibrator` e `python -m evaluation`
(veja o cabeçalho de cada módulo). Os experimentos não mudam o job nem os arquivos do branch `data`.
O passo a passo, com o commit do branch `data` de cada relatório e as respostas salvas em [`caches/`](caches/), está em
["Como reproduzir os experimentos"](../../README.md#como-reproduzir-os-experimentos) no README principal.
