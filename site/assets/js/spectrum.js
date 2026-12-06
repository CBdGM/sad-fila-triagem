// Espectro de P(sem ação): cada issue com P vira um ponto na horizontal (0 = precisa de ação, 1 = sem ação),
// com a cor da faixa. A altura é só para os pontos não se sobreporem (enxame determinístico por número da issue),
// não carrega dado. Os pontos entram assentando em seus lugares; com movimento reduzido, aparecem prontos.
import { cssVar } from "./ui.js";

const COLOR_VAR = { attention: "--band-attention", human_review: "--band-review", likely_no_action: "--band-noaction" };

// Pseudoaleatório estável: a mesma issue cai sempre na mesma altura.
function hash(n) {
  let x = n | 0;
  x = Math.imul(x ^ (x >>> 16), 0x45d9f3b);
  x = Math.imul(x ^ (x >>> 16), 0x45d9f3b);
  return ((x ^ (x >>> 16)) >>> 0) / 4294967296;
}

export function createSpectrum(canvas) {
  const ctx = canvas.getContext("2d");
  const reduce = matchMedia("(prefers-reduced-motion: reduce)");
  let points = [];
  let raf = 0;
  let start = 0;

  function layout(items) {
    const w = canvas.clientWidth;
    const h = canvas.clientHeight;
    const pad = 8;
    // Densidade por coluna para espalhar mais onde há mais pontos.
    const cols = Math.max(1, Math.floor(w / 3));
    const density = new Array(cols).fill(0);
    const withP = items.filter((it) => it.p_no_action != null);
    for (const it of withP) density[Math.min(cols - 1, Math.floor(it.p_no_action * cols))]++;
    const peak = Math.max(1, ...density);
    return withP.map((it) => {
      const col = Math.min(cols - 1, Math.floor(it.p_no_action * cols));
      const spread = 0.18 + 0.82 * Math.sqrt(density[col] / peak);
      const r = hash(it.number * 31 + it.repo.length);
      const r2 = hash(it.number);
      return {
        band: it.band,
        x: pad + it.p_no_action * (w - 2 * pad),
        y: h / 2 + (r - 0.5) * spread * (h - 2 * pad),
        delay: r2 * 500,
      };
    });
  }

  function size() {
    const dpr = Math.min(window.devicePixelRatio || 1, 2);
    canvas.width = Math.round(canvas.clientWidth * dpr);
    canvas.height = Math.round(canvas.clientHeight * dpr);
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
  }

  function frame(now) {
    const t = now - start;
    const w = canvas.clientWidth;
    const h = canvas.clientHeight;
    ctx.clearRect(0, 0, w, h);
    const colors = Object.fromEntries(Object.entries(COLOR_VAR).map(([k, v]) => [k, cssVar(v)]));
    // linha do meio e graduação
    ctx.strokeStyle = cssVar("--line");
    ctx.lineWidth = 1;
    for (let i = 0; i <= 4; i++) {
      const x = Math.round(8 + (i / 4) * (w - 16)) + 0.5;
      ctx.beginPath();
      ctx.moveTo(x, 4);
      ctx.lineTo(x, h - 4);
      ctx.stroke();
    }
    let done = true;
    for (const p of points) {
      const k = reduce.matches ? 1 : Math.min(1, Math.max(0, (t - p.delay) / 700));
      if (k < 1) done = false;
      const e = 1 - Math.pow(1 - k, 4); // ease-out quart
      const x = w / 2 + (p.x - w / 2) * e;
      const y = h / 2 + (p.y - h / 2) * e;
      ctx.globalAlpha = 0.15 + 0.6 * e;
      ctx.fillStyle = colors[p.band];
      ctx.beginPath();
      ctx.arc(x, y, p.band === "human_review" ? 1.5 : 1.9, 0, Math.PI * 2);
      ctx.fill();
    }
    ctx.globalAlpha = 1;
    if (!done) raf = requestAnimationFrame(frame);
  }

  let lastItems = [];
  function draw(items, { animate = true } = {}) {
    lastItems = items;
    cancelAnimationFrame(raf);
    size();
    points = layout(items);
    start = performance.now() - (animate ? 0 : 1e6);
    raf = requestAnimationFrame(frame);
  }

  let rt = 0;
  new ResizeObserver(() => { clearTimeout(rt); rt = setTimeout(() => draw(lastItems, { animate: false }), 120); }).observe(canvas);
  document.addEventListener("sinal:theme", () => draw(lastItems, { animate: false }));
  return { draw };
}
