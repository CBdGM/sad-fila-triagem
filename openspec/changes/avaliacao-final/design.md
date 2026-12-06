# Design

## Context

Ver `proposal.md` (Why). O contrato `contracts/metrics.schema.json` já define o formato dos cinco desenhos:
`design: temporal|cross_repo|prospective`, o campo `trained_on` (cross-repo), `by_text_length` (justiça) e o
bloco `robustness` — não há mudança de contrato. O temporal já existe em `baselines/` (70/30) e
`calibrator/` (60/20/20, que já calcula `by_text_length`). Os dados no branch `data` têm previsões
`daily`+`first_seen` (VS Code 2.147 · TypeScript 600 · Godot 788) e desfechos fechados (349 · 44 · 40).
O DeepSeek já foi validado como LLM, mas o suporte dele em `experimentos/claude.py` está num PR à parte
(fora da `main`), então a robustez não deve depender dele.

## Goals / Non-Goals

**Goals:**

- Medir os cinco desenhos e escrever o relatório final consolidado.
- Reusar o máximo do que já existe (`calibrator/train.py`, `calibrator/evaluate.py`, `baselines`).
- Manter a medição reproduzível e sem rede (exceto a robustez, que chama DeepSeek + Jev).

**Non-Goals:**

- Não muda o job diário, a fila, nem os contratos.
- Não liga as chamadas B/C no job (é outro card).
- Não mexe no calibrador `cal-1` nem nas regras do gabarito.

## Decisions

**Módulo novo `evaluation/`** (não `experimentos/`). É o deliverable do relatório final e reusa o
calibrador; `experimentos/` é para comparações avulsas. Estrutura espelhada em `calibrator/`:
`data.py`, `cross_repo.py`, `prospective.py`, `robustness.py`, `report.py`, `__main__.py`.

**Cross-repo: 6 pares dirigidos, AUC como primária.** Treina o artefato no repositório A (treino +
calibração, como o `cal-1`) e avalia no **teste** do repositório B — o mesmo conjunto do temporal de B,
para a comparação ser justa. `trained_on` registra A. A AUC é a métrica primária por ser rank-based
(robusta à mudança de taxa-base entre repos); Brier e faixas entram com a ressalva explícita de que a
taxa-base difere (VS Code 68% vs TypeScript 48% vs Godot 39%). Alternativa considerada: um modelo "global"
treinado nos 3 — descartado, porque já foi coberto por `experimento-configs` e não mede zero-shot.

**Prospectivo: previsão congelada contra desfecho.** Usa `mode: daily` + `first_seen: true` (a primeira
previsão de cada issue, congelada) e cruza com `outcomes.jsonl` para as issues que fecharam como
`no_action`/`action`. Aplica o `cal-1` do repositório à resposta congelada e mede AUC/Brier/faixas nesse
conjunto, reportando o intervalo de confiança (a amostra de TypeScript e Godot ainda é pequena).

**Robustez: reescreve com DeepSeek, desacoplado do PR do "LLM forte".** A reescrita usa um cliente próprio
e mínimo da DeepSeek (via `requests`, lendo `DEEPSEEK_API_KEY` do `.env`), com um prompt de reescrita
("mesmo conteúdo, texto melhor elaborado, sem inventar fatos"). O texto da issue entra como dado, nunca
como instrução (mesma defesa do `escopo`). Depois reavalia a reescrita no Jev (chamada A), aplica o `cal-1`
e compara P(sem ação) e faixa. Amostra de 50 issues por repositório (semente 42), com cache retomável
para não repagar chamadas.

**Justiça: reusa `by_text_length`.** Não é código novo; o relatório consolida o `by_text_length` que
`calibrator/evaluate.py` já produz, com as faixas atuais (0–50, 50–150, 150+ palavras).

**Relatório.** `evaluation/report.py` grava `docs/resultados/avaliacao-final-<data>.{md,json}`. O temporal
vem de re-rodar `calibrator` (modelo `jev+cal-1`) e de importar `baselines`; cross-repo, prospectivo e
robustez vêm dos passos acima. O JSON passa no `metrics.schema.json`.

## Risks / Trade-offs

- [Amostra prospectiva pequena (TypeScript 44, Godot 40)] → AUC ruidosa com IC largo → reportar o IC e
  destacar a limitação em vez de escondê-la.
- [Mudança de taxa-base entre repos] → Brier e faixas do cross-repo enganam se lidos sem contexto → AUC
  como primária e ressalva no relatório.
- [Custo da robustez] → DeepSeek (reescrita) + Jev (reavaliação) sobre 50×3 issues → amostra pequena e
  cache retomável; custo medido e registrado.
- [Prompt injection na reescrita] → o corpo da issue pode tentar instruir o LLM → texto delimitado como
  dado e revisão de uma amostra na implementação.
- [Dependência da chave] → a robustez exige `DEEPSEEK_API_KEY` no `.env`; sem ela, o passo é pulado com
  aviso (os outros quatro continuam).
