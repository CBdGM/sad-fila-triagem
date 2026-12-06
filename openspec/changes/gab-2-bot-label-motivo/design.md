## Context

Ver `proposal.md` (Why). A `gab-1` (PR #3) descarta todo fechamento por inatividade antes de olhar
as labels. O card pede para um bot de inatividade que fecha issue com label de motivo
(`needs-info`/`duplicate`) contar como "sem ação". Números reais (branch `data`, 30/11): airflow 29,
grafana 18, kubernetes 11 — ~58 issues afetadas.

## Goals / Non-Goals

**Goals:**
- Ligar a regra do bot + label de motivo no `gab-2`, sem mudar o resto da ordem.
- Manter `gab-1` reprodutível: cada desfecho grava `rules_version`, e os já gravados não são reescritos.

**Non-Goals:**
- Decidir `no_action` + PR mesclado (Decisão 2 do plano): fica adiada.
- Detectar spam fechado como `completed` (Decisão 3): fica adiada.
- Ampliar a taxonomia de `reason` (opção B): fica adiada — depende de um sinal novo no avaliador.

## Decisions

**Label de motivo antes da inatividade.** Em `classify`, o mapa `closing_labels` passa a ser
avaliado antes do teste de `stale_bots`/`stale_labels`. Uma issue com label de motivo vira
`no_action` mesmo se fechada por bot de inatividade; sem label de motivo, a inatividade continua
descartando. `state_reason not_planned/duplicate` **não** prevalece sobre a inatividade (o bot de
inatividade fecha como `not_planned`; sem label de motivo, continua `excluded`).

**Escopo = qualquer label de `closing_labels`.** O card cita `needs-info`/`duplicate`, mas quase
todas as ~58 issues já são esses dois; aceitar qualquer label de motivo mantém a regra simples.

**`RULES_VERSION = "gab-2"`.** Desfechos novos gravam `gab-2`; os antigos ficam com `gab-1` (o
arquivo é só-acrescenta e a chave de idempotência é `number` + `closed_at`). Reclassificar os ~58
antigos exigiria mudar a chave de idempotência — fora deste change.

## Risks / Trade-offs

- [As ~58 issues antigas continuam `excluded` no `data`] → Registrado: reclassificar é follow-up.
- [Qualquer label de motivo vale] → Pode trazer um `other` (ex.: `invalid`) como `no_action` vindo
  de bot; aceito como trade-off simples, e o motivo fica registrado.

## Open Questions

- **Decisão 2 (`no_action` + PR mesclado, ≈375 issues):** amostrar ~30 para decidir entre manter
  `no_action`, excluir ou tratar PR mesclado depois do fechamento.
- **Decisão 3 (spam como `completed`):** não detectável por label (0 casos); requer sinal no texto.
- **A × B (taxonomia de `reason`):** ampliar exige sinal novo no avaliador (chamada B/C, Fase 4);
  até lá, manter os 4 motivos atuais.
