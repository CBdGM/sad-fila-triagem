// Página da fila: lê queue.json e metrics.json (publicados pelo job ao lado desta página) e monta a fila com
// filtros. Os filtros ficam na URL (?faixa=...&repo=...&sev=...&q=...&risco=1), então um link leva à mesma vista.
import {
  BANDS, BAND_ORDER, SEVERITIES, ICONS,
  esc, fmtInt, fmtP, fmtPct, fmtDate, fmtAgo, freshness,
  bandTag, sevTag, reasonTag, pMeter, contributions, initPage, initReveal,
} from "./ui.js";
import { createSpectrum } from "./spectrum.js";

const PAGE = 50;
const $ = (sel, root = document) => root.querySelector(sel);

const state = {
  queue: null,
  metrics: null,
  filtered: [],
  shown: 0,
  f: { q: "", band: "all", repo: "all", sev: "all", risk: false },
};

// ---------- URL ----------
function readUrl() {
  const u = new URLSearchParams(location.search);
  const band = u.get("faixa");
  state.f.band = BANDS[band] ? band : "all";
  state.f.repo = u.get("repo") || "all";
  state.f.sev = SEVERITIES[u.get("sev")] ? u.get("sev") : "all";
  state.f.q = u.get("q") || "";
  state.f.risk = u.get("risco") === "1";
}
function writeUrl() {
  const u = new URLSearchParams();
  if (state.f.band !== "all") u.set("faixa", state.f.band);
  if (state.f.repo !== "all") u.set("repo", state.f.repo);
  if (state.f.sev !== "all") u.set("sev", state.f.sev);
  if (state.f.q) u.set("q", state.f.q);
  if (state.f.risk) u.set("risco", "1");
  const qs = u.toString();
  history.replaceState(null, "", qs ? `?${qs}` : location.pathname);
}

// ---------- Filtro ----------
/** Severidade alta numa issue "provavelmente sem ação": a regra de segurança ainda está em decisão no grupo. */
const isRisk = (it) => it.band === "likely_no_action" && (it.severity === "critical" || it.severity === "high");

function matches(it, f, { ignoreBand = false } = {}) {
  if (!ignoreBand && f.band !== "all" && it.band !== f.band) return false;
  if (f.repo !== "all" && it.repo !== f.repo) return false;
  if (f.sev !== "all" && it.severity !== f.sev) return false;
  if (f.risk && !isRisk(it)) return false;
  if (f.q) {
    const q = f.q.toLowerCase().replace(/^#/, "");
    const hay = `${it.title} ${it.number} ${it.repo} ${(it.labels || []).join(" ")}`.toLowerCase();
    if (!q.split(/\s+/).every((w) => hay.includes(w))) return false;
  }
  return true;
}

// ---------- Renderização ----------
function renderHero() {
  const q = state.queue;
  const oldest = q.repos.map((r) => r.last_success_at).filter(Boolean).sort()[0];
  const fr = freshness(oldest);
  $("#fresh").className = `fresh ${fr.cls}`;
  $("#fresh").textContent = oldest ? `Coleta mais antiga ${fmtAgo(oldest)}` : "Sem coleta";
  $("#generated").textContent = `Fila gerada em ${fmtDate(q.generated_at)}`;
  const models = [...new Set(q.repos.map((r) => r.model))].join(", ");
  $("#model").textContent = models;
}

function renderStats() {
  const items = state.queue.items.filter((it) => matches(it, state.f, { ignoreBand: true }));
  const total = items.length || 1;
  $("#stat-total .stat__value").textContent = fmtInt(items.length);
  for (const b of BAND_ORDER) {
    const n = items.filter((it) => it.band === b).length;
    const el = $(`[data-stat="${b}"]`);
    el.querySelector(".stat__value").textContent = fmtInt(n);
    el.querySelector(".stat__bar > i").style.setProperty("--w", `${(n / total) * 100}%`);
    el.setAttribute("aria-pressed", String(state.f.band === b));
    el.querySelector(".stat__note").textContent = b === "attention" && n === 0
      ? "Nenhum calibrador chega a 90% de precisão para “com ação”."
      : `${fmtPct(n / total, 1)} das abertas filtradas`;
    const count = document.querySelector(`label[for="band-${b}"] .count`);
    if (count) count.textContent = fmtInt(n);
  }
  const all = document.querySelector('label[for="band-all"] .count');
  if (all) all.textContent = fmtInt(items.length);
}

function renderRepos() {
  const grid = $("#repos");
  grid.innerHTML = state.queue.repos.map((r, i) => {
    const [owner, name] = r.repo.split("/");
    const fr = freshness(r.last_success_at);
    const c = r.counts;
    const n = c.attention + c.human_review + c.likely_no_action;
    const cal = r.calibrator
      ? `<span class="chip chip--mono" title="Versão do calibrador">${esc(r.calibrator)}</span>`
      : `<span class="chip" title="Sem calibrador: tudo vai para revisão humana, sem P">sem calibrador</span>`;
    return `<button class="repo spotlight" data-repo="${esc(r.repo)}" data-reveal style="--reveal-i:${i}" aria-pressed="${state.f.repo === r.repo}">
      <div class="repo__head"><span class="repo__name"><span>${esc(owner)}/</span>${esc(name)}</span>${cal}</div>
      <div class="repo__split" aria-hidden="true"><i style="--n:${c.attention}"></i><i style="--n:${c.human_review}"></i><i style="--n:${c.likely_no_action}"></i></div>
      <div class="repo__foot t-meta"><span class="t-num">${fmtInt(n)} abertas · ${fmtInt(c.likely_no_action)} sem ação</span><span class="fresh ${fr.cls}">${esc(fr.text)}</span></div>
    </button>`;
  }).join("");
  grid.querySelectorAll("[data-repo]").forEach((el) => el.addEventListener("click", () => {
    state.f.repo = state.f.repo === el.dataset.repo ? "all" : el.dataset.repo;
    $("#f-repo").value = state.f.repo;
    apply();
  }));
  initReveal(grid);
}

function issueHtml(it) {
  const labels = (it.labels || []).slice(0, 3).map((l) => `<span class="chip">${esc(l)}</span>`).join("");
  const more = (it.labels || []).length > 3 ? `<span class="chip">+${it.labels.length - 3}</span>` : "";
  const evidence = (it.evidence || []).map((e) => {
    const link = e.url ? ` <a class="link" href="${esc(e.url)}" target="_blank" rel="noopener">#${e.number}</a>` : "";
    return `<li>${esc(e.text)}${link}</li>`;
  }).join("");
  const risk = isRisk(it)
    ? `<div class="callout callout--warn">${ICONS.warn}<div><strong>Severidade ${SEVERITIES[it.severity].toLowerCase()} numa issue provavelmente sem ação.</strong> Confira antes de fechar: a regra de segurança para esse caso ainda está em decisão.</div></div>`
    : "";
  const why = it.p_no_action == null
    ? `<p class="t-body">Este repositório ainda não tem calibrador, ou a previsão do Jev foi feita com versões diferentes das dele. Sem P, a issue fica em revisão humana.</p>`
    : contributions(it.contributions);
  return `<details class="issue issue--${it.severity}">
    <summary><div class="issue__row">
      <div class="issue__main">
        <div class="issue__meta"><span>${esc(it.repo)}</span><span class="issue__num">#${it.number}</span><span aria-hidden="true">·</span><span title="${esc(fmtDate(it.created_at))}">aberta ${fmtAgo(it.created_at)}</span></div>
        <div class="issue__title">${esc(it.title)}</div>
        ${labels || more ? `<div class="issue__labels">${labels}${more}</div>` : ""}
      </div>
      <div class="issue__side">${sevTag(it.severity)}${reasonTag(it.reason)}${pMeter(it.p_no_action)}${bandTag(it.band)}<span class="issue__chev">${ICONS.chevron}</span></div>
    </div></summary>
    <div class="issue__details">
      <div class="stack" style="--stack-gap:var(--space-4)">
        ${risk}
        <div><h4 class="t-label">Por que esta faixa</h4><p class="t-body">${BANDS[it.band].hint}</p></div>
        ${evidence ? `<div><h4 class="t-label">Evidência</h4><ul class="issue__evidence">${evidence}</ul></div>` : ""}
        <dl class="issue__dates">
          <dt>Aberta</dt><dd>${fmtDate(it.created_at)}</dd>
          <dt>Atualizada</dt><dd>${fmtDate(it.updated_at)}</dd>
          <dt>Vista pela fila</dt><dd>${fmtDate(it.first_seen_at)}</dd>
        </dl>
        <div><a class="btn btn--secondary btn--sm" href="${esc(it.url)}" target="_blank" rel="noopener">Abrir no GitHub ${ICONS.external}</a></div>
      </div>
      <div class="stack" style="--stack-gap:var(--space-4)">
        <div><h4 class="t-label">P(sem ação)</h4>${pMeter(it.p_no_action, { large: true })}</div>
        <div><h4 class="t-label">Quanto cada pergunta pesou</h4>${why}</div>
      </div>
    </div>
  </details>`;
}

function emptyHtml() {
  if (state.f.band === "attention" && !state.f.q && !state.f.risk) {
    return `<div class="empty">${ICONS.inbox.replace("<svg", '<svg class="empty__icon"')}
      <div class="empty__title">Nada em “Atenção primeiro” por enquanto</div>
      <p>Esta faixa só recebe issues quando o calibrador do repositório consegue ≥ 90% de precisão para “com ação”. Hoje nenhum chega lá: o que precisa de olhar está em revisão humana, com menor P primeiro.</p>
      <button class="btn btn--secondary btn--sm" data-go-band="human_review">Ver revisão humana</button></div>`;
  }
  return `<div class="empty">${ICONS.search.replace("<svg", '<svg class="empty__icon"')}
    <div class="empty__title">Nenhuma issue com esses filtros</div>
    <p>Tente outra palavra, outro repositório ou limpe os filtros.</p>
    <button class="btn btn--secondary btn--sm" data-clear>Limpar filtros</button></div>`;
}

function renderList(reset = true) {
  const list = $("#lista");
  if (reset) { list.innerHTML = ""; state.shown = 0; }
  if (!state.filtered.length) {
    list.innerHTML = emptyHtml();
    list.querySelector("[data-clear]")?.addEventListener("click", clearFilters);
    list.querySelector("[data-go-band]")?.addEventListener("click", (e) => setBand(e.currentTarget.dataset.goBand));
  } else {
    const next = state.filtered.slice(state.shown, state.shown + PAGE);
    list.insertAdjacentHTML("beforeend", next.map(issueHtml).join(""));
    state.shown += next.length;
  }
  const rest = state.filtered.length - state.shown;
  $("#more").hidden = rest <= 0;
  $("#more").textContent = `Mostrar mais ${fmtInt(Math.min(PAGE, rest))}`;
  $("#status").textContent = state.filtered.length
    ? `Mostrando ${fmtInt(state.shown)} de ${fmtInt(state.filtered.length)} issues`
    : "Nenhuma issue";
}

let spectrum;
function renderSpectrum() {
  const items = state.queue.items.filter((it) => matches(it, state.f));
  const noP = items.filter((it) => it.p_no_action == null).length;
  $("#spectrum-note").textContent = noP
    ? `${fmtInt(items.length - noP)} issues com P · ${fmtInt(noP)} sem P (repositórios sem calibrador) ficam fora do espectro`
    : `${fmtInt(items.length)} issues com P`;
  spectrum.draw(items);
}

function apply() {
  writeUrl();
  state.filtered = state.queue.items.filter((it) => matches(it, state.f));
  document.querySelectorAll("#repos [data-repo]").forEach((el) => el.setAttribute("aria-pressed", String(state.f.repo === el.dataset.repo)));
  renderStats();
  renderList();
  renderSpectrum();
}

function setBand(b) {
  state.f.band = b;
  const radio = document.getElementById(`band-${b}`);
  if (radio) radio.checked = true;
  apply();
}
function clearFilters() {
  Object.assign(state.f, { q: "", band: "all", repo: "all", sev: "all", risk: false });
  syncControls();
  apply();
}

function syncControls() {
  $("#f-q").value = state.f.q;
  $("#f-repo").value = state.f.repo;
  $("#f-sev").value = state.f.sev;
  $("#f-risk").checked = state.f.risk;
  const radio = document.getElementById(`band-${state.f.band}`);
  if (radio) radio.checked = true;
}

function renderMetrics() {
  const box = $("#metricas-lista");
  const evs = state.metrics?.evaluations || [];
  if (!evs.length) {
    box.innerHTML = `<div class="card"><div class="empty"><div class="empty__title">Sem avaliações publicadas</div><p>O metrics.json ainda não traz avaliações.</p></div></div>`;
    return;
  }
  const metric = (label, v, { ref, fmt = fmtPct, hint = "" } = {}) =>
    `<div class="metric" title="${esc(hint)}"><span class="t-label">${label}</span>
      <span class="metric__value t-num ${v == null ? "metric__value--none" : ""}">${v == null ? "—" : fmt(v)}</span>
      <span class="metric__bar"><i style="--v:${v ?? 0}"></i>${ref != null ? `<b style="--ref:${ref}"></b>` : ""}</span></div>`;
  box.innerHTML = evs.map((e, i) => `<article class="card marks spotlight" data-reveal style="--reveal-i:${i}">
      <i class="mark mark--tl"></i><i class="mark mark--br"></i>
      <div class="split" style="margin-bottom:var(--space-6)">
        <div><div class="repo__name" style="font-size:var(--text-md)">${esc(e.repo)}</div>
        <div class="t-meta">${esc(e.model)} · teste ${esc(e.design)} · ${fmtInt(e.n)} issues</div></div>
        ${e.precision_no_action == null ? `<span class="band band--noaction">faixa “sem ação” vazia</span>` : `<span class="band band--review">faixa “sem ação” ativa</span>`}
      </div>
      <div class="grid-auto" style="--min:7.5rem;gap:var(--space-6)">
        ${metric("AUC", e.auc, { ref: 0.5, fmt: (v) => fmtP(v), hint: "0,5 = acaso; 1 = perfeito. O traço marca 0,5." })}
        ${metric("Precisão “sem ação”", e.precision_no_action, { ref: 0.9, hint: "O traço marca a meta de 90%." })}
        ${metric("Recall “sem ação”", e.recall_no_action)}
        ${metric("Cobertura", e.coverage, { hint: "Fração decidida sem ir para revisão humana." })}
        ${metric("Brier", e.brier, { fmt: (v) => fmtP(v), hint: "Erro quadrático da probabilidade: menor é melhor." })}
      </div></article>`).join("");
  initReveal(box);
}

function renderError(err) {
  $("#lista").innerHTML = `<div class="empty">${ICONS.warn.replace("<svg", '<svg class="empty__icon"')}
    <div class="empty__title">Não deu para carregar a fila</div>
    <p>${esc(err.message)}. O site lê <code>queue.json</code> na mesma pasta; para testar localmente, gere com
    <code>python -m publisher --out public</code> e sirva <code>public/</code>.</p>
    <button class="btn btn--secondary btn--sm" onclick="location.reload()">Tentar de novo</button></div>`;
  $("#status").textContent = "Erro ao carregar";
}

async function load() {
  const get = async (url) => {
    const r = await fetch(url, { cache: "no-cache" });
    if (!r.ok) throw new Error(`${url} respondeu ${r.status}`);
    return r.json();
  };
  try {
    const [queue, metrics] = await Promise.all([get("queue.json"), get("metrics.json").catch(() => null)]);
    state.queue = queue;
    state.metrics = metrics;
  } catch (err) {
    renderError(err);
    return;
  }
  readUrl();
  const repoSel = $("#f-repo");
  repoSel.insertAdjacentHTML("beforeend", state.queue.repos.map((r) => `<option value="${esc(r.repo)}">${esc(r.repo)}</option>`).join(""));
  if (!state.queue.repos.some((r) => r.repo === state.f.repo)) state.f.repo = "all";
  syncControls();
  document.body.classList.remove("is-loading");
  renderHero();
  renderRepos();
  renderMetrics();
  apply();
}

function bind() {
  let t = 0;
  $("#f-q").addEventListener("input", (e) => { clearTimeout(t); t = setTimeout(() => { state.f.q = e.target.value.trim(); apply(); }, 120); });
  $("#f-repo").addEventListener("change", (e) => { state.f.repo = e.target.value; apply(); });
  $("#f-sev").addEventListener("change", (e) => { state.f.sev = e.target.value; apply(); });
  $("#f-risk").addEventListener("change", (e) => { state.f.risk = e.target.checked; apply(); });
  document.querySelectorAll('input[name="band"]').forEach((r) => r.addEventListener("change", () => setBand(r.value)));
  document.querySelectorAll("[data-stat]").forEach((el) => el.addEventListener("click", () => {
    setBand(state.f.band === el.dataset.stat ? "all" : el.dataset.stat);
    $("#fila").scrollIntoView({ block: "start" });
  }));
  $("#stat-total").addEventListener("click", clearFilters);
  $("#more").addEventListener("click", () => renderList(false));
  // Sem rolagem infinita de propósito: as métricas e o rodapé ficam alcançáveis embaixo da fila.
  document.addEventListener("keydown", (e) => {
    const typing = /^(INPUT|SELECT|TEXTAREA)$/.test(document.activeElement?.tagName);
    if (e.key === "/" && !typing) { e.preventDefault(); $("#f-q").focus(); }
    if (e.key === "Escape" && document.activeElement === $("#f-q")) { $("#f-q").value = ""; state.f.q = ""; apply(); }
  });
}

initPage();
spectrum = createSpectrum($("#spectrum-canvas"));
bind();
load();
