# Baselines locais: Laya e LLM local (2026-12-03)

Mesmo gabarito (`gab-1`), mesmas issues e mesmo corte do calibrador `cal-1` (últimos 6 meses, 60% mais antigas para treino, 20% mais recentes para teste). Gerado por `python -m experimentos.locais`.

- **Laya:** `convaiinnovations/laya@ed6524f5ce89`, as mesmas 5 perguntas da chamada A (`q1`) e a mesma regressão logística do Jev. Lê só os primeiros 512 tokens de cada issue.
- **LLM local:** `qwen2.5-coder:14b` no Ollama. zero-shot (sem treino). temperatura 0. devolvendo a própria P(sem ação). Texto cortado em 12.000 caracteres. Amostra fixa de até 200 issues do teste por repositório (semente 42).
- **TF-IDF + regressão:** régua, treinada no mesmo treino.
- AUC: 0,5 = acaso, 1,0 = perfeito. Brier: menor é melhor. A faixa de 90% usa o corte escolhido no treino (o LLM não tem treino, então não tem faixa).

## microsoft/vscode

Treino: 6065 issues (2015-12-01 a 2026-08-16). Teste: 2021 (2026-10-05 a 2026-12-03).

**Teste completo**

| Modelo | AUC (IC 95%) | Precisão média | Brier | Faixa 90%: precisão · recall · cobertura |
|---|---|---|---|---|
| Jev + regressão | 0,826 (0,808–0,842) | 0,854 | 0,213 | 83% · 63% · 38% |
| Laya + regressão | 0,641 (0,617–0,664) | 0,663 | 0,294 | 81% · 16% · 10% |
| TF-IDF + regressão | 0,855 (0,838–0,871) | 0,885 | 0,173 | 85% · 72% · 43% |

**Amostra do LLM local** (200 issues do teste)

| Modelo | AUC (IC 95%) | Precisão média | Brier | Faixa 90%: precisão · recall · cobertura |
|---|---|---|---|---|
| Jev + regressão | 0,781 (0,718–0,841) | 0,830 | 0,228 | 80% · 55% · 36% |
| Laya + regressão | 0,621 (0,551–0,698) | 0,678 | 0,297 | 81% · 20% · 13% |
| TF-IDF + regressão | 0,816 (0,753–0,873) | 0,864 | 0,182 | 85% · 67% · 40% |
| LLM local (zero-shot) | 0,674 (0,608–0,738) | 0,675 | 0,254 | sem corte no treino |

## microsoft/TypeScript

Treino: 281 issues (2015-05-12 a 2026-09-11). Teste: 94 (2026-10-13 a 2026-12-03).

**Teste completo**

| Modelo | AUC (IC 95%) | Precisão média | Brier | Faixa 90%: precisão · recall · cobertura |
|---|---|---|---|---|
| Jev + regressão | 0,565 (0,444–0,678) | 0,614 | 0,247 | sem corte no treino |
| Laya + regressão | 0,476 (0,354–0,601) | 0,505 | 0,261 | sem corte no treino |
| TF-IDF + regressão | 0,658 (0,546–0,764) | 0,646 | 0,236 | 33% · 2% · 3% |

**Amostra do LLM local** (94 issues do teste)

| Modelo | AUC (IC 95%) | Precisão média | Brier | Faixa 90%: precisão · recall · cobertura |
|---|---|---|---|---|
| Jev + regressão | 0,565 (0,444–0,678) | 0,614 | 0,247 | sem corte no treino |
| Laya + regressão | 0,476 (0,354–0,601) | 0,505 | 0,261 | sem corte no treino |
| TF-IDF + regressão | 0,658 (0,546–0,764) | 0,646 | 0,236 | 33% · 2% · 3% |
| LLM local (zero-shot) | 0,604 (0,496–0,714) | 0,572 | 0,296 | sem corte no treino |

## godotengine/godot

Treino: 923 issues (2018-04-08 a 2026-08-06). Teste: 307 (2026-10-01 a 2026-12-03).

**Teste completo**

| Modelo | AUC (IC 95%) | Precisão média | Brier | Faixa 90%: precisão · recall · cobertura |
|---|---|---|---|---|
| Jev + regressão | 0,613 (0,548–0,678) | 0,645 | 0,241 | 90% · 7% · 3% |
| Laya + regressão | 0,515 (0,452–0,583) | 0,497 | 0,247 | sem corte no treino |
| TF-IDF + regressão | 0,699 (0,642–0,753) | 0,652 | 0,236 | 100% · 6% · 3% |

**Amostra do LLM local** (200 issues do teste)

| Modelo | AUC (IC 95%) | Precisão média | Brier | Faixa 90%: precisão · recall · cobertura |
|---|---|---|---|---|
| Jev + regressão | 0,545 (0,455–0,635) | 0,586 | 0,256 | 67% · 2% · 2% |
| Laya + regressão | 0,513 (0,428–0,594) | 0,463 | 0,249 | sem corte no treino |
| TF-IDF + regressão | 0,699 (0,630–0,767) | 0,658 | 0,233 | 100% · 7% · 3% |
| LLM local (zero-shot) | 0,404 (0,339–0,480) | 0,399 | 0,283 | sem corte no treino |

## Tempo

- Laya: 0.47 s por issue (5 perguntas).
- LLM local: 6.4 s por issue.
