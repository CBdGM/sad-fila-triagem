# Caches das respostas dos experimentos

As respostas dos avaliadores usados nos experimentos de 03 e 04/12/2026, uma linha por issue (JSONL). Com elas,
os relatórios abaixo podem ser gerados de novo sem pagar e com os mesmos números: os experimentos só perguntam
o que ainda não está no cache. Nenhum arquivo tem o texto das issues: só repositório, número da issue, resposta,
tokens e tempo.

| Arquivo | Linhas | Avaliador | Campos | Lido por | Relatório |
|---|---|---|---|---|---|
| `locais/laya.jsonl` | 9.691 | Laya (as 5 perguntas da chamada A) | `repo`, `number`, `answers`, `seconds` | `experimentos.locais` | [baselines-locais-2026-12-03](../baselines-locais-2026-12-03.md) |
| `locais/llm-qwen2.5-coder_14b.jsonl` | 494 | `qwen2.5-coder:14b` pelo Ollama, zero-shot | `repo`, `number`, `p_no_action`, `raw`, `prompt_tokens`, `seconds` | `experimentos.locais` e `experimentos.claude` | [baselines-locais-2026-12-03](../baselines-locais-2026-12-03.md) e [llm-forte-2026-12-04](../llm-forte-2026-12-04.md) |
| `locais/claude-claude-haiku-5-5.jsonl` | 494 | Claude Haiku 5.5, zero-shot | `repo`, `number`, `p_no_action`, `raw`, `stop_reason`, `input_tokens`, `output_tokens`, `seconds` | `experimentos.claude` | [llm-forte-2026-12-04](../llm-forte-2026-12-04.md) |
| `locais/claude-claude-sonnet-5-5.jsonl` | 494 | Claude Sonnet 5.5, zero-shot | os mesmos do Haiku | `experimentos.claude` | [llm-forte-2026-12-04](../llm-forte-2026-12-04.md) |
| `escopo-b1.jsonl` | 12.115 | Jev, chamada B (perguntas `b1`) | `repo`, `number`, `in_scope`, `questions`, `card_sha256` (12 primeiros caracteres), `provenance` (modelo, `request_id` da TypeSafe, latência e tokens) e, em 1 linha, `issue_chars_sent` (texto cortado para caber no limite do Jev) | `experimentos.escopo medir` | [escopo-2026-12-04](../escopo-2026-12-04.md) |

`raw` é a resposta do LLM como veio (por exemplo, `{"p_no_action": 0.55}`). As respostas do Jev à chamada A não
estão aqui: ficam no branch `data`, em `data/<owner__nome>/predictions.jsonl`. O passo a passo para gerar os
relatórios de novo está no [README principal](../../../README.md#como-reproduzir-os-experimentos).
