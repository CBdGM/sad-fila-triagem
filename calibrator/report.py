"""Relatório em Markdown do treino do calibrador."""
from .features import QUESTION


def _p(x):
    return "—" if x is None else f"{100 * x:.0f}%"


def _n(x, d=3):
    return "—" if x is None else f"{x:.{d}f}"


def markdown(results, feature_set, generated_at):
    L = [f"# Calibrador ({generated_at[:10]})", "",
         f"Gerado por `python -m calibrator` (variáveis: `{feature_set}`). Regressão logística por repositório "
         "sobre as respostas do Jev (chamada A, `q1`), como na proposta. Partes no tempo: 60% mais antigas = treino, "
         "20% seguintes = calibração (a metade mais antiga aprende a recalibração de Platt, a mais recente escolhe os "
         "cortes), 20% mais recentes = teste. Só fechamentos `no_action`/`action` dentro "
         "da janela de 6 meses.", "",
         "Cortes: faixa **provavelmente sem ação** a partir do menor P em que o limite inferior de Wilson (95%) da "
         "precisão de \"sem ação\" na calibração é ≥ 90%; faixa **atenção primeiro** abaixo do maior P com a mesma "
         "regra para \"com ação\". Faixa sem corte possível fica vazia.", ""]
    for repo, (art, res) in results.items():
        d, m, c = art["data"], art["metrics"], art["cuts"]
        L += [f"## {repo}", "",
              f"Treino {d['n_train']} ({d['train_period'][0]} a {d['train_period'][1]}) · calibração {d['n_calibration']} · "
              f"teste {d['n_test']} ({d['test_period'][0]} a {d['test_period'][1]})", "",
              "| Métrica no teste | Valor |", "|---|---|",
              f"| AUC | {_n(m['auc'])} |",
              f"| Precisão da faixa \"sem ação\" | {_p(m['precision_no_action'])} |",
              f"| Recall de \"sem ação\" | {_p(m['recall_no_action'])} |",
              f"| Precisão da faixa \"atenção\" (com ação) | {_p(res['precision_attention'])} |",
              f"| Cobertura (fora da revisão humana) | {_p(m['coverage'])} |",
              f"| Brier (menor é melhor) | {_n(m['brier'])} (sem recalibração: {_n(m['brier_before_recalibration'])}) |", "",
              (f"Recalibração de Platt aprendida em {art['recalibration']['n']} issues: inclinação "
               f"{art['recalibration']['slope']:.3f}, intercepto {art['recalibration']['intercept']:+.3f}."
               if art["recalibration"]["applied"] else f"Recalibração não aplicada: {art['recalibration']['note']}."), "",
              f"Cortes: atenção se P < **{c['attention_max']:.3f}**, sem ação se P ≥ **{c['no_action_min']:.3f}**. "
              f"Faixas no teste: atenção {res['bands']['attention']}, revisão humana {res['bands']['human_review']}, "
              f"sem ação {res['bands']['likely_no_action']}.", "",
              "| Variável | Coeficiente (padronizado) |", "|---|---|"]
        L += [f"| {QUESTION.get(n, n)} | {w:+.3f} |" for n, w in
              sorted(zip(art["features"], art["coef"]), key=lambda t: -abs(t[1]))]
        L += ["", "Curva de confiabilidade **sem** recalibração (P prevista × fração real de \"sem ação\"): " + "; ".join(
            f"{r['bin_low']:.1f}–{r['bin_high']:.1f}: {r['mean_pred']:.2f} × {r['frac_positive']:.2f} (n={r['n']})"
            for r in res["reliability_before_recalibration"]) + ".", ""]
        L += ["Curva de confiabilidade **com** recalibração: " + "; ".join(
            f"{r['bin_low']:.1f}–{r['bin_high']:.1f}: {r['mean_pred']:.2f} × {r['frac_positive']:.2f} (n={r['n']})"
            for r in res["reliability"]) + ".", ""]
    L += ["## Como ler", "",
          "- Positivo no coeficiente = a resposta aumenta P(sem ação).",
          "- Precisão da faixa \"sem ação\" abaixo de 90% no teste indica que o corte escolhido na calibração não "
          "generalizou para as issues mais recentes.",
          "- A recalibração de Platt só é usada se melhora o Brier na metade da calibração que não a ajustou, com ao menos "
          "100 issues. O mínimo de 100 foi escolhido depois de ver uma régua aprendida com 46 issues piorar o TypeScript no "
          "teste (0,255 → 0,293); registrado aqui por transparência.",
          "- Faixa vazia significa que, com o sinal atual, não dá para garantir 90% de precisão: as issues ficam em "
          "revisão humana, que é o comportamento seguro.", ""]
    return "\n".join(L)
