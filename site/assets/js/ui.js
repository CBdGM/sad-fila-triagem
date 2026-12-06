// Sinal — utilitários compartilhados pelas páginas: vocabulário do produto, formatação, ícones, tema,
// revelação ao rolar e holofote dos cartões. Sem dependências e sem build: módulo ES servido direto pelo Pages.

// ---------- Vocabulário (os mesmos valores de contracts/queue.schema.json) ----------
export const BANDS = {
  attention: { label: "Atenção primeiro", short: "Atenção", cls: "attention",
    hint: "Defeito provável que pede ação: ordenado pela severidade e pela data." },
  human_review: { label: "Revisão humana", short: "Revisão", cls: "review",
    hint: "O calibrador não tem confiança suficiente: menor P(sem ação) primeiro." },
  likely_no_action: { label: "Provavelmente sem ação", short: "Sem ação", cls: "noaction",
    hint: "Precisão estimada ≥ 90% de fechar sem ação: maior P primeiro, sempre com o motivo." },
};
export const BAND_ORDER = ["attention", "human_review", "likely_no_action"];

export const SEVERITIES = { critical: "Crítica", high: "Alta", medium: "Média", low: "Baixa" };
export const SEVERITY_ORDER = ["critical", "high", "medium", "low"];

export const REASONS = {
  duplicate: "Duplicata",
  needs_info: "Falta informação",
  usage_question: "Dúvida de uso",
  out_of_scope: "Fora do escopo",
  other: "Outro",
};

export const QUESTIONS = {
  is_defect: "É defeito?",
  actionable: "Dá para agir?",
  enough_info: "Tem informação para reproduzir?",
  usage_question: "É dúvida de uso?",
  severity: "Severidade",
  in_scope: "Está no escopo?",
  duplicates: "Repete outra issue?",
};

// ---------- Formatação ----------
const nf = new Intl.NumberFormat("pt-BR");
export const fmtInt = (n) => nf.format(n);
export const fmtP = (p) => (p == null ? "—" : p.toLocaleString("pt-BR", { minimumFractionDigits: 2, maximumFractionDigits: 2 }));
export const fmtPct = (v, digits = 0) =>
  v == null ? "—" : `${(v * 100).toLocaleString("pt-BR", { maximumFractionDigits: digits })}%`;
export const fmtDate = (iso) =>
  new Date(iso).toLocaleString("pt-BR", { day: "2-digit", month: "short", year: "numeric", hour: "2-digit", minute: "2-digit" });

const rtf = new Intl.RelativeTimeFormat("pt-BR", { numeric: "auto" });
export function fmtAgo(iso, now = Date.now()) {
  const s = (new Date(iso).getTime() - now) / 1000;
  const steps = [[60, "second"], [60, "minute"], [24, "hour"], [30, "day"], [12, "month"], [Infinity, "year"]];
  let v = s;
  for (const [k, unit] of steps) {
    if (Math.abs(v) < k) return rtf.format(Math.round(v), unit);
    v /= k;
  }
  return "";
}
export const hoursSince = (iso, now = Date.now()) => (now - new Date(iso).getTime()) / 36e5;

/** Frescor da coleta: ok até 24 h, atenção até 36 h (limite da auditoria), atrasada depois. */
export function freshness(iso, now = Date.now()) {
  if (!iso) return { cls: "fresh--stale", text: "nunca coletado" };
  const h = hoursSince(iso, now);
  const cls = h <= 24 ? "" : h <= 36 ? "fresh--warn" : "fresh--stale";
  return { cls, text: `coletado ${fmtAgo(iso, now)}` };
}

const ESC = { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" };
export const esc = (s) => String(s ?? "").replace(/[&<>"']/g, (c) => ESC[c]);

// ---------- Ícones (traço 1.5, 16 px, currentColor) ----------
const svg = (d, extra = "") =>
  `<svg viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" ${extra}>${d}</svg>`;
export const ICONS = {
  search: svg('<circle cx="7" cy="7" r="4.5"/><path d="m10.5 10.5 3 3"/>'),
  chevron: svg('<path d="m4 6 4 4 4-4"/>'),
  external: svg('<path d="M9 3h4v4M13 3 7.5 8.5M11 9.5V13H3V5h3.5"/>'),
  info: svg('<circle cx="8" cy="8" r="6"/><path d="M8 7.5V11M8 5h.01"/>'),
  warn: svg('<path d="M8 2.5 14 13H2L8 2.5ZM8 6.5v3M8 11.2h.01"/>'),
  sun: svg('<circle cx="8" cy="8" r="2.8"/><path d="M8 1.5v1.2M8 13.3v1.2M1.5 8h1.2M13.3 8h1.2M3.4 3.4l.9.9M11.7 11.7l.9.9M3.4 12.6l.9-.9M11.7 4.3l.9-.9"/>'),
  moon: svg('<path d="M13 9.5A5.5 5.5 0 0 1 6.5 3a5.5 5.5 0 1 0 6.5 6.5Z"/>'),
  inbox: svg('<path d="M2 9.5 4 3.5h8l2 6M2 9.5V13h12V9.5M2 9.5h3.5l1 1.5h3l1-1.5H14"/>'),
  copy: svg('<rect x="5.5" y="5.5" width="8" height="8" rx="1.5"/><path d="M10.5 3H4a1 1 0 0 0-1 1v6.5"/>'),
  duplicate: svg('<rect x="2.5" y="2.5" width="7" height="7" rx="1.2"/><rect x="6.5" y="6.5" width="7" height="7" rx="1.2"/>'),
  needs_info: svg('<circle cx="8" cy="8" r="6"/><path d="M6.3 6.2a1.8 1.8 0 1 1 2.4 1.7c-.5.2-.7.6-.7 1.1v.3M8 11.3h.01"/>'),
  usage_question: svg('<path d="M3 3.5h10v7H8.5L5.5 13v-2.5H3v-7Z"/>'),
  out_of_scope: svg('<circle cx="8" cy="8" r="6"/><path d="m4 12 8-8"/>'),
  other: svg('<circle cx="4" cy="8" r=".6"/><circle cx="8" cy="8" r=".6"/><circle cx="12" cy="8" r=".6"/>'),
};

export const BRAND_MARK = `<svg class="brand__mark" viewBox="0 0 24 24" aria-hidden="true">
  <rect x="2" y="4" width="20" height="3" rx="1.5" fill="currentColor"/>
  <rect x="2" y="10.5" width="13" height="3" rx="1.5" fill="currentColor" opacity=".55"/>
  <rect x="2" y="17" width="7" height="3" rx="1.5" fill="currentColor" opacity=".25"/>
  <circle cx="19.5" cy="18.5" r="2.5" fill="var(--band-attention)"/>
</svg>`;

// ---------- Componentes como funções (retornam HTML; todo texto de dado passa por esc) ----------
export const bandTag = (band) => `<span class="band band--${BANDS[band].cls}">${BANDS[band].label}</span>`;

export const sevTag = (sev) =>
  `<span class="sev sev--${sev}" title="Severidade segundo o Jev"><span class="sev__bars" aria-hidden="true"><i></i><i></i><i></i><i></i></span>${SEVERITIES[sev]}</span>`;

export const reasonTag = (reason) =>
  reason ? `<span class="reason">${ICONS[reason] || ""}${REASONS[reason] || esc(reason)}</span>` : "";

export function pMeter(p, { large = false } = {}) {
  const cls = `pmeter${large ? " pmeter--lg" : ""}${p == null ? " pmeter--none" : ""}`;
  const label = p == null ? "Sem P: repositório sem calibrador" : `P(sem ação) = ${fmtP(p)}`;
  const fill = p == null ? "" : `<span class="pmeter__fill"></span><span class="pmeter__knob"></span>`;
  return `<span class="${cls}" style="--p:${p ?? 0}" role="img" aria-label="${label}" title="${label}">
    <span class="pmeter__track">${fill}</span><span class="pmeter__value">${fmtP(p)}</span></span>`;
}

export function contributions(list) {
  if (!list?.length) return "";
  const max = Math.max(...list.map((c) => Math.abs(c.weight)), 0.01);
  const rows = [...list]
    .sort((a, b) => Math.abs(b.weight) - Math.abs(a.weight))
    .map((c) => {
      const w = Math.abs(c.weight) / max;
      const dir = c.weight >= 0 ? "up" : "down";
      const sign = c.weight > 0 ? "+" : c.weight < 0 ? "−" : "";
      return `<div class="contrib__row"><span class="contrib__q">${QUESTIONS[c.question] || esc(c.question)}</span>
        <span class="contrib__axis"><span class="contrib__bar contrib__bar--${dir}" style="--w:${w.toFixed(3)}"></span></span>
        <span class="contrib__w">${sign}${Math.abs(c.weight).toLocaleString("pt-BR", { maximumFractionDigits: 2, minimumFractionDigits: 2 })}</span></div>`;
    })
    .join("");
  return `<div class="contrib" role="group" aria-label="Quanto cada pergunta pesou">${rows}
    <div class="contrib__row contrib__legend" aria-hidden="true"><span></span><span class="contrib__ends"><span>← precisa de ação</span><span>sem ação →</span></span><span></span></div></div>`;
}

// ---------- Comportamento ----------
const THEME_KEY = "sinal-tema";

/** Liga o botão de tema; o tema escolhido fica no navegador (se o navegador deixar guardar). */
export function initTheme(button) {
  const root = document.documentElement;
  let saved = null;
  try { saved = localStorage.getItem(THEME_KEY); } catch { /* armazenamento bloqueado: segue o sistema */ }
  if (saved) root.dataset.theme = saved;
  const current = () => root.dataset.theme || (matchMedia("(prefers-color-scheme: light)").matches ? "light" : "dark");
  const paint = () => {
    const t = current();
    button.innerHTML = t === "dark" ? ICONS.sun : ICONS.moon;
    button.setAttribute("aria-label", t === "dark" ? "Usar tema claro" : "Usar tema escuro");
  };
  button?.addEventListener("click", () => {
    root.dataset.theme = current() === "dark" ? "light" : "dark";
    try { localStorage.setItem(THEME_KEY, root.dataset.theme); } catch { /* idem */ }
    paint();
    document.dispatchEvent(new CustomEvent("sinal:theme"));
  });
  if (button) paint();
}

/** Revela [data-reveal] quando entra na tela. */
export function initReveal(root = document) {
  const els = root.querySelectorAll("[data-reveal]:not(.is-in)");
  if (!("IntersectionObserver" in window)) { els.forEach((el) => el.classList.add("is-in")); return; }
  const io = new IntersectionObserver((entries) => {
    for (const e of entries) if (e.isIntersecting) { e.target.classList.add("is-in"); io.unobserve(e.target); }
  }, { rootMargin: "0px 0px -8% 0px" });
  els.forEach((el) => io.observe(el));
}

/** Holofote: atualiza --mx/--my dos .spotlight sob o cursor (delegação, um único ouvinte). */
export function initSpotlight() {
  document.addEventListener("pointermove", (ev) => {
    const el = ev.target.closest?.(".spotlight");
    if (!el) return;
    const r = el.getBoundingClientRect();
    el.style.setProperty("--mx", `${ev.clientX - r.left}px`);
    el.style.setProperty("--my", `${ev.clientY - r.top}px`);
  }, { passive: true });
}

export const cssVar = (name, el = document.documentElement) => getComputedStyle(el).getPropertyValue(name).trim();

/** Troca <span data-icon="nome" class="..."> pelo SVG do ícone, mantendo as classes. */
export function hydrateIcons(root = document) {
  root.querySelectorAll("[data-icon]").forEach((el) => {
    const tpl = document.createElement("template");
    tpl.innerHTML = ICONS[el.dataset.icon] || "";
    const icon = tpl.content.firstElementChild;
    if (!icon) { el.remove(); return; }
    if (el.className) icon.setAttribute("class", el.className);
    el.replaceWith(icon);
  });
}

export function initPage() {
  document.documentElement.classList.remove("no-js");
  initTheme(document.querySelector("[data-theme-toggle]"));
  initReveal();
  initSpotlight();
  hydrateIcons();
  document.querySelectorAll("[data-brand]").forEach((el) => { el.insertAdjacentHTML("afterbegin", BRAND_MARK); });
}
