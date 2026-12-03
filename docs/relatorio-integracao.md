# Relatório da Integração

Parte do relatório final do projeto SAD v3 (fila de triagem de issues com o Jev), escrita pela frente de
Integração. Situação em 03/12/2026. Os números vêm do branch `data` e dos relatórios em
[`docs/resultados/`](resultados/README.md).

## 1. O papel da Integração

A Integração cuida de tudo que fala com serviços externos e grava dados: busca as issues no GitHub,
registra como cada uma fechou, pergunta ao Jev, guarda o histórico e publica a fila que o site lê. Também
define os **contratos**, o formato de cada arquivo trocado entre as frentes, para Back e Front trabalharem
em paralelo sem quebrar um ao outro.

## 2. Arquitetura

Um job no GitHub Actions (`.github/workflows/daily.yml`) roda todo dia, sem servidor nem banco:

```
coleta ─▶ desfechos ─▶ Jev (abertas) ─▶ commit no branch data ─▶ auditoria ─▶ calibrador + montar fila ─▶ publicar no Pages
```

| Passo | Módulo | O que faz |
|---|---|---|
| Coleta | `collector/` | Issues novas, editadas e fechadas desde o último cursor (`/issues?since=`), sem PRs; marca as que saíram do repositório |
| Desfechos | `outcomes/` | Para cada fechada, quem fechou, se foi bot e o PR mesclado ligado (GraphQL em lotes de 50); classifica pelo gabarito `gab-1` |
| Jev | `evaluator/` | Chamada A com as 5 perguntas (`q1`) para as abertas ainda não avaliadas, no máximo 200 por repositório por dia |
| Auditoria | `audit/` | Confere o branch `data` sem chamar API; erro bloqueia a publicação, atenção só avisa |
| Fila | `publisher/` | Aplica o calibrador, monta `queue.json` e `metrics.json`, valida pelos contratos e publica no GitHub Pages |

Os dados ficam no branch `data` do próprio repositório (um commit por dia), como a proposta define. A fila
está em https://cbdgm.github.io/sad-fila-triagem/queue.json.

**Garantias:** idempotência (rodar duas vezes ou pular um dia não duplica nada: cada passo só acrescenta o
que falta e o cursor só avança quando a coleta termina bem); arquivos validados pelos contratos antes de
gravar; versão do Jev fixa (`jev-1.14.0`, nunca `jev-latest`); chave do Jev só nos *secrets* do Actions.

## 3. Contratos

Sete JSON Schemas em [`contracts/`](../contracts/README.md), com exemplos e um validador
(`contracts/validate.py`): configuração (`repos`), cursor (`state`), issue, previsão do Jev (`prediction`),
desfecho (`outcome`), fila (`queue`) e métricas (`metrics`). Regras principais: `predictions.jsonl` e
`outcomes.jsonl` só acrescentam linhas; a primeira previsão de cada issue fica congelada (`first_seen`);
toda previsão guarda a versão do modelo, das perguntas e da limpeza.

O CI roda em todo PR: validação dos contratos, 185 testes sem rede e a validação estrita do OpenSpec.

## 4. Repositórios e Fase 0

A Fase 0 mediu, nos últimos 6 meses, a fração de issues fechadas **sem ação** entre as decididas
(sem ação + com ação). Portão: pelo menos 2 repositórios com 15% ou mais.

| Repositório | % sem ação | Papel |
|---|---|---|
| microsoft/vscode | 68,4% | principal |
| microsoft/TypeScript | 48,0% | principal |
| godotengine/godot | 38,7% | principal |
| grafana/grafana | 13,7% | secundário |
| apache/airflow | 12,7% | secundário |
| kubernetes/kubernetes | 10,1% | secundário |
| elastic/elasticsearch | 9,5% | secundário |

`golang/go` foi testado e descartado: corrige por commit do Gerrit, não por PR, e o gabarito só reconhece
"com ação" por PR mesclado.

**Motivo identificável:** a fila precisa dizer por que uma issue provavelmente fecha sem ação. No
TypeScript e no Godot a maioria das "sem ação" cai em "other". Há duas formas de medir, e o grupo precisa
fixar uma: dividindo pelas decididas (TypeScript 12%, Godot 11%) ou só pelas "sem ação" (26% e 28%, a
definição da ferramenta `python -m outcomes --audit`, PR #24).

**Amostra manual do gabarito:** em 30 desfechos sorteados, 25 corretos, 3 errados (spam fechado como
"completed"; issue não planejada corrigida depois por PR) e 2 duvidosos. Os candidatos a `gab-2` estão no
design do change `coleta-de-desfechos`.

## 5. Jev no histórico

Backfill de 12.454 issues fechadas dos 3 principais (TypeScript 467, Godot 1.575, VS Code 10.412), com as
5 perguntas da chamada A: cerca de 14 milhões de tokens, perto de US$ 0,60. No job diário, cada issue custa
em média ~1.100 tokens. Perguntando de novo com o mesmo texto, as respostas variam até 0,04: o Jev não é
totalmente determinístico, o que reforça usar a primeira previsão (congelada) na avaliação.

## 6. Comparações (Fase 1, parte adiantada)

AUC de "fechada sem ação" no teste temporal (70% mais antigas para treino). Detalhes em
[`docs/resultados/`](resultados/README.md).

| Modelo | VS Code | TypeScript | Godot |
|---|---|---|---|
| Heurística com pesos aprendidos | 0,71 | 0,58 | 0,60 |
| Jev + regressão logística (calibrador da proposta) | 0,81 | 0,58 | 0,62 |
| TF-IDF + regressão logística | 0,86 | 0,68 | 0,75 |
| Tudo junto (Jev + autor + sinais do texto + TF-IDF) | 0,88 | 0,73 | 0,80 |

- O Jev com calibrador supera a heurística (primeira parte do portão da Fase 1), mas perde para o TF-IDF.
- Perguntas ajustadas (`q2`) não melhoraram o Jev; a recomendação é manter a `q1`.
- Juntar Jev e TF-IDF é melhor que cada um sozinho (VS Code 0,87, TypeScript 0,69, Godot 0,77): o Jev
  agrega algo que as palavras não têm.
- Um calibrador por repositório é melhor que um global quando entra texto.
- Faltam a Laya e o LLM forte (com o Back).

## 7. Problemas reais e como foram resolvidos

| Problema | Efeito | Solução | PR |
|---|---|---|---|
| PRs empilhados mesclados na base errada | Coletor, desfechos e Jev fora do `main` | PR do branch intermediário para o `main` | #5 |
| Texto de issue com separador Unicode (U+2028) | `splitlines()` quebrava a linha e o job falhava | Ler JSONL separando só por `\n`, com teste | #8 |
| Token de acesso colado numa issue pública do VS Code | Proteção de segredos do GitHub bloqueou o push do `data` | Trocar padrões de credencial por `[REDACTED]` no texto gravado | #10 |
| Bug do GitHub com upload e deploy do Pages no mesmo job (actions/deploy-pages#451) | Fila montada e não publicada | Montagem e deploy em jobs separados | #16 |
| Atenção da auditoria pulava a publicação | Fila parada de 25 a 27/11 | Publicar depende só da montagem | #19 |
| Issue transferida de repositório continuava "aberta" | Auditoria vermelha todo dia | Coletor confere as abertas e marca `gone_at` | #20 |
| Mudança em massa no VS Code em 29/11 | ~11.000 issues antigas no histórico, branch de 73 para 83 MB | Coleta incremental ignora fechadas novas anteriores à janela | #25 |

## 8. Situação em 03/12/2026

- 43.265 issues coletadas nos 7 repositórios, 38.053 desfechos e 18.461 previsões do Jev (6.007 do job diário).
- Fila com 5.239 issues abertas. Com o calibrador ligado (PR deste passo), o VS Code passa a ter 325 em
  "provavelmente sem ação"; TypeScript e Godot ficam em revisão humana, ordenados por P; os secundários sem calibrador.
- 8 execuções agendadas do job desde 25/11: 5 completas; as 3 falhas (25 a 27/11) eram a publicação pulada, já corrigida.
- Branch `data` com 83 MB.

## 9. Limitações

- **A fila cobre as issues abertas recentes:** a primeira coleta trouxe as 500 abertas mais novas de cada
  repositório, mais as que chegam depois. O VS Code tem ~18 mil abertas no total.
- **Backfill usa o texto atual** de issues já fechadas; só as previsões `daily` com `first_seen` servem para o
  teste prospectivo.
- **Agendamento do GitHub atrasa ou pula:** o job das 06:00 tem rodado à tarde, e em 01/12 não rodou; a
  coleta seguinte recupera tudo.
- **Tamanho do branch `data`:** 83 MB, acima das "dezenas de MB" da proposta; a auditoria avisa acima de
  150 MB. A saída prevista é migrar para SQLite.
- **Privacidade:** o texto das issues vai para a TypeSafe; por isso só repositórios públicos (seção
  "Privacidade" do README).

## 10. Depende de outras frentes

| Falta | Frente |
|---|---|
| Faixas para TypeScript e Godot (hoje o calibrador não atinge 90% de precisão neles) | Back |
| Regra de segurança para severidade alta em "sem ação" | Todos (decisão) |
| Site da fila lendo o `queue.json` | Front |
| Chamadas B (escopo) e C (duplicatas) | Back, depois Integração no job |
| Avaliação final (entre repositórios, prospectiva, robustez, justiça) | Back |

## 11. Como reproduzir

```bash
python3 -m venv .venv && .venv/bin/pip install -r requirements-dev.txt
git worktree add ../sad-fila-data data                      # o histórico
.venv/bin/python -m audit --data-dir ../sad-fila-data/data  # confere os dados
.venv/bin/python -m baselines --data-dir ../sad-fila-data/data --out docs/resultados
```

O job completo roda pela aba Actions → "Job diário" → "Run workflow".
