# Plano — Avaliação final (cinco desenhos de teste)

> Time: Back · Status: planejamento · Depende de: calibrador `cal-1`, job diário (dados `daily`), contratos.

## 1. Objetivo

Medir os cinco desenhos de teste da avaliação final e escrevê-los no relatório final do projeto.
**Pronto quando:** os cinco resultados estiverem medidos e escritos no relatório.

## 2. Mapeamento dos cinco testes

| # | Teste | Pergunta que responde | Formato no `metrics.schema.json` | Estado |
|---|---|---|---|---|
| 1 | **Temporal** | calibrar nas issues mais antigas e testar nas mais recentes do mesmo repositório | `design: temporal` | ✅ já existe (`baselines` 70/30, `calibrator` 60/20/20) |
| 2 | **Entre repositórios** | calibrar em um repositório e testar em outro: o calibrador generaliza? | `design: cross_repo` + `trained_on` | ❌ falta |
| 3 | **Prospectivo** | as previsões congeladas do job diário acertam o que fechar durante o semestre? | `design: prospective` | ❌ falta |
| 4 | **Robustez** | reescrever a issue (mesmo conteúdo, melhor escrita) muda a nota? | bloco `robustness` | ❌ falta |
| 5 | **Justiça** | relatos curtos (quem não domina inglês, por exemplo) são punidos? | `by_text_length` | ⚠️ parcial (já sai nas avaliações temporais) |

O contrato `metrics.schema.json` **já define o formato dos cinco** — inclusive `trained_on` para o
cross-repo e o bloco `robustness`. Ou seja: não é preciso mudar contrato; só implementar os desenhos
que faltam e consolidar tudo num relatório.

## 3. Detalhamento

### 3.1 Temporal (já feito)

Linha de base. `baselines/` corta 70% mais antigas para treino / 30% mais recentes para teste;
`calibrator/` usa 60/20/20 (treino / calibração+cortes / teste). É o desenho de todas as medições
anteriores (`docs/resultados/`). Serve de referência para ler os outros quatro.

### 3.2 Prospectivo

O teste mais honesto: **não** escolhe um corte artificial no tempo, mas usa as previsões **congeladas**
(`mode: daily`, `first_seen: true`) feitas pelo job diário enquanto a issue estava aberta, e compara
com o desfecho real (`outcomes.jsonl`) quando ela fechou.

Disponibilidade hoje (branch `data`):

| Repositório | daily + first_seen | já fechadas com desfecho | no_action / action |
|---|---|---|---|
| microsoft/vscode | 2.147 | 349 | 146 / 203 |
| microsoft/TypeScript | 600 | 44 | 12 / 32 |
| godotengine/godot | 788 | 40 | 7 / 33 |

O VS Code tem amostra razoável; TypeScript e Godot ainda têm pouco (o job começou em 25/11). A leitura
precisa registrar a incerteza (IC largo). O modelo é o `cal-1` de cada repositório, aplicado à previsão
congelada; não há retreino.

### 3.3 Robustez

Reescrever N issues com um LLM — mesmo conteúdo, texto melhor elaborado — e medir o quanto a nota
muda. Métricas do contrato: `mean_shift`, `max_shift`, `band_changed`, `rewriter`.

- **Reescritor: DeepSeek** (decisão — o `ANTHROPIC_API_KEY` está vazio e o DeepSeek já foi validado).
- Reavalia a reescrita no Jev (chamada A) e aplica o `cal-1`; compara P(sem ação) e faixa contra a
  original. O Jev pode ser "enganado" por texto bem escrito → isso vira evidência de robustez (ou falta dela).
- N por repositório e a semente ficam no design do change.

### 3.4 Justiça

Já existe em `calibrator/evaluate.py` (`by_text_length`: precisão/recall por faixa de palavras). A tarefa
aqui é **consolidar** essa leitura no relatório final (e, se fizer sentido, revisar as faixas de tamanho),
não recriar do zero.

## 4. O problema do cross-repo (em detalhe)

O calibrador é uma regressão logística sobre as 5 respostas do Jev. Treinado num repositório, ele
aprende duas coisas: **como as respostas se combinam** para prever o desfecho, e a **taxa-base** do
repositório (embutida no intercepto). Transferir para outro repositório expõe duas fontes de mudança
que, juntas, tornam este o teste de generalização mais severo do projeto.

### 4.1 Mudança de taxa-base (label shift)

A fração "sem ação" varia muito: VS Code 68,4% · TypeScript 48,0% · Godot 38,7% · secundários 9,5%–13,7%.
Um modelo treinado no VS Code "espera" que ~68% das issues fechem sem ação; aplicado ao TypeScript
(48%), ele **desloca todas as probabilidades** para cima.

Consequência direta para a métrica:

- **AUC é robusta** (é baseada em ordem, não na escala das probabilidades). É a métrica primária do cross-repo.
- **Brier e as faixas de precisão não são robustas**: os cortes de Wilson (`no_action_min`) foram
  escolhidos na taxa-base do repositório de treino e não valem para o alvo. Reportá-los sem ressalva
  confundiria "não generaliza" com "taxa-base diferente".

### 4.2 Mudança na distribuição das respostas (covariate shift)

O "sabor" da recusa difere por projeto: no VS Code, muito "usage question" / "needs info"; no TypeScript,
"working as intended" / "not a defect" (decisão de projeto); no Godot, duplicata / arquivada. As 5
respostas do Jev têm distribuições diferentes por repositório, e o que é "actionable" ou "enough_info"
depende das convenções de cada projeto. Se o sinal do Jev for específico do repositório, a AUC cross-repo
despenca para perto de 0,5.

### 4.3 O que o resultado vai dizer (três cenários)

| Cenário | Leitura | Implicação |
|---|---|---|
| **Transfere bem** (AUC cross-repo ≈ AUC temporal) | o sinal do Jev é genérico | um calibrador "emprestado" serve, talvez com recalibração simples de taxa-base |
| **Transfere só a ordem** (AUC ok, Brier ruim) | o sinal transfere, a taxa-base não | cada repo precisa do próprio intercepto (é o que o `cal-1` já faz treinando por repo) |
| **Não transfere** (AUC ≈ 0,5) | o sinal é específico do repo | repo novo só ganha faixa depois de ter dados próprios |

### 4.4 Como comparar de forma justa

O cross-repo só é interpretável **contra a linha de base temporal do mesmo repositório-alvo**.
Ex.: "treinar no VS Code e testar no TypeScript" compara com "treinar e testar no TypeScript" (temporal).
A queda de AUC entre os dois é a "pena" da generalização — e o número que o relatório deve destacar.

### 4.5 Escopo e amostra

- **Escopo proposto: 6 pares dirigidos** (3 repositórios × 2 alvos). Modelo: `jev+cal-1` (mesmas 5
  respostas, mesma regressão).
- **Amostra pequena no alvo**: TypeScript (94) e Godot (297) têm pouco dado no teste; pares que os usam
  como alvo terão IC largo. O VS Code como alvo (2.021) é o mais confiável.
- **Protocolo**: treinar o artefato no repo A (treino+calibração, como o `cal-1`) e avaliar no teste do
  repo B (o mesmo conjunto do temporal de B). Métrica primária AUC; Brier/faixas com a ressalva do §4.1.
- **Extensão possível** (não obrigatória): uma variante "recalibrada" que reestima só o intercepto no
  alvo, para isolar "sinal transfere" de "taxa-base transfere". Fica como nota no design, se o tempo permitir.

## 5. Plano de implementação

1. **Change OpenSpec `avaliacao-final`** descrevendo os cinco desenhos, o protocolo do cross-repo e o
   relatório.
2. **Novo módulo `evaluation/`** (espelho de `calibrator/`), com:
   - `cross_repo.py` — treina em A, testa em B (6 pares).
   - `prospective.py` — `daily`+`first_seen` contra `outcomes.jsonl`.
   - `robustness.py` — reescreve com DeepSeek e mede `mean_shift`/`max_shift`/`band_changed`.
   - `report.py` — consolida os cinco num `metrics.json` + Markdown em `docs/resultados/`.
3. Rodar os cinco e escrever o relatório.

## 6. Decisões

- **OpenSpec:** sim, a mudança entra como change (`avaliacao-final`).
- **Reescritor da robustez:** DeepSeek.
- **Cross-repo:** 6 pares dirigidos; AUC como métrica primária; Brier/faixas com ressalva de taxa-base.

## 7. Arquivos provavelmente afetados

- `evaluation/` (novo módulo) + `tests/evaluation/`
- `openspec/changes/avaliacao-final/`
- `docs/resultados/` (relatório final)
