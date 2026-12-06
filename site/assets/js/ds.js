// Página do design system: amostras de cor lidas ao vivo dos tokens, escalas, demonstrações de movimento e
// componentes montados com as mesmas funções da fila (ui.js), a partir de itens de exemplo no formato do contrato.
import {
  BANDS, BAND_ORDER, SEVERITIES, SEVERITY_ORDER,
  bandTag, sevTag, reasonTag, pMeter, contributions, cssVar, initPage, initReveal, hydrateIcons, ICONS, esc, fmtP, fmtPct,
} from "./ui.js";

// Itens de exemplo (mesmo formato de contracts/queue.schema.json).
const SAMPLE = [
  {
    repo: "microsoft/vscode", number: 351472, url: "https://github.com/microsoft/vscode/issues/351472",
    title: "connection issue?", labels: [], severity: "high", band: "likely_no_action", p_no_action: 0.97,
    reason: "needs_info", created_at: "2026-12-01T17:26:58Z",
    contributions: [
      { question: "actionable", weight: 1.21 }, { question: "is_defect", weight: 0.79 },
      { question: "severity", weight: 0.5 }, { question: "enough_info", weight: 0.17 },
      { question: "usage_question", weight: -0.13 },
    ],
    evidence: [{ kind: "needs_info", text: "O Jev estima 48% de chance de faltar informação para reproduzir." }],
  },
  {
    repo: "godotengine/godot", number: 124489, url: "https://github.com/godotengine/godot/issues/124489",
    title: "Script editor: \"Index p_gutter = -1 is out of bounds\" error spam from safe-lines gutter coloring",
    labels: ["bug", "topic:editor"], severity: "medium", band: "human_review", p_no_action: 0.11, reason: null,
    created_at: "2026-10-02T10:00:00Z",
    contributions: [
      { question: "is_defect", weight: -1.4 }, { question: "enough_info", weight: -0.9 }, { question: "actionable", weight: -0.7 },
    ],
    evidence: [],
  },
  {
    repo: "apache/airflow", number: 75121, url: "https://github.com/apache/airflow/issues/75121",
    title: "Support custom timezones in the calendar view", labels: ["kind:feature"], severity: "low",
    band: "human_review", p_no_action: null, reason: null, created_at: "2026-11-20T10:00:00Z", evidence: [],
  },
];

function swatches() {
  document.querySelectorAll("[data-swatches]").forEach((box) => {
    box.innerHTML = box.dataset.swatches.split(",").map((pair) => {
      const [v, name] = pair.split(":");
      return `<div class="swatch"><div class="swatch__chip" style="--c:var(${v})"></div>
        <div class="swatch__info"><span class="swatch__name">${esc(name)}</span><span class="swatch__val" data-var="${v}">${v}</span></div></div>`;
    }).join("");
  });
  paintValues();
}
function paintValues() {
  document.querySelectorAll("[data-var]").forEach((el) => {
    const raw = cssVar(el.dataset.var);
    el.textContent = `${el.dataset.var.replace("--", "")} · ${raw.startsWith("var(") || raw.length > 28 ? "…" : raw}`;
  });
}

function spaceScale() {
  const steps = ["1", "2", "3", "4", "5", "6", "8", "10", "12", "16", "24"];
  document.getElementById("space-scale").innerHTML = steps.map((s) => {
    const px = parseFloat(cssVar(`--space-${s}`)) * 16;
    return `<div class="scale-row"><code>--space-${s}</code><span class="t-num t-subtle">${px} px</span><span class="scale-row__bar" style="--w:${px}px"></span></div>`;
  }).join("");
}

function motion() {
  const demos = [
    ["--dur-fast", "--ease-out", "hover, cor, fundo"],
    ["--dur-base", "--ease-out", "abrir item, foco"],
    ["--dur-base", "--ease-spring", "interruptor (único que quica)"],
    ["--dur-slow", "--ease-in-out", "barras dos números"],
    ["--dur-reveal", "--ease-out", "revelação ao rolar"],
  ];
  const box = document.getElementById("motion-demos");
  box.innerHTML = demos.map(([d, e, use]) => `<div class="scale-row" style="grid-template-columns:14rem 1fr">
      <span><code>${d}</code> · <code>${e}</code><br><span class="t-meta">${use}</span></span>
      <div class="motion-track"><span class="motion-ball" style="--d:var(${d});--e:var(${e})"></span></div></div>`).join("");
  const play = () => {
    box.querySelectorAll(".motion-track").forEach((t) => t.classList.remove("is-go"));
    requestAnimationFrame(() => requestAnimationFrame(() => box.querySelectorAll(".motion-track").forEach((t) => t.classList.add("is-go"))));
  };
  document.getElementById("motion-play").addEventListener("click", play);
  new IntersectionObserver((es, io) => { if (es[0].isIntersecting) { play(); io.disconnect(); } }, { threshold: 0.5 }).observe(box);
}

function render(name, html) {
  document.querySelectorAll(`[data-render="${name}"]`).forEach((el) => { el.innerHTML = html; });
}

function components() {
  render("bands", BAND_ORDER.map(bandTag).join(""));
  render("severities", SEVERITY_ORDER.map(sevTag).join(""));
  render("reasons", ["duplicate", "needs_info", "usage_question", "out_of_scope"].map(reasonTag).join(""));
  render("pmeters", `
    <div class="cluster" style="--cluster-gap:var(--space-6)">${[0.08, 0.47, 0.86, 0.97, null].map((p) => pMeter(p)).join("")}</div>
    <div style="max-width:28rem">${pMeter(0.47, { large: true })}</div>
    <div style="max-width:36rem">${contributions(SAMPLE[0].contributions)}</div>`);

  const stat = (b, n, total) => `<div class="stat stat--${BANDS[b].cls}"><span class="stat__head">${bandTag(b)}</span>
    <span class="stat__value">${n.toLocaleString("pt-BR")}</span><span class="stat__note">${fmtPct(n / total, 1)} das abertas</span>
    <span class="stat__bar"><i style="--w:${(n / total) * 100}%"></i></span></div>`;
  const metric = (label, v, ref, fmt = fmtPct) => `<div class="metric"><span class="t-label">${label}</span>
    <span class="metric__value t-num">${fmt(v)}</span><span class="metric__bar"><i style="--v:${v}"></i>${ref != null ? `<b style="--ref:${ref}"></b>` : ""}</span></div>`;
  render("surfaces", `
    ${stat("human_review", 5389, 5688)}
    ${stat("likely_no_action", 299, 5688)}
    <div class="repo spotlight"><div class="repo__head"><span class="repo__name"><span>microsoft/</span>vscode</span><span class="chip chip--mono">cal-1</span></div>
      <div class="repo__split"><i style="--n:0"></i><i style="--n:1448"></i><i style="--n:299"></i></div>
      <div class="repo__foot t-meta"><span class="t-num">1.747 abertas · 299 sem ação</span><span class="fresh">coletado há 3 horas</span></div></div>
    <div class="card spotlight marks"><i class="mark mark--tl"></i><i class="mark mark--br"></i>
      <div class="stack">${metric("AUC", 0.826, 0.5, fmtP)}${metric("Precisão “sem ação”", 0.936, 0.9)}</div></div>`);

  render("issues", SAMPLE.map((it, i) => `<details class="issue issue--${it.severity}"${i === 0 ? " open" : ""}>
    <summary><div class="issue__row"><div class="issue__main">
      <div class="issue__meta"><span>${esc(it.repo)}</span><span class="issue__num">#${it.number}</span></div>
      <div class="issue__title">${esc(it.title)}</div>
      ${it.labels.length ? `<div class="issue__labels">${it.labels.map((l) => `<span class="chip">${esc(l)}</span>`).join("")}</div>` : ""}
    </div><div class="issue__side">${sevTag(it.severity)}${reasonTag(it.reason)}${pMeter(it.p_no_action)}${bandTag(it.band)}<span class="issue__chev">${ICONS.chevron}</span></div></div></summary>
    <div class="issue__details">
      <div class="stack">${it.band === "likely_no_action" && (it.severity === "high" || it.severity === "critical")
        ? `<div class="callout callout--warn">${ICONS.warn}<div><strong>Severidade ${SEVERITIES[it.severity].toLowerCase()} numa issue provavelmente sem ação.</strong> Confira antes de fechar.</div></div>` : ""}
        <div><h4 class="t-label">Por que esta faixa</h4><p class="t-body">${BANDS[it.band].hint}</p></div>
        ${it.evidence.length ? `<div><h4 class="t-label">Evidência</h4><ul class="issue__evidence">${it.evidence.map((e) => `<li>${esc(e.text)}</li>`).join("")}</ul></div>` : ""}</div>
      <div class="stack"><div><h4 class="t-label">P(sem ação)</h4>${pMeter(it.p_no_action, { large: true })}</div>
        <div><h4 class="t-label">Quanto cada pergunta pesou</h4>${it.contributions ? contributions(it.contributions) : `<p class="t-body">Sem calibrador neste repositório: sem P, a issue fica em revisão humana.</p>`}</div></div>
    </div></details>`).join(""));
}

initPage();
swatches();
spaceScale();
motion();
components();
hydrateIcons();
initReveal();
document.addEventListener("sinal:theme", paintValues);
