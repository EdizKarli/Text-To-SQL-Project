"use strict";

const OUTCOMES = ["correct", "wrong_result", "execution_error", "timeout", "missing"];
const OUT_LABEL = { correct: "correct", wrong_result: "wrong result", execution_error: "SQL error", timeout: "timeout", missing: "missing" };
const OUT_COLOR = { correct: "var(--ok)", wrong_result: "var(--warn)", execution_error: "var(--bad)", timeout: "var(--to)", missing: "var(--miss)" };
const DIFFS = ["easy", "moderate", "hard"];
const STYLES = ["casual", "schema_aware", "business_executive", "vague"];
const STYLE_LABEL = { casual: "casual", schema_aware: "schema aware", business_executive: "business", vague: "vague" };
const VARIANTS = ["normal", "mixed", "cryptic"];
const TESTISH = (split) => (split === "test" || split === "holdout" ? "test" : "plain");
const CHANGE_LABEL = { fixed: "fixed in B", broken: "broken in B", both_right: "both right", both_wrong: "both wrong" };

const app = document.getElementById("app");
const cache = {};
const state = { runs: { sort: "EX", desc: true, sel: [] }, training: { sort: "date", desc: false }, run: {}, questions: {}, compare: {}, sqlVariant: "normal" };

/* ------------------------------------------------------------ helpers */

function esc(s) {
  return String(s ?? "").replace(/[&<>"']/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
}
function num(v, d = 1, suf = "") { return v === null || v === undefined || Number.isNaN(v) ? "–" : (+v).toFixed(d) + suf; }
function pct(v) { return num(v, 1, "%"); }
function badge(cls, text) { return `<span class="badge b-${esc(cls)}">${esc(text ?? cls)}</span>`; }
function outBadge(o) { return badge(o, OUT_LABEL[o] || o); }
function short(id) { return String(id).replace(/^pred_/, "").replace(/^(normal|mixed|cryptic)_/, ""); }
function enc(s) { return encodeURIComponent(s); }
async function api(path, opts) {
  const r = await fetch(path, opts);
  const data = await r.json();
  if (!r.ok) throw new Error(data.error || r.statusText);
  return data;
}
async function cached(key, path) {
  if (!cache[key]) cache[key] = api(path).catch(e => { delete cache[key]; throw e; });
  return cache[key];
}
function clearCache() { for (const k of Object.keys(cache)) delete cache[k]; }
function qs(obj) { return Object.entries(obj).filter(([, v]) => v !== "" && v != null).map(([k, v]) => `${k}=${enc(v)}`).join("&"); }

function bars(items, max = 100) {
  return `<div class="bars">${items.map(it => {
    const w = it.value == null ? 0 : Math.max(0, Math.min(100, (it.value / (it.max ?? max)) * 100));
    return `<div class="bar"><div title="${esc(it.title || it.label)}">${it.label}</div>
      <div class="track"><div class="fill" style="width:${w}%;background:${it.color || "var(--accent)"}"></div></div>
      <div class="val">${it.text ?? pct(it.value)}</div></div>`;
  }).join("")}</div>`;
}
function stack(counts, total) {
  total = total || OUTCOMES.reduce((a, o) => a + (counts[o] || 0), 0) || 1;
  return `<div class="stack">${OUTCOMES.filter(o => counts[o]).map(o =>
    `<div title="${OUT_LABEL[o]}: ${counts[o]}" style="width:${(counts[o] / total) * 100}%;background:${OUT_COLOR[o]}"></div>`).join("")}</div>
    <div class="legend">${OUTCOMES.filter(o => counts[o]).map(o => `<span><i style="background:${OUT_COLOR[o]}"></i>${OUT_LABEL[o]} ${counts[o]} (${num(100 * counts[o] / total, 1)}%)</span>`).join("")}</div>`;
}
function heatColor(v) {
  if (v == null) return "var(--panel2)";
  const a = 0.12 + 0.75 * (v / 100);
  return `color-mix(in srgb, var(--ok) ${Math.round(a * 100)}%, var(--panel))`;
}
function mini(c, n) {
  if (!n) return `<span class="muted small">no runs</span>`;
  return `<span class="mini"><div style="width:${(100 * c) / n}%"></div></span><span class="small">${c}/${n}</span>`;
}
function select(id, options, value, label) {
  return `<label class="f">${esc(label)}<select id="${id}">${options.map(o => {
    const [v, t] = Array.isArray(o) ? o : [o, o];
    return `<option value="${esc(v)}" ${String(v) === String(value ?? "") ? "selected" : ""}>${esc(t)}</option>`;
  }).join("")}</select></label>`;
}
function search(id, value, label = "Search", ph = "") {
  return `<label class="f">${esc(label)}<input type="search" id="${id}" value="${esc(value || "")}" placeholder="${esc(ph)}"></label>`;
}
function resultTable(ex, limit = 50) {
  if (!ex) return `<p class="muted">not run</p>`;
  if (ex.status !== "ok") return `<p class="err"><b>${esc(ex.status)}</b>: ${esc(ex.error)}</p>`;
  const rows = ex.rows.slice(0, limit);
  return `<div class="small muted">${ex.row_count} row${ex.row_count === 1 ? "" : "s"} · ${ex.columns.length} column${ex.columns.length === 1 ? "" : "s"} ${ex.ms != null ? `· ${num(ex.ms, 1)} ms` : ""}${ex.row_count > rows.length ? ` · first ${rows.length} shown` : ""}</div>
    <div class="scroll" style="max-height:320px"><table><thead><tr>${ex.columns.map(c => `<th>${esc(c)}</th>`).join("")}</tr></thead>
    <tbody>${rows.map(r => `<tr>${r.map(v => `<td class="mono">${v === null ? '<span class="muted">NULL</span>' : esc(v)}</td>`).join("")}</tr>`).join("")}</tbody></table></div>`;
}

/* A sortable table. cols: [{key, label, num, html(row), val(row)}] */
function sortable(el, cols, rows, st, onRow) {
  const draw = () => {
    const col = cols.find(c => c.key === st.sort) || cols[0];
    const val = col.val || (r => r[col.key]);
    const sorted = [...rows].sort((a, b) => {
      const x = val(a), y = val(b);
      if (x == null && y == null) return 0;
      if (x == null) return 1;
      if (y == null) return -1;
      return (x < y ? -1 : x > y ? 1 : 0) * (st.desc ? -1 : 1);
    });
    el.innerHTML = `<div class="scroll"><table><thead><tr>${cols.map(c =>
      `<th class="${c.nosort ? "" : "sort"} ${c.num ? "num" : ""}" data-k="${c.key}">${c.label}${st.sort === c.key ? (st.desc ? " ▾" : " ▴") : ""}</th>`).join("")}</tr></thead>
      <tbody>${sorted.map((r, i) => `<tr class="${onRow ? "click" : ""}" data-i="${rows.indexOf(r)}">${cols.map(c =>
        `<td class="${c.num ? "num" : ""} ${c.cls || ""}">${c.html ? c.html(r) : esc(r[c.key] ?? "–")}</td>`).join("")}</tr>`).join("") ||
      `<tr><td colspan="${cols.length}" class="empty">Nothing matches the filters.</td></tr>`}</tbody></table></div>`;
    el.querySelectorAll("th.sort").forEach(th => th.onclick = () => {
      const k = th.dataset.k;
      if (st.sort === k) st.desc = !st.desc; else { st.sort = k; st.desc = !!cols.find(c => c.key === k).num; }
      draw();
    });
    if (onRow) el.querySelectorAll("tbody tr[data-i]").forEach(tr => tr.onclick = e => {
      if (e.target.closest("a,input,button")) return;
      onRow(rows[+tr.dataset.i], e);
    });
  };
  draw();
}

/* ------------------------------------------------------------ overview */

const FLOW_DIAGRAM = `
<div class="diagram">
  <div class="box"><b>1. Question</b>One of 1920 questions (480 bases × 4 styles), in one schema: normal, mixed or cryptic.</div>
  <div class="arrow">→</div>
  <div class="box"><b>2. Model</b><b class="small muted" style="display:inline">one-pass:</b> full schema (+ dictionary) → SQL.<br>
    <b class="small muted" style="display:inline">two-pass:</b> Pass 1 picks tables (LLM or BM25), Pass 2 writes SQL, one retry on error.</div>
  <div class="arrow">→</div>
  <div class="box"><b>3. Run both SQLs</b>Model SQL and gold SQL run on the same SQLite file, read-only, 30 s limit.</div>
  <div class="arrow">→</div>
  <div class="box"><b>4. Compare results</b><b>relaxed (EX):</b> same rows and columns, any order, numbers to the gold's decimals.<br><b>strict:</b> same order too.</div>
  <div class="arrow">→</div>
  <div class="box"><b>5. Outcome</b>${outBadge("correct")} ${outBadge("wrong_result")} ${outBadge("execution_error")} ${outBadge("timeout")} ${outBadge("missing")}</div>
</div>
<div class="legend" style="margin-top:10px"><span><b>EX</b> = share correct (relaxed)</span><span><b>VER</b> = share whose SQL ran without error (right or wrong)</span><span><b>strict</b> = share correct with the same row and column order</span></div>`;

async function pageOverview() {
  const [o, runs] = await Promise.all([cached("overview", "/api/overview"), cached("runs", "/api/runs")]);
  app.innerHTML = `
  <h1>Overview</h1><p class="muted">Air cargo text-to-SQL benchmark: what is in it, and the best results so far.</p>
  <div class="tiles">
    <div class="tile"><div class="v">${o.questions}</div><div class="l">questions per schema</div></div>
    <div class="tile"><div class="v">${o.bases}</div><div class="l">base questions × 4 styles</div></div>
    <div class="tile"><div class="v">3</div><div class="l">schemas: normal, mixed, cryptic</div></div>
    <div class="tile"><div class="v">${o.databases.normal?.tables ?? "–"}</div><div class="l">tables, ${(o.databases.normal?.rows ?? 0).toLocaleString()} rows</div></div>
    <div class="tile"><div class="v">${o.runs}</div><div class="l">scored runs</div></div>
  </div>
  <div class="panel"><h2>How a question is scored</h2>${FLOW_DIAGRAM}
    <p class="small muted">Open any run, then any question, to see these steps with the real model output and results.</p></div>
  <div class="grid g3">
    ${VARIANTS.map(v => {
      const b = o.best[v];
      return `<div class="panel"><h2>Best on ${v}</h2>${b ? `<div class="tile" style="border:0;padding:0"><div class="v">${pct(b.EX)}</div>
        <div class="l">EX on ${b.questions} questions · ${esc(b.kind)} · ${esc(b.model)}</div></div>
        <p class="small"><a href="#/run/${enc(b.id)}">${esc(short(b.id))}</a></p>` : `<p class="muted">no runs yet</p>`}
        <p class="small muted">${o.runs_per_variant[v] || 0} runs on this schema</p></div>`;
    }).join("")}
  </div>
  <div class="grid g2">
    <div class="panel"><h2>Questions by difficulty and style</h2>
      <table><thead><tr><th></th>${STYLES.map(s => `<th class="num">${STYLE_LABEL[s]}</th>`).join("")}<th class="num">total</th></tr></thead>
      <tbody>${DIFFS.map(d => `<tr><td>${badge(d)}</td>${STYLES.map(s => `<td class="num"><a href="#/questions?${qs({ difficulty: d, style: s })}">${o.grid[d][s]}</a></td>`).join("")}<td class="num">${o.by_difficulty[d]}</td></tr>`).join("")}</tbody></table>
      <h3>Split (by base question)</h3>
      <table><thead><tr><th>part</th><th class="num">bases</th><th class="num">questions per schema</th><th>used for</th></tr></thead><tbody>
      ${[["train", "learning"], ["dev", "choosing when to stop"], ["test", "final score only"], ["holdout", "separate test set, never trained on"]].map(([p, u]) =>
        `<tr><td><a href="#/questions?split=${p}">${p}</a></td><td class="num">${o.split[p]?.bases ?? "–"}</td><td class="num">${o.split[p]?.questions_per_variant ?? "–"}</td><td class="muted">${u}</td></tr>`).join("")}</tbody></table>
    </div>
    <div class="panel"><h2>Databases</h2>
      <table><thead><tr><th>schema</th><th class="num">tables</th><th class="num">rows</th><th class="num">size</th><th></th></tr></thead><tbody>
      ${VARIANTS.map(v => `<tr><td>${v}</td><td class="num">${o.databases[v].tables}</td><td class="num">${o.databases[v].rows.toLocaleString()}</td><td class="num">${o.databases[v].size_mb} MB</td><td><a href="#/schema/${v}">schema</a> · <a href="#/sql?variant=${v}">query</a></td></tr>`).join("")}</tbody></table>
      <p class="small muted">Same data in all three. Only the names change: <b>normal</b> = clear names, <b>mixed</b> = some abbreviated, <b>cryptic</b> = codes like <code>tx7n.c04</code>.</p>
      <h3>Best EX by schema</h3>
      ${bars(VARIANTS.map(v => ({ label: v, value: o.best[v]?.EX })))}
    </div>
  </div>`;
}

/* ------------------------------------------------------------ runs */

async function pageRuns() {
  const runs = await cached("runs", "/api/runs");
  const st = state.runs;
  const kinds = [...new Set(runs.map(r => r.kind))].sort();
  const models = [...new Set(runs.map(r => r.model))].sort();
  app.innerHTML = `
  <div class="row spread"><div><h1>Runs</h1><p class="muted">Every <code>*_results.json</code> in <code>evaluation/predictions</code>. Click a run to open it. Tick two to compare.</p></div>
    <div class="row"><button id="cmp" disabled>Compare selected</button><button class="ghost" id="reload">Reload files</button></div></div>
  <div class="panel">
    <div class="filters">
      ${select("f-var", [["", "all"], ...VARIANTS], st.variant, "Schema")}
      ${select("f-kind", [["", "all"], ...kinds], st.kind, "Pipeline")}
      ${select("f-model", [["", "all"], ...models], st.model, "Model")}
      ${select("f-n", [["", "any"], ["120", "≥ 120"], ["192", "≥ 192"], ["480", "≥ 480"], ["960", "≥ 960"]], st.minN, "Questions")}
      ${search("f-q", st.q, "Search", "name, tag, linker…")}
    </div>
    <div id="tbl"></div>
  </div>
  <div class="panel"><h2>EX by difficulty <span class="muted small">(top 15 of the runs shown above)</span></h2><div id="chart"></div></div>`;

  const draw = () => {
    const q = (st.q || "").toLowerCase();
    const rows = runs.filter(r => (!st.variant || r.variant === st.variant) && (!st.kind || r.kind === st.kind) &&
      (!st.model || r.model === st.model) && (!st.minN || r.questions >= +st.minN) &&
      (!q || (r.id + " " + r.tags.join(" ") + " " + (r.linker || "")).toLowerCase().includes(q)));
    sortable(document.getElementById("tbl"), [
      { key: "sel", label: "", nosort: true, html: r => `<input type="checkbox" data-id="${esc(r.id)}" ${st.sel.includes(r.id) ? "checked" : ""}>` },
      { key: "id", label: "Run", html: r => `<a href="#/run/${enc(r.id)}">${esc(short(r.id))}</a><div>${r.tags.map(t => `<span class="chip">${esc(t)}</span>`).join("")}</div>` },
      { key: "variant", label: "Schema" },
      { key: "kind", label: "Pipeline" },
      { key: "model", label: "SQL model" },
      { key: "linker", label: "Pass 1", html: r => esc(r.linker || "–") },
      { key: "questions", label: "n", num: true },
      { key: "EX", label: "EX", num: true, html: r => `<b>${pct(r.EX)}</b>` },
      { key: "EX_strict", label: "strict", num: true, html: r => pct(r.EX_strict) },
      { key: "VER", label: "VER", num: true, html: r => pct(r.VER) },
      ...DIFFS.map(d => ({ key: d, label: d, num: true, val: r => r.by_difficulty[d], html: r => pct(r.by_difficulty[d]) })),
      { key: "latency", label: "s / q", num: true, html: r => num(r.latency, 2) },
      { key: "tokens", label: "tokens", num: true, html: r => num(r.tokens, 0) },
    ], rows, st, r => { location.hash = `#/run/${enc(r.id)}`; });
    document.querySelectorAll("#tbl input[type=checkbox]").forEach(cb => cb.onchange = () => {
      const id = cb.dataset.id;
      st.sel = cb.checked ? [...st.sel.filter(x => x !== id), id].slice(-2) : st.sel.filter(x => x !== id);
      document.querySelectorAll("#tbl input[type=checkbox]").forEach(c => c.checked = st.sel.includes(c.dataset.id));
      document.getElementById("cmp").disabled = st.sel.length !== 2;
    });
    document.getElementById("cmp").disabled = st.sel.length !== 2;
    const top = [...rows].sort((a, b) => (b.EX ?? -1) - (a.EX ?? -1)).slice(0, 15);
    document.getElementById("chart").innerHTML = top.length ? `
      <div class="legend" style="margin-bottom:8px">${DIFFS.map((d, i) => `<span><i style="background:${["var(--ok)", "var(--warn)", "var(--bad)"][i]}"></i>${d}</span>`).join("")}</div>
      <table><tbody>${top.map(r => `<tr><td class="small" style="width:40%"><a href="#/run/${enc(r.id)}">${esc(short(r.id))}</a> <span class="muted">${r.variant}</span></td>
      <td>${DIFFS.map((d, i) => `<div class="bar" style="grid-template-columns:1fr 54px"><div class="track" style="height:9px"><div class="fill" style="width:${r.by_difficulty[d] || 0}%;background:${["var(--ok)", "var(--warn)", "var(--bad)"][i]}"></div></div><div class="val small">${pct(r.by_difficulty[d])}</div></div>`).join("")}</td></tr>`).join("")}</tbody></table>` : `<p class="muted">no runs</p>`;
  };
  const bind = (id, key) => document.getElementById(id).addEventListener("input", e => { st[key] = e.target.value; draw(); });
  bind("f-var", "variant"); bind("f-kind", "kind"); bind("f-model", "model"); bind("f-n", "minN"); bind("f-q", "q");
  document.getElementById("cmp").onclick = () => { location.hash = `#/compare?${qs({ a: st.sel[0], b: st.sel[1] })}`; };
  document.getElementById("reload").onclick = () => { clearCache(); route(); };
  draw();
}

/* ------------------------------------------------------------ training runs */

const COND_LABEL = { A: "one pass, SQL only", B: "one pass, hint + SQL", P1: "pass 1 model", P2: "pass 2 SQL writer" };

function trainLabel(t) {
  const m = /^(plan\d)-/.exec(t.name);
  const what = m && t.condition === "P1" ? { plan2: "table finder", plan3: "hint writer" }[m[1]] || "pass 1 model"
    : m ? "SQL writer" : COND_LABEL[t.condition] || t.condition;
  return (m ? m[1].replace("plan", "plan ") + ", " : "") + what;
}

function lossChart(t) {
  const pts = [...t.loss, ...t.eval];
  if (!pts.length) return `<p class="muted">No loss values stored.</p>`;
  const W = 640, H = 220, L = 46, R = 12, T = 12, Bm = 32;
  const xmax = Math.max(...pts.map(p => p[0])) || 1, ymax = Math.max(...pts.map(p => p[1])) * 1.08 || 1;
  const x = v => L + (v / xmax) * (W - L - R), y = v => T + (1 - v / ymax) * (H - T - Bm);
  const ticks = [0, 0.25, 0.5, 0.75, 1].map(f => f * ymax);
  const line = t.loss.map(p => `${x(p[0]).toFixed(1)},${y(p[1]).toFixed(1)}`).join(" ");
  return `<svg viewBox="0 0 ${W} ${H}" style="width:100%;max-width:${W}px;height:auto" role="img" aria-label="loss by training step">
    ${ticks.map(v => `<line x1="${L}" x2="${W - R}" y1="${y(v)}" y2="${y(v)}" stroke="var(--line)"/>
      <text x="${L - 6}" y="${y(v) + 4}" text-anchor="end" font-size="11" fill="var(--muted)">${v.toFixed(2)}</text>`).join("")}
    <text x="${L}" y="${H - 8}" font-size="11" fill="var(--muted)">step 0</text>
    <text x="${W - R}" y="${H - 8}" text-anchor="end" font-size="11" fill="var(--muted)">step ${xmax}</text>
    <polyline points="${line}" fill="none" stroke="var(--accent)" stroke-width="2"/>
    ${t.eval.map(p => `<circle cx="${x(p[0])}" cy="${y(p[1])}" r="4.5" fill="var(--warn)"><title>dev loss ${p[1].toFixed(3)} at step ${p[0]}</title></circle>`).join("")}
  </svg>
  <div class="legend"><span><i style="background:var(--accent)"></i>training loss</span><span><i style="background:var(--warn)"></i>dev loss (end of each epoch)</span></div>`;
}

async function pageTraining() {
  const runs = await cached("training", "/api/training");
  const st = state.training;
  app.innerHTML = `
  <div class="row spread"><div><h1>Training</h1><p class="muted">Every fine-tuning run in <code>finetune/results</code> (and <code>finetune/runs</code>). Click a run for its loss curve, settings and test results.</p></div>
    <button class="ghost" id="reload">Reload files</button></div>
  <div class="panel"><div id="tbl"></div></div>`;
  const best = t => t.tests.filter(x => !x.tags.includes("smoke test"));
  sortable(document.getElementById("tbl"), [
    { key: "name", label: "Trained model", html: t => `<a href="#/training/${enc(t.name)}">${esc(t.name)}</a><div class="small muted">${esc(trainLabel(t))}</div>` },
    { key: "date", label: "Date" },
    { key: "data", label: "Data", cls: "mono small" },
    { key: "epochs", label: "epochs", num: true },
    { key: "train_examples", label: "train rows", num: true },
    { key: "minutes", label: "minutes", num: true, html: t => num(t.minutes, 1) },
    { key: "train_loss", label: "train loss", num: true, html: t => num(t.train_loss, 3) },
    { key: "dev_loss", label: "dev loss", num: true, html: t => num(t.dev_loss, 3) },
    ...VARIANTS.map(v => ({ key: "ex_" + v, label: `EX ${v}`, num: true,
      val: t => (best(t).find(x => x.variant === v && x.questions >= 100) || {}).EX,
      html: t => { const r = best(t).find(x => x.variant === v && x.questions >= 100); return r ? `<a href="#/run/${enc(r.id)}">${pct(r.EX)}</a>` : "–"; } })),
  ], runs, st, t => { location.hash = `#/training/${enc(t.name)}`; });
  document.getElementById("reload").onclick = () => { clearCache(); route(); };
}

async function pageTrainingRun(name) {
  const runs = await cached("training", "/api/training");
  const t = runs.find(x => x.name === name);
  if (!t) { app.innerHTML = `<div class="panel empty">No training run named ${esc(name)}.</div>`; return; }
  app.innerHTML = `
  <p><a href="#/training">← Training</a></p>
  <h1>${esc(t.name)}</h1><p class="muted">${esc(trainLabel(t))} · ${esc(t.model || "")} · <code>${esc(t.folder)}</code></p>
  <div class="tiles">
    <div class="tile"><div class="v">${num(t.minutes, 1)}</div><div class="l">minutes of training</div></div>
    <div class="tile"><div class="v">${esc(t.epochs ?? "–")}</div><div class="l">epochs (${esc(t.steps ?? "–")} steps)</div></div>
    <div class="tile"><div class="v">${esc(t.train_examples ?? "–")}</div><div class="l">training rows (+${esc(t.dev_examples ?? "–")} dev)</div></div>
    <div class="tile"><div class="v">${num(t.train_loss, 3)}</div><div class="l">training loss (mean)</div></div>
    <div class="tile"><div class="v">${num(t.dev_loss, 3)}</div><div class="l">best dev loss</div></div>
    <div class="tile"><div class="v">${num(t.tokens_mean, 0)}</div><div class="l">tokens per row (max ${num(t.tokens_max, 0)})</div></div>
  </div>
  <div class="grid g2">
    <div class="panel"><h2>Loss</h2>${lossChart(t)}</div>
    <div class="panel"><h2>Test runs with this model</h2>${t.tests.length ? `<table><thead><tr><th>Run</th><th>Schema</th><th>Used as</th><th class="num">n</th><th class="num">EX</th><th class="num">VER</th></tr></thead><tbody>
      ${t.tests.map(r => `<tr><td><a href="#/run/${enc(r.id)}">${esc(short(r.id))}</a><div>${r.tags.map(x => `<span class="chip">${esc(x)}</span>`).join("")}</div></td><td>${esc(r.variant)}</td><td>${esc(r.role)}</td>
      <td class="num">${esc(r.questions)}</td><td class="num"><b>${pct(r.EX)}</b></td><td class="num">${pct(r.VER)}</td></tr>`).join("")}</tbody></table>` : `<p class="muted">No test runs found for this model.</p>`}</div>
  </div>
  <div class="grid g2">
    <div class="panel"><h2>Settings</h2>${configKV(t.config)}</div>
    <div class="panel"><h2>Cluster logs</h2>${t.logs.length ? t.logs.map(l => `<div class="mono small">${esc(l)}</div>`).join("") : `<p class="muted">No logs stored.</p>`}</div>
  </div>`;
}

/* ------------------------------------------------------------ one run */

function configKV(run) {
  const keys = Object.keys(run || {});
  if (!keys.length) return `<p class="muted">No run settings stored.</p>`;
  return `<div class="kv">${keys.map(k => `<div>${esc(k)}</div><div class="mono">${esc(JSON.stringify(run[k]))}</div>`).join("")}</div>`;
}

async function pageRun(id) {
  const d = await cached("run:" + id, `/api/run?id=${enc(id)}`);
  const s = d.summary, o = s.overall;
  const st = state.run[id] = state.run[id] || { sort: "id", desc: false };
  const concepts = [...new Set(d.questions.flatMap(q => q.concepts))].sort();
  const p1 = d.questions.filter(q => q.pass1_all_tables != null);
  const retried = d.questions.filter(q => q.retried).length;
  const retriedOk = d.questions.filter(q => q.retried && q.outcome === "correct").length;
  const p1by = DIFFS.map(df => { const r = p1.filter(q => q.difficulty === df); return { label: df, value: r.length ? (100 * r.filter(q => q.pass1_all_tables).length) / r.length : null }; });
  const p1wrong = p1.filter(q => !q.pass1_all_tables);
  app.innerHTML = `
  <p class="small"><a href="#/runs">← all runs</a></p>
  <div class="row spread"><div><h1>${esc(short(id))}</h1>
    <div class="row">${badge("plain", d.variant)} ${badge("plain", d.kind)} ${badge("plain", d.model)} ${d.linker ? badge("plain", "Pass 1: " + d.linker) : ""} ${d.tags.map(t => `<span class="chip">${esc(t)}</span>`).join("")}</div></div>
    <a href="#/compare?a=${enc(id)}"><button class="ghost">Compare with…</button></a></div>
  <div class="tiles" style="margin-top:14px">
    <div class="tile"><div class="v">${pct(o.EX_pct)}</div><div class="l">EX (relaxed)</div></div>
    <div class="tile"><div class="v">${pct(o.EX_strict_pct)}</div><div class="l">EX strict</div></div>
    <div class="tile"><div class="v">${pct(o.VER_pct)}</div><div class="l">VER (SQL ran)</div></div>
    <div class="tile"><div class="v">${o.questions}</div><div class="l">questions${o.model_failures ? `, ${o.model_failures} model failures` : ""}</div></div>
    <div class="tile"><div class="v">${num(o.latency_mean_s, 2)} s</div><div class="l">per question (median ${num(o.latency_median_s, 2)}, p95 ${num(o.latency_p95_s, 2)})</div></div>
    <div class="tile"><div class="v">${num(o.tokens_mean, 0)}</div><div class="l">tokens written per question · ${num(o.tokens_per_s, 1)} tok/s</div></div>
  </div>
  <div class="panel"><h2>Outcomes</h2>${stack(o.outcomes, o.questions)}</div>
  <div class="grid g3">
    <div class="panel"><h2>EX by difficulty</h2>${bars(DIFFS.filter(df => s.by_difficulty[df]).map(df => ({ label: `${df} <span class="muted small">(${s.by_difficulty[df].questions})</span>`, value: s.by_difficulty[df].EX_pct })))}
      <h3>VER by difficulty</h3>${bars(DIFFS.filter(df => s.by_difficulty[df]).map(df => ({ label: df, value: s.by_difficulty[df].VER_pct, color: "var(--miss)" })))}</div>
    <div class="panel"><h2>EX by style</h2>${bars(STYLES.filter(x => s.by_style[x]).map(x => ({ label: STYLE_LABEL[x], value: s.by_style[x].EX_pct })))}
      <h3>Difficulty × style (EX %)</h3>
      <table class="heat"><thead><tr><th></th>${STYLES.map(x => `<th class="num small">${STYLE_LABEL[x]}</th>`).join("")}</tr></thead>
      <tbody>${Object.entries(s.ex_grid || {}).map(([df, row]) => `<tr><td style="text-align:left;font-weight:400">${df}</td>${STYLES.map(x => `<td style="background:${heatColor(row[x])}">${row[x] == null ? "–" : num(row[x], 0)}</td>`).join("")}</tr>`).join("")}</tbody></table></div>
    <div class="panel"><h2>Run settings</h2>${configKV(d.run)}
      ${p1.length ? `<h3>Pass 1: all needed tables found</h3>${bars(p1by)}<p class="small muted">${p1wrong.length} questions miss a needed table; Pass 2 can then never be right. <a href="#" id="p1miss">show them</a></p>` : ""}
      ${retried ? `<h3>Retries</h3><p class="small">${retried} questions needed a second try after an SQL error; ${retriedOk} of them ended correct.</p>` : ""}</div>
  </div>
  <div class="panel"><h2>Questions</h2>
    <div class="filters">
      ${select("q-d", [["", "all"], ...DIFFS], st.difficulty, "Difficulty")}
      ${select("q-s", [["", "all"], ...STYLES.map(x => [x, STYLE_LABEL[x]])], st.style, "Style")}
      ${select("q-o", [["", "all"], ["notcorrect", "not correct"], ...OUTCOMES.map(x => [x, OUT_LABEL[x]])], st.outcome, "Outcome")}
      ${select("q-sp", [["", "all"], "train", "dev", "test", "holdout"], st.split, "Split")}
      ${select("q-c", [["", "all"], ...concepts], st.concept, "Concept")}
      ${p1.length ? select("q-p1", [["", "all"], ["yes", "all tables found"], ["no", "a table missing"]], st.p1, "Pass 1") : ""}
      ${select("q-r", [["", "all"], ["yes", "retried"], ["no", "not retried"]], st.retry, "Retry")}
      ${search("q-q", st.q, "Search", "id, question, SQL…")}
      <span class="small muted" id="q-count"></span>
    </div><div id="qt"></div></div>`;

  const draw = () => {
    const q = (st.q || "").toLowerCase();
    const rows = d.questions.filter(r => (!st.difficulty || r.difficulty === st.difficulty) && (!st.style || r.style === st.style) &&
      (!st.outcome || (st.outcome === "notcorrect" ? r.outcome !== "correct" : r.outcome === st.outcome)) &&
      (!st.split || r.split === st.split) && (!st.concept || r.concepts.includes(st.concept)) &&
      (!st.p1 || (st.p1 === "yes") === !!r.pass1_all_tables) && (!st.retry || (st.retry === "yes") === !!r.retried) &&
      (!q || `${r.id} ${r.question} ${r.sql}`.toLowerCase().includes(q)));
    document.getElementById("q-count").textContent = `${rows.length} shown · ${rows.filter(r => r.outcome === "correct").length} correct (${num(rows.length ? 100 * rows.filter(r => r.outcome === "correct").length / rows.length : null, 1)}%)`;
    sortable(document.getElementById("qt"), [
      { key: "id", label: "id", cls: "nw", html: r => `<a href="#/flow/${enc(id)}/${enc(r.id)}">${esc(r.id)}</a>` },
      { key: "difficulty", label: "difficulty", val: r => DIFFS.indexOf(r.difficulty), html: r => badge(r.difficulty) },
      { key: "style", label: "style", html: r => STYLE_LABEL[r.style] || esc(r.style) },
      { key: "outcome", label: "outcome", val: r => OUTCOMES.indexOf(r.outcome), html: r => outBadge(r.outcome) + (r.strict_correct ? ' <span class="small muted">strict ✓</span>' : "") },
      { key: "question", label: "question", cls: "clip", html: r => `<span title="${esc(r.question)}">${esc(r.question)}</span>` },
      { key: "sql", label: "model SQL", cls: "clip mono", html: r => `<span title="${esc(r.sql)}">${esc(r.sql || "–")}</span>` },
      ...(p1.length ? [{ key: "p1", label: "Pass 1", val: r => r.pass1_all_tables, html: r => r.pass1_all_tables == null ? "–" : r.pass1_all_tables ? badge("yes", "ok") : badge("no", "missing") }] : []),
      { key: "latency_s", label: "s", num: true, html: r => num(r.latency_s, 2) + (r.retried ? ' <span class="badge b-timeout" title="retried">↻</span>' : "") },
      { key: "tokens", label: "tok", num: true, html: r => num(r.tokens, 0) },
    ], rows, st, r => { location.hash = `#/flow/${enc(id)}/${enc(r.id)}`; });
  };
  const bind = (el, key) => { const e = document.getElementById(el); if (e) e.addEventListener("input", ev => { st[key] = ev.target.value; draw(); }); };
  bind("q-d", "difficulty"); bind("q-s", "style"); bind("q-o", "outcome"); bind("q-sp", "split"); bind("q-c", "concept");
  bind("q-p1", "p1"); bind("q-r", "retry"); bind("q-q", "q");
  const pm = document.getElementById("p1miss");
  if (pm) pm.onclick = e => { e.preventDefault(); st.p1 = "no"; document.getElementById("q-p1").value = "no"; draw(); document.getElementById("qt").scrollIntoView({ behavior: "smooth" }); };
  draw();
}

/* ------------------------------------------------------------ evaluation flow for one question */

function step(n, cls, title, body, last) {
  return `<div class="step ${cls}"><div class="rail"><div class="dot">${n}</div>${last ? "" : '<div class="line"></div>'}</div>
    <div class="body"><h2>${title}</h2>${body}</div></div>`;
}
function tableChips(list, good, bad) {
  return (list || []).map(t => `<span class="chip" style="${bad && bad.includes(t) ? "border-color:var(--bad);color:var(--bad)" : good && good.includes(t) ? "border-color:var(--ok);color:var(--ok)" : ""}">${esc(t)}</span>`).join("") || '<span class="muted">none</span>';
}

async function pageFlow(rid, qid) {
  const [f, d] = await Promise.all([api(`/api/flow?run=${enc(rid)}&qid=${enc(qid)}`), cached("run:" + rid, `/api/run?id=${enc(rid)}`)]);
  const q = f.question;
  const ids = d.questions.map(x => x.id);
  const i = ids.indexOf(qid);
  const prev = ids[i - 1], next = ids[i + 1];
  const outcome = f.stored?.outcome || "missing";
  const steps = [];
  let n = 1;

  steps.push(step(n++, "", "Question", `
    <p style="font-size:16px;margin:0 0 8px">${esc(q.question)}</p>
    <div class="row">${badge(q.difficulty)} ${badge("plain", STYLE_LABEL[q.style])} ${q.split ? badge(TESTISH(q.split), q.split) : ""} ${q.concepts.map(c => `<span class="chip">${esc(c)}</span>`).join("")}</div>
    <p class="small muted" style="margin:8px 0 0">Expected answer: ${esc(q.answer_spec)} · <a href="#/question/${enc(q.id)}">this question in all schemas and runs</a></p>`));

  const raw = f.raw || {};
  if (f.pass1) {
    const p = f.pass1;
    const ok = !p.missing_tables.length;
    steps.push(step(n++, ok ? "ok" : "bad", `Pass 1: find the tables <span class="muted small">${esc(f.linker || "")} · ${num(p.seconds ?? raw.pass1_s, 2)} s</span>`, `
      <div class="kv">
        <div>tables kept</div><div>${tableChips(p.tables, p.gold_tables, [])}</div>
        <div>tables needed (gold)</div><div>${tableChips(p.gold_tables, p.tables, p.missing_tables)}</div>
        <div>missing</div><div>${p.missing_tables.length ? `<span class="err">${p.missing_tables.map(esc).join(", ")}</span> — Pass 2 cannot be right without it` : badge("yes", "none")}</div>
        <div>extra</div><div>${p.extra_tables.length ? p.extra_tables.map(esc).join(", ") : "none"}</div>
        ${p.output_text ? `<div>suggested output</div><div class="mono">${esc(p.output_text)}</div>` : ""}
        ${p.filter_text ? `<div>suggested filters</div><div class="mono">${esc(p.filter_text)}</div>` : ""}
        ${p.matches && p.matches.length ? `<div>value matches</div><div class="mono">${esc(JSON.stringify(p.matches))}</div>` : ""}
      </div>
      ${p.raw ? `<details><summary>raw Pass 1 output</summary><pre>${esc(p.raw)}</pre></details>` : ""}
      ${p.columns ? `<details><summary>columns passed to Pass 2 (${p.columns.length})</summary><div>${tableChips(p.columns)}</div></details>` : ""}`));
  }

  const attempts = raw.attempts || [];
  if (attempts.length) {
    steps.push(step(n++, raw.retried ? "warn" : "", `${f.pass1 ? "Pass 2: write the SQL" : "Model writes the SQL"} <span class="muted small">${attempts.length} attempt${attempts.length > 1 ? "s" : ""} · ${num(raw.pass2_s ?? raw.latency_s, 2)} s</span>`,
      attempts.map((a, k) => `<h3>Attempt ${k + 1} ${a.exec === "ok" ? badge("yes", "ran") : badge("no", a.exec || a.model_error || "failed")} <span class="muted small">${num(a.latency_s, 2)} s · ${a.eval_count ?? "–"} tokens · prompt ${a.prompt_eval_count ?? "–"} tokens</span></h3>
        <pre>${esc(a.raw || a.model_error || "")}</pre>
        ${a.exec_error ? `<p class="err small">SQL error: ${esc(a.exec_error)}${k + 1 < attempts.length ? " → sent back to the model for a second try" : ""}</p>` : ""}`).join("")));
  } else if (raw.raw !== undefined || raw.error) {
    steps.push(step(n++, raw.error ? "bad" : "", `Model writes the SQL <span class="muted small">${num(raw.latency_s, 2)} s · ${raw.eval_count ?? "–"} tokens · prompt ${raw.prompt_eval_count ?? "–"} tokens</span>`,
      `${raw.error ? `<p class="err">model error: ${esc(raw.error)}</p>` : ""}<pre>${esc(raw.raw || "")}</pre>
       <details><summary>all stored fields</summary><pre>${esc(JSON.stringify(raw, null, 2))}</pre></details>`));
  } else {
    steps.push(step(n++, "", "Model writes the SQL", `<p class="muted small">No raw model output stored for this run (no <code>_raw.json</code>).</p>`));
  }

  steps.push(step(n++, f.sql ? "" : "bad", "SQL taken from the answer", f.sql ? `<pre>${esc(f.sql)}</pre>
    <a href="#/sql?${qs({ variant: f.variant, sql: f.sql })}">open in SQL runner</a>` : `<p class="err">No SQL found → outcome “missing”.</p>`));

  const pe = f.pred_exec, ge = f.gold_exec;
  steps.push(step(n++, !pe ? "bad" : pe.status === "ok" ? "ok" : "bad", "Run both on the database", `
    <div class="grid g2"><div><h3>Model SQL result</h3>${resultTable(pe)}</div>
    <div><h3>Gold SQL result</h3>${resultTable(ge)}<details><summary>gold SQL</summary><pre>${esc(q.gold_sql)}</pre><a href="#/sql?${qs({ variant: f.variant, sql: q.gold_sql })}">open in SQL runner</a></details></div></div>`));

  const m = f.match;
  const cmp = m ? `<div class="kv">
      <div>same number of rows</div><div>${m.same_row_count ? badge("yes", "yes") : badge("no", `no (${pe.row_count} vs ${ge.row_count})`)}</div>
      <div>same number of columns</div><div>${m.same_col_count ? badge("yes", "yes") : badge("no", "no")}</div>
      <div>relaxed match (EX)</div><div>${m.relaxed ? badge("yes", "yes") : badge("no", "no")} <span class="small muted">any row and column order, numbers to the gold's decimals</span></div>
      <div>strict match</div><div>${m.strict ? badge("yes", "yes") : badge("no", "no")} <span class="small muted">same order too</span></div></div>`
    : `<p class="muted">Nothing to compare: the model SQL ${pe ? "did not run" : "is missing"}.</p>`;
  steps.push(step(n++, outcome === "correct" ? "ok" : "bad", "Compare and score", `${cmp}
    <p style="margin:10px 0 0">Outcome: ${outBadge(outcome)} ${f.stored?.strict_correct ? badge("yes", "strict ✓") : ""}</p>`, true));

  app.innerHTML = `
  <div class="row spread"><p class="small"><a href="#/run/${enc(rid)}">← ${esc(short(rid))}</a></p>
    <div class="row">${prev ? `<a href="#/flow/${enc(rid)}/${enc(prev)}"><button class="ghost">← ${esc(prev)}</button></a>` : ""}
    ${next ? `<a href="#/flow/${enc(rid)}/${enc(next)}"><button class="ghost">${esc(next)} →</button></a>` : ""}</div></div>
  <div class="row spread"><h1>${esc(q.id)} <span class="muted" style="font-weight:400">evaluation flow</span></h1><div>${outBadge(outcome)}</div></div>
  <p class="muted small">${esc(f.variant)} schema · ${esc(f.kind)} · ${esc(f.model)} — the results below are run again now, live.</p>
  <div class="flow">${steps.join("")}</div>
  ${f.hint ? `<div class="panel"><details><summary>Reference hint for this question (used for training B, not shown to the model here)</summary><pre>${esc(f.hint)}</pre></details></div>` : ""}`;
}

/* ------------------------------------------------------------ compare */

function delta(a, b, inverse) {
  if (a == null || b == null) return "–";
  const dv = b - a;
  const good = inverse ? dv < 0 : dv > 0;
  const color = Math.abs(dv) < 1e-9 ? "var(--muted)" : good ? "var(--ok)" : "var(--bad)";
  return `<span style="color:${color};font-weight:600">${dv > 0 ? "+" : ""}${dv.toFixed(Math.abs(dv) < 10 && !Number.isInteger(dv) ? 2 : 1)}</span>`;
}

async function pageCompare(params) {
  const runs = await cached("runs", "/api/runs");
  const a = params.get("a") || "", b = params.get("b") || "";
  const opts = (sel) => `<option value="">choose a run…</option>` + VARIANTS.map(v => `<optgroup label="${v}">${runs.filter(r => r.variant === v)
    .map(r => `<option value="${esc(r.id)}" ${r.id === sel ? "selected" : ""}>${esc(short(r.id))} (${pct(r.EX)}, n=${r.questions})</option>`).join("")}</optgroup>`).join("");
  app.innerHTML = `<h1>Compare two runs</h1><p class="muted">Only questions present in both runs are compared. B is measured against A.</p>
    <div class="panel"><div class="filters">
      <label class="f">Run A<select id="ca" style="max-width:520px">${opts(a)}</select></label>
      <label class="f">Run B<select id="cb" style="max-width:520px">${opts(b)}</select></label>
      <button class="ghost" id="swap">⇄ swap</button></div></div><div id="cres"></div>`;
  const go = (x, y) => { location.hash = `#/compare?${qs({ a: x, b: y })}`; };
  document.getElementById("ca").onchange = e => go(e.target.value, b);
  document.getElementById("cb").onchange = e => go(a, e.target.value);
  document.getElementById("swap").onclick = () => go(b, a);
  if (!a || !b) { document.getElementById("cres").innerHTML = `<div class="panel empty">Choose two runs. Tip: tick two runs on the Runs page.</div>`; return; }

  const c = await api(`/api/compare?a=${enc(a)}&b=${enc(b)}`);
  const sa = c.summary_a, sb = c.summary_b;
  const st = state.compare;
  const metricRow = (label, x, y, d = 1, inv = false, suf = "") => `<tr><td>${label}</td><td class="num">${num(x, d, suf)}</td><td class="num">${num(y, d, suf)}</td><td class="num">${delta(x, y, inv)}</td></tr>`;
  const ch = c.changes;
  document.getElementById("cres").innerHTML = `
  ${c.a.variant !== c.b.variant ? `<div class="notice">A is on <b>${c.a.variant}</b> and B is on <b>${c.b.variant}</b>: same questions, different schemas.</div>` : ""}
  ${c.only_a || c.only_b ? `<div class="notice">${c.only_a} questions only in A and ${c.only_b} only in B are left out.</div>` : ""}
  <div class="tiles">
    <div class="tile"><div class="v">${c.common}</div><div class="l">questions in both</div></div>
    <div class="tile"><div class="v" style="color:var(--ok)">${ch.fixed || 0}</div><div class="l">fixed in B (wrong → right)</div></div>
    <div class="tile"><div class="v" style="color:var(--bad)">${ch.broken || 0}</div><div class="l">broken in B (right → wrong)</div></div>
    <div class="tile"><div class="v">${ch.both_right || 0} / ${ch.both_wrong || 0}</div><div class="l">both right / both wrong</div></div>
    <div class="tile"><div class="v">${c.mcnemar ? num(c.mcnemar.p, 3) : "–"}</div><div class="l">McNemar p (${c.mcnemar && c.mcnemar.p < 0.05 ? "real difference" : "could be chance"}, &lt; 0.05 = real)</div></div>
  </div>
  <div class="grid g2">
    <div class="panel"><h2>Metrics</h2><table><thead><tr><th></th><th class="num">A</th><th class="num">B</th><th class="num">B − A</th></tr></thead><tbody>
      ${metricRow("EX %", sa.overall.EX_pct, sb.overall.EX_pct)}
      ${metricRow("EX strict %", sa.overall.EX_strict_pct, sb.overall.EX_strict_pct)}
      ${metricRow("VER %", sa.overall.VER_pct, sb.overall.VER_pct)}
      ${metricRow("seconds per question", sa.overall.latency_mean_s, sb.overall.latency_mean_s, 2, true)}
      ${metricRow("p95 seconds", sa.overall.latency_p95_s, sb.overall.latency_p95_s, 2, true)}
      ${metricRow("tokens per question", sa.overall.tokens_mean, sb.overall.tokens_mean, 0, true)}
      ${DIFFS.filter(x => sa.by_difficulty[x]).map(x => metricRow(`EX ${x}`, sa.by_difficulty[x].EX_pct, sb.by_difficulty[x]?.EX_pct)).join("")}
      ${STYLES.filter(x => sa.by_style[x]).map(x => metricRow(`EX ${STYLE_LABEL[x]}`, sa.by_style[x].EX_pct, sb.by_style[x]?.EX_pct)).join("")}
    </tbody></table></div>
    <div class="panel"><h2>Runs</h2>
      <h3>A: <a href="#/run/${enc(a)}">${esc(short(a))}</a></h3><div class="row">${badge("plain", c.a.variant)} ${badge("plain", c.a.kind)} ${badge("plain", c.a.model)}</div>
      <h3>B: <a href="#/run/${enc(b)}">${esc(short(b))}</a></h3><div class="row">${badge("plain", c.b.variant)} ${badge("plain", c.b.kind)} ${badge("plain", c.b.model)}</div>
      <h3>Outcomes</h3><p class="small muted">A</p>${stack(sa.overall.outcomes)}<p class="small muted">B</p>${stack(sb.overall.outcomes)}
      <p style="margin-top:14px"><a href="/api/compare.csv?${qs({ a, b })}"><button class="ghost">Download CSV</button></a></p></div>
  </div>
  <div class="panel"><h2>Question by question</h2>
    <div class="filters">${select("c-ch", [["", "all"], ["changed", "changed only"], ...Object.entries(CHANGE_LABEL)], st.change ?? "changed", "Change")}
      ${select("c-d", [["", "all"], ...DIFFS], st.difficulty, "Difficulty")}
      ${select("c-s", [["", "all"], ...STYLES.map(x => [x, STYLE_LABEL[x]])], st.style, "Style")}
      ${search("c-q", st.q, "Search")}<span class="small muted" id="c-count"></span></div><div id="ct"></div></div>`;
  st.change = st.change ?? "changed";
  st.sort = st.sort || "id";
  const draw = () => {
    const q = (st.q || "").toLowerCase();
    const rows = c.questions.filter(r => (!st.change || (st.change === "changed" ? r.change === "fixed" || r.change === "broken" : r.change === st.change)) &&
      (!st.difficulty || r.difficulty === st.difficulty) && (!st.style || r.style === st.style) &&
      (!q || `${r.id} ${r.question} ${r.sql_a} ${r.sql_b}`.toLowerCase().includes(q)));
    document.getElementById("c-count").textContent = `${rows.length} shown`;
    sortable(document.getElementById("ct"), [
      { key: "id", label: "id", cls: "nw", html: r => `<a href="#/question/${enc(r.id)}">${esc(r.id)}</a>` },
      { key: "difficulty", label: "difficulty", val: r => DIFFS.indexOf(r.difficulty), html: r => badge(r.difficulty) },
      { key: "change", label: "change", html: r => badge(r.change, CHANGE_LABEL[r.change]) },
      { key: "a", label: "A", html: r => `<a href="#/flow/${enc(a)}/${enc(r.id)}">${outBadge(r.a)}</a>` },
      { key: "b", label: "B", html: r => `<a href="#/flow/${enc(b)}/${enc(r.id)}">${outBadge(r.b)}</a>` },
      { key: "question", label: "question", cls: "clip", html: r => `<span title="${esc(r.question)}">${esc(r.question)}</span>` },
      { key: "sql_a", label: "SQL A", cls: "clip mono", html: r => `<span title="${esc(r.sql_a)}">${esc(r.sql_a || "–")}</span>` },
      { key: "sql_b", label: "SQL B", cls: "clip mono", html: r => `<span title="${esc(r.sql_b)}">${esc(r.sql_b || "–")}</span>` },
    ], rows, st, null);
  };
  const bind = (el, key) => document.getElementById(el).addEventListener("input", ev => { st[key] = ev.target.value; draw(); });
  bind("c-ch", "change"); bind("c-d", "difficulty"); bind("c-s", "style"); bind("c-q", "q");
  draw();
}

/* ------------------------------------------------------------ questions */

async function pageQuestions(params) {
  const data = await cached("questions", "/api/questions");
  const st = state.questions;
  for (const k of ["difficulty", "style", "split", "concept", "q"]) if (params.has(k)) st[k] = params.get(k);
  st.sort = st.sort || "id";
  st.variant = st.variant || "all";
  const concepts = [...new Set(data.questions.flatMap(q => q.concepts))].sort();
  const rate = (r) => { const [c, n] = r[`solved_${st.variant}`]; return n ? c / n : null; };
  const rates = (rows) => { let c = 0, n = 0; rows.forEach(r => { const [x, y] = r[`solved_${st.variant}`]; c += x; n += y; }); return n ? (100 * c) / n : null; };

  app.innerHTML = `<h1>Questions</h1>
  <p class="muted">All ${data.questions.length} questions. “Solved” counts how many scored runs got the question right: a measured difficulty next to the labelled one.</p>
  <div class="grid g2" id="qsum"></div>
  <div class="panel"><div class="filters">
    ${select("f-d", [["", "all"], ...DIFFS], st.difficulty, "Difficulty")}
    ${select("f-s", [["", "all"], ...STYLES.map(x => [x, STYLE_LABEL[x]])], st.style, "Style")}
    ${select("f-sp", [["", "all"], "train", "dev", "test", "holdout"], st.split, "Split")}
    ${select("f-c", [["", "all"], ...concepts], st.concept, "Concept")}
    ${select("f-v", [["all", "all schemas"], ...VARIANTS], st.variant, "Solved on")}
    ${select("f-sol", [["", "any"], ["never", "never solved"], ["some", "sometimes solved"], ["always", "always solved"], ["unrun", "never run"]], st.solved, "Solved")}
    ${search("f-q", st.q, "Search", "id or words")}
    <span class="small muted" id="f-count"></span></div><div id="qtab"></div></div>`;

  const draw = () => {
    const q = (st.q || "").toLowerCase();
    const rows = data.questions.filter(r => {
      const [c, n] = r[`solved_${st.variant}`];
      const sol = !st.solved || (st.solved === "unrun" ? n === 0 : n > 0 && (st.solved === "never" ? c === 0 : st.solved === "always" ? c === n : c > 0 && c < n));
      return sol && (!st.difficulty || r.difficulty === st.difficulty) && (!st.style || r.style === st.style) &&
        (!st.split || r.split === st.split) && (!st.concept || r.concepts.includes(st.concept)) &&
        (!q || `${r.id} ${r.question}`.toLowerCase().includes(q));
    });
    document.getElementById("f-count").textContent = `${rows.length} shown`;
    document.getElementById("qsum").innerHTML = `
      <div class="panel"><h2>Solved rate by labelled difficulty <span class="muted small">(${st.variant === "all" ? "all schemas" : st.variant}, questions shown)</span></h2>
        ${bars(DIFFS.map(d => ({ label: d, value: rates(rows.filter(r => r.difficulty === d)), color: { easy: "var(--ok)", moderate: "var(--warn)", hard: "var(--bad)" }[d] })))}</div>
      <div class="panel"><h2>Solved rate by style</h2>${bars(STYLES.map(s => ({ label: STYLE_LABEL[s], value: rates(rows.filter(r => r.style === s)) })))}</div>`;
    sortable(document.getElementById("qtab"), [
      { key: "id", label: "id", cls: "nw", html: r => `<a href="#/question/${enc(r.id)}">${esc(r.id)}</a>` },
      { key: "difficulty", label: "difficulty", val: r => DIFFS.indexOf(r.difficulty), html: r => badge(r.difficulty) },
      { key: "style", label: "style", html: r => STYLE_LABEL[r.style] },
      { key: "split", label: "split", html: r => r.split ? badge(TESTISH(r.split), r.split) : "–" },
      { key: "question", label: "question", cls: "clip", html: r => `<span title="${esc(r.question)}">${esc(r.question)}</span>` },
      { key: "concepts", label: "concepts", nosort: true, html: r => r.concepts.slice(0, 3).map(c => `<span class="chip">${esc(c)}</span>`).join("") },
      ...(st.variant === "all" ? VARIANTS : [st.variant]).map(v => ({ key: "s_" + v, label: `solved ${v}`, num: true,
        val: r => { const [c, n] = r[`solved_${v}`]; return n ? c / n : null; }, html: r => mini(...r[`solved_${v}`]) })),
    ], rows, st, r => { location.hash = `#/question/${enc(r.id)}`; });
  };
  const bind = (el, key) => document.getElementById(el).addEventListener("input", ev => { st[key] = ev.target.value; draw(); });
  bind("f-d", "difficulty"); bind("f-s", "style"); bind("f-sp", "split"); bind("f-c", "concept"); bind("f-v", "variant"); bind("f-sol", "solved"); bind("f-q", "q");
  draw();
}

async function pageQuestion(id, params) {
  const d = await api(`/api/question?id=${enc(id)}`);
  const v = params.get("variant") || state.qVariant || "normal";
  state.qVariant = v;
  const vv = d.variants[v] || Object.values(d.variants)[0];
  const runs = d.runs.filter(r => r.variant === v);
  const ok = runs.filter(r => r.outcome === "correct").length;
  app.innerHTML = `<p class="small"><a href="#/questions">← all questions</a></p>
  <div class="row spread"><h1>${esc(d.id)}</h1><div class="row">${badge(d.difficulty)} ${badge("plain", STYLE_LABEL[d.style])} ${d.split ? badge(TESTISH(d.split), d.split + " split") : ""}</div></div>
  <div class="tabs">${d.siblings.map(s => `<a href="#/question/${enc(s)}?variant=${v}" class="${s === d.id ? "active" : ""}">${esc(s)}</a>`).join("")}<span class="muted small" style="align-self:center">&nbsp;same base question, 4 styles</span></div>
  <div class="tabs">${VARIANTS.map(x => `<a href="#/question/${enc(id)}?variant=${x}" class="${x === v ? "active" : ""}">${x}</a>`).join("")}</div>
  <div class="grid g2">
    <div class="panel"><h2>Question</h2><p style="font-size:16px">${esc(vv.question)}</p>
      <div class="kv"><div>expected answer</div><div>${esc(d.answer_spec)}</div>
      <div>concepts</div><div>${d.concepts.map(c => `<a class="chip" href="#/questions?concept=${enc(c)}">${esc(c)}</a>`).join("")}</div>
      <div>gold tables</div><div>${Object.entries(vv.gold_links).map(([t, cs]) => `<span class="chip"><b>${esc(t)}</b> ${cs.map(esc).join(", ")}</span>`).join("")}</div></div>
      <h3>Gold SQL (${v})</h3><pre>${esc(vv.gold_sql)}</pre>
      <div class="row"><button id="rungold">Run gold SQL</button><a href="#/sql?${qs({ variant: v, sql: vv.gold_sql })}">open in SQL runner</a></div>
      <div id="goldres" style="margin-top:8px"></div>
      ${vv.hint ? `<details><summary>Reference hint</summary><pre>${esc(vv.hint)}</pre></details>` : ""}</div>
    <div class="panel"><h2>Runs on ${v} <span class="muted small">${ok} of ${runs.length} correct</span></h2>
      ${runs.length ? `<div class="scroll"><table><thead><tr><th>run</th><th>outcome</th><th>model SQL</th></tr></thead><tbody>
      ${runs.map(r => `<tr><td><a href="#/flow/${enc(r.id)}/${enc(d.id)}">${esc(short(r.id))}</a><div class="small muted">${esc(r.kind)} · ${esc(r.model)}</div></td><td>${outBadge(r.outcome)}</td><td class="mono small">${esc(r.sql || "–")}</td></tr>`).join("")}
      </tbody></table></div>` : `<p class="muted">No run on this schema has this question.</p>`}
      <h3>All schemas</h3>${bars(VARIANTS.map(x => { const rs = d.runs.filter(r => r.variant === x); return { label: x, value: rs.length ? (100 * rs.filter(r => r.outcome === "correct").length) / rs.length : null, text: rs.length ? `${rs.filter(r => r.outcome === "correct").length}/${rs.length}` : "–" }; }))}</div>
  </div>`;
  document.getElementById("rungold").onclick = async () => {
    const r = await api("/api/sql", { method: "POST", body: JSON.stringify({ variant: v, sql: vv.gold_sql }) });
    document.getElementById("goldres").innerHTML = resultTable(r);
  };
}

/* ------------------------------------------------------------ schema */

async function pageSchema(v) {
  v = VARIANTS.includes(v) ? v : "normal";
  const tabs = await cached("schema:" + v, `/api/schema?variant=${v}`);
  app.innerHTML = `<h1>Schema</h1><p class="muted">Tables and columns with their meaning (from the data dictionary). Mixed and cryptic show the normal name next to each code.</p>
  <div class="tabs">${VARIANTS.map(x => `<a href="#/schema/${x}" class="${x === v ? "active" : ""}">${x}</a>`).join("")}</div>
  <div class="filters">${search("s-q", state.schemaQ, "Search", "table, column or meaning")}</div><div id="stabs"></div>`;
  const draw = () => {
    const q = (state.schemaQ || "").toLowerCase();
    const hit = s => (s || "").toLowerCase().includes(q);
    document.getElementById("stabs").innerHTML = tabs.map(t => {
      const cols = q ? t.columns.filter(c => hit(c.name) || hit(c.normal) || hit(c.description)) : t.columns;
      if (q && !cols.length && !hit(t.name) && !hit(t.normal) && !hit(t.description)) return "";
      return `<details class="panel" ${q ? "open" : ""}><summary style="color:var(--text)"><b class="mono">${esc(t.name)}</b>${t.normal !== t.name ? ` <span class="muted">(${esc(t.normal)})</span>` : ""} — <span class="muted">${esc(t.description || "")}</span> <span class="small muted">· ${t.rows.toLocaleString()} rows · ${t.columns.length} columns</span></summary>
        <table style="margin-top:8px"><thead><tr><th>column</th>${v !== "normal" ? "<th>normal name</th>" : ""}<th>type</th><th>key</th><th>meaning</th></tr></thead><tbody>
        ${(q && cols.length ? cols : t.columns).map(c => `<tr><td class="mono">${esc(c.name)}</td>${v !== "normal" ? `<td class="mono muted">${esc(c.normal)}</td>` : ""}<td class="mono small">${esc(c.type)}</td>
          <td class="small">${c.pk ? badge("yes", "PK") : ""} ${c.fk ? `<span class="chip mono">→ ${esc(c.fk)}</span>` : ""}</td><td class="small">${esc(c.description || "")}</td></tr>`).join("")}</tbody></table></details>`;
    }).join("") || `<div class="panel empty">No table or column matches.</div>`;
  };
  document.getElementById("s-q").addEventListener("input", e => { state.schemaQ = e.target.value; draw(); });
  draw();
}

/* ------------------------------------------------------------ SQL runner */

async function pageSql(params) {
  const v = params.get("variant") || state.sqlVariant;
  const sql = params.get("sql") ?? state.sql ?? "SELECT * FROM flights LIMIT 10";
  app.innerHTML = `<h1>SQL runner</h1><p class="muted">Runs one statement read-only on the chosen database (10 s limit, first 200 rows shown). Ctrl+Enter runs it.</p>
  <div class="panel"><div class="filters">${select("sv", VARIANTS, v, "Database")}<button id="go">Run</button></div>
  <textarea id="sq" spellcheck="false">${esc(sql)}</textarea><div id="sres" style="margin-top:10px"></div></div>`;
  const run = async () => {
    state.sqlVariant = document.getElementById("sv").value;
    state.sql = document.getElementById("sq").value;
    document.getElementById("sres").innerHTML = `<p class="muted">running…</p>`;
    try {
      const r = await api("/api/sql", { method: "POST", body: JSON.stringify({ variant: state.sqlVariant, sql: state.sql }) });
      document.getElementById("sres").innerHTML = resultTable(r, 200);
    } catch (e) { document.getElementById("sres").innerHTML = `<p class="err">${esc(e.message)}</p>`; }
  };
  document.getElementById("go").onclick = run;
  document.getElementById("sq").addEventListener("keydown", e => { if ((e.ctrlKey || e.metaKey) && e.key === "Enter") run(); });
  if (params.get("sql")) run();
}

/* ------------------------------------------------------------ upload */

function readFile(input) {
  const f = input.files[0];
  if (!f) return Promise.resolve(null);
  return new Promise((ok, bad) => { const r = new FileReader(); r.onload = () => ok(r.result); r.onerror = bad; r.readAsText(f); });
}

async function pageUpload() {
  app.innerHTML = `<h1>Upload and score predictions</h1>
  <p class="muted">Score a predictions file the same way as <code>evaluation/evaluate.py</code>. The files are saved in <code>evaluation/predictions</code> and the run shows up on the Runs page.</p>
  <div class="grid g2"><div class="panel">
    <div class="grid" style="gap:12px">
      <label class="f">Name of the run (letters, digits, . _ - +)<input type="text" id="u-name" placeholder="e.g. my-test-run"></label>
      <div class="row">${select("u-var", [["", "choose…"], ...VARIANTS], "", "Schema the SQL was written for")}
        ${select("u-split", [["", "all questions in the file"], ["test", "test split only"], ["holdout", "holdout only"], ["dev", "dev split only"], ["train", "train split only"]], "", "Score")}</div>
      <label class="f">Model (optional, for the label)<input type="text" id="u-model" placeholder="e.g. qwen2.5-coder:7b"></label>
      <label class="f">Predictions file (required): <code>{"E01-CAS": "SELECT ...", ...}</code><input type="file" id="u-pred" accept=".json,application/json"></label>
      <label class="f">Raw file (optional): the matching <code>_raw.json</code>, for timing, tokens and the evaluation flow<input type="file" id="u-raw" accept=".json,application/json"></label>
      <label class="row small"><input type="checkbox" id="u-all"> also count questions missing from the file (as “missing”)</label>
      <label class="f">Note (optional)<input type="text" id="u-note"></label>
      <div><button id="u-go">Score and save</button></div>
    </div></div>
    <div class="panel"><h2>Result</h2><div id="u-res" class="muted">Nothing uploaded yet.</div></div></div>`;
  document.getElementById("u-go").onclick = async () => {
    const out = document.getElementById("u-res");
    const btn = document.getElementById("u-go");
    try {
      const pred = await readFile(document.getElementById("u-pred"));
      if (!pred) throw new Error("choose a predictions file");
      const raw = await readFile(document.getElementById("u-raw"));
      btn.disabled = true;
      out.innerHTML = `<p class="muted">scoring… (a few seconds per hundred questions)</p>`;
      const r = await api("/api/upload", { method: "POST", body: JSON.stringify({
        name: document.getElementById("u-name").value, variant: document.getElementById("u-var").value,
        split: document.getElementById("u-split").value, model: document.getElementById("u-model").value,
        note: document.getElementById("u-note").value, all_questions: document.getElementById("u-all").checked,
        predictions: pred, raw }) });
      clearCache();
      out.innerHTML = `<p>Saved as <a href="#/run/${enc(r.id)}"><b>${esc(short(r.id))}</b></a>.</p>
        <div class="tiles"><div class="tile"><div class="v">${pct(r.summary.EX_pct)}</div><div class="l">EX</div></div>
        <div class="tile"><div class="v">${pct(r.summary.VER_pct)}</div><div class="l">VER</div></div>
        <div class="tile"><div class="v">${r.summary.questions}</div><div class="l">questions</div></div></div>
        ${r.unknown_count ? `<p class="err small">${r.unknown_count} ids are not in the benchmark and were skipped: ${r.unknown_ids.map(esc).join(", ")}${r.unknown_count > r.unknown_ids.length ? "…" : ""}</p>` : ""}
        <p><a href="#/run/${enc(r.id)}"><button>Open the run</button></a></p>`;
    } catch (e) {
      out.innerHTML = `<p class="err">${esc(e.message)}</p>`;
    } finally { btn.disabled = false; }
  };
}

/* ------------------------------------------------------------ ask a question */

const EXAMPLES = {
  easy: ["How many airlines fly only cargo?", "Which airports have 24-hour customs?", "How many of our aircraft are leased?",
    "How many warehouses are bonded?"],
  moderate: ["Which customer booked the most shipments in 2025?", "What did we spend on fuel at each airport?",
    "How many flights did each airline operate in March 2025?", "Which aircraft types have more than 3 aircraft in the fleet?"],
  hard: ["For every airport, what percentage of departures were delayed by over half an hour?",
    "Which customers have unpaid invoices that are past their due date, and how much do they owe in total?",
    "What are the 3 routes with the most cargo weight carried?", "For each airline, which crew member has the most flight hours?"],
  vague: ["Which customers pay late?", "Where do incidents cost us the most?", "Which planes work the hardest?"],
};

function modelOptions(m, value) {
  const opt = (x, extra = "") => `<option value="${esc(x.name)}" ${x.name === value ? "selected" : ""} ${x.installed ? "" : "disabled"}>${esc(x.name)}${x.installed ? "" : extra}</option>`;
  return `<optgroup label="Base models">${m.base.map(x => opt(x, " (not installed)")).join("")}</optgroup>
    <optgroup label="Fine-tuned (LoRA, after the cluster runs)">${m.finetuned.map(x => opt(x, " (not trained yet)")).join("")}</optgroup>
    ${m.other.length ? `<optgroup label="Other installed models">${m.other.map(x => opt(x)).join("")}</optgroup>` : ""}`;
}

async function pageAsk(params) {
  const m = await api("/api/models");
  const st = state.ask = state.ask || { variant: "normal", model: "qwen2.5-coder:7b", pipeline: "one_pass", dictionary: true, reasoning: "none", link: "qwen2.5-coder:7b" };
  if (params.get("q")) st.question = params.get("q");
  for (const k of ["variant", "model", "pipeline"]) if (params.get(k)) st[k] = params.get(k);
  const first = [...m.base, ...m.finetuned, ...m.other].find(x => x.installed);
  if (![...m.base, ...m.finetuned, ...m.other].some(x => x.installed && x.name === st.model) && first) st.model = first.name;
  app.innerHTML = `<h1>Ask a question</h1>
  <p class="muted">Ask the cargo database anything in plain English. The model writes SQL with the same prompts as our experiments, the SQL runs read-only, and you rate the answer. Every answer is kept on the <a href="#/feedback">Feedback</a> page.</p>
  ${m.ollama_up ? "" : `<div class="notice err"><b>Ollama is not running.</b> Start the Ollama app (or run <code>ollama serve</code>), then reload this page.</div>`}
  <div class="grid g2" style="grid-template-columns: minmax(320px, 1fr) minmax(320px, 1.4fr)">
    <div class="panel">
      <label class="f">Question<textarea id="a-q" style="min-height:90px;font-family:inherit;font-size:14px" placeholder="e.g. Which customer booked the most shipments in 2025?">${esc(st.question || "")}</textarea></label>
      <div class="filters" style="margin-top:10px">
        ${select("a-var", VARIANTS, st.variant, "Schema")}
        <label class="f">SQL model<select id="a-model">${modelOptions(m, st.model)}</select></label>
        ${select("a-pipe", Object.entries(m.pipelines), st.pipeline, "Pipeline")}
        <label class="f" id="a-link-w">Pass 1 model<select id="a-link">${modelOptions({ base: m.base, finetuned: [], other: m.other }, st.link)}</select></label>
        ${select("a-reason", [["none", "SQL only"], ["hint", "reasoning first (hint format)"]], st.reasoning, "Answer style")}
      </div>
      <label class="row small"><input type="checkbox" id="a-dict" ${st.dictionary ? "checked" : ""}> include the data dictionary (meaning of every table and column)</label>
      <div class="row" style="margin-top:12px"><button id="a-go" ${m.ollama_up ? "" : "disabled"}>Ask</button><span class="small muted" id="a-status">Ctrl+Enter asks. The first question can take longer while the model loads.</span></div>
      <h3>Example questions</h3>
      ${Object.entries(EXAMPLES).map(([k, qs]) => `<div class="small muted" style="margin-top:6px">${k}</div><div>${qs.map(q => `<a class="chip ex" href="#">${esc(q)}</a>`).join("")}</div>`).join("")}
    </div>
    <div id="a-out"><div class="panel empty">The answer appears here.</div></div>
  </div>`;
  const sync = () => {
    const pipe = document.getElementById("a-pipe").value;
    document.getElementById("a-link-w").style.display = pipe === "two_pass_llm" ? "" : "none";
    document.getElementById("a-reason").closest("label").style.display = pipe === "one_pass" ? "" : "none";
  };
  sync();
  document.getElementById("a-pipe").onchange = sync;
  document.querySelectorAll(".ex").forEach(a => a.onclick = e => { e.preventDefault(); document.getElementById("a-q").value = a.textContent; document.getElementById("a-q").focus(); });
  const go = async () => {
    Object.assign(st, { question: document.getElementById("a-q").value, variant: document.getElementById("a-var").value,
      model: document.getElementById("a-model").value, pipeline: document.getElementById("a-pipe").value,
      link: document.getElementById("a-link").value, reasoning: document.getElementById("a-reason").value,
      dictionary: document.getElementById("a-dict").checked });
    if (!st.question.trim()) return;
    const btn = document.getElementById("a-go"), status = document.getElementById("a-status");
    btn.disabled = true;
    const t0 = Date.now();
    const timer = setInterval(() => status.textContent = `thinking… ${((Date.now() - t0) / 1000).toFixed(0)} s`, 500);
    try {
      const r = await api("/api/ask", { method: "POST", body: JSON.stringify({ question: st.question, variant: st.variant, model: st.model,
        pipeline: st.pipeline, link_model: st.link, reasoning: st.reasoning, dictionary: st.dictionary }) });
      delete cache.feedback;
      renderAnswer(document.getElementById("a-out"), r);
      status.textContent = `answered in ${num(r.seconds, 1)} s`;
    } catch (e) {
      document.getElementById("a-out").innerHTML = `<div class="panel"><p class="err">${esc(e.message)}</p></div>`;
      status.textContent = "";
    } finally { clearInterval(timer); btn.disabled = false; }
  };
  document.getElementById("a-go").onclick = go;
  document.getElementById("a-q").addEventListener("keydown", e => { if ((e.ctrlKey || e.metaKey) && e.key === "Enter") go(); });
}

function similarNote(sim) {
  if (!sim || !sim.id || sim.similarity < 0.6) return "";
  const cls = sim.is_test_like ? "err" : "muted";
  return `<p class="small ${cls}">Close to benchmark question <a href="#/question/${enc(sim.id)}">${esc(sim.id)}</a> (${Math.round(sim.similarity * 100)}% similar, ${esc(sim.split)} split)${sim.is_test_like ? " — a test or holdout question, so this pair is never exported for training" : ""}.</p>`;
}

function renderAnswer(el, r, compact) {
  const p1 = r.pass1;
  const atts = r.attempts || [];
  const res = r.result || (r.result_preview ? { status: "ok", ...r.result_preview, ms: null } : r.exec ? { status: r.exec, error: r.exec_error } : null);
  el.innerHTML = `<div class="panel">
    <div class="row spread"><h2 style="margin:0">${esc(r.question)}</h2>
      <div class="row">${badge("plain", r.variant)} ${badge("plain", r.model)} ${badge("plain", (r.pipeline || "").replace(/_/g, " "))}</div></div>
    ${similarNote(r.similar)}
    ${r.error ? `<p class="err"><b>${esc(r.error)}</b></p>` : ""}
    ${p1 ? `<h3>Pass 1 <span class="muted small">${num(p1.seconds, 2)} s</span></h3>
      <div class="kv"><div>tables</div><div>${tableChips(p1.tables)}${p1.fallback_all_tables ? ' <span class="small muted">(nothing found, so all tables)</span>' : ""}</div>
      ${p1.output_text ? `<div>suggested output</div><div class="mono">${esc(p1.output_text)}</div>` : ""}
      ${p1.filter_text ? `<div>suggested filters</div><div class="mono">${esc(p1.filter_text)}</div>` : ""}
      ${p1.matches && p1.matches.length ? `<div>values found</div><div class="mono small">${p1.matches.map(x => esc(`'${x[2]}' in ${x[0]}.${x[1]}`)).join("; ")}</div>` : ""}</div>
      ${p1.raw ? `<details><summary>raw Pass 1 output</summary><pre>${esc(p1.raw)}</pre></details>` : ""}` : ""}
    ${atts.map((a, k) => `<details ${compact ? "" : (k === atts.length - 1 ? "open" : "")}><summary>Model output${atts.length > 1 ? ` — attempt ${k + 1}` : ""} <span class="small muted">${num(a.seconds, 2)} s · ${a.eval_count ?? "–"} tokens · prompt ${a.prompt_eval_count ?? "–"} tokens</span></summary>
      <pre>${esc(a.raw || a.model_error || "")}</pre>${a.exec_error ? `<p class="err small">SQL error: ${esc(a.exec_error)}${k + 1 < atts.length ? " → sent back for a second try" : ""}</p>` : ""}</details>`).join("")}
    <h3>SQL</h3>${r.sql ? `<pre>${esc(r.sql)}</pre><a class="small" href="#/sql?${qs({ variant: r.variant, sql: r.sql })}">open in SQL runner</a>` : `<p class="err">No SQL in the answer.</p>`}
    <h3>Result</h3>${resultTable(res, compact ? 10 : 50)}
    <p class="small muted">${num(r.seconds, 2)} s in total${r.tokens ? ` · ${r.tokens} tokens written` : ""} · ${esc(r.time || "")}</p>
  </div>
  <div class="panel" id="rate-${esc(r.id)}"><h2>Was this answer right?</h2>${rateForm(r)}</div>`;
  bindRate(el, r);
}

function rateForm(r) {
  return `<div class="row"><button class="ghost rbtn ${r.rating === "up" ? "on" : ""}" data-v="up" title="right">👍 right</button>
    <button class="ghost rbtn ${r.rating === "down" ? "on" : ""}" data-v="down" title="wrong">👎 wrong</button>
    <span class="small muted rstat">${r.rating ? "saved" : "not rated yet"}</span></div>
    <label class="f" style="margin-top:10px">Comment (optional)<input type="text" class="rcom" value="${esc(r.comment || "")}" placeholder="what was wrong, or why it is right"></label>
    <details ${r.corrected_sql ? "open" : ""}><summary>Fix the SQL (optional)</summary>
      <textarea class="rfix" spellcheck="false" placeholder="the correct SQL; it is checked on the database when you save">${esc(r.corrected_sql || "")}</textarea>
      <div class="row"><button class="ghost rtest">Run fix</button>${r.corrected_exec ? (r.corrected_exec === "ok" ? badge("yes", "fix runs") : badge("no", "fix fails: " + (r.corrected_error || ""))) : ""}</div>
      <div class="rfixres"></div></details>
    <div class="row" style="margin-top:10px"><button class="rsave">Save rating</button></div>`;
}

function bindRate(el, r) {
  let rating = r.rating;
  const box = el.querySelector(`[id="rate-${r.id}"]`) || el;
  const mark = () => box.querySelectorAll(".rbtn").forEach(b => { b.style.borderColor = b.dataset.v === rating ? "var(--accent)" : ""; b.style.background = b.dataset.v === rating ? "var(--accent-soft)" : ""; });
  mark();
  const save = async () => {
    const st = box.querySelector(".rstat");
    try {
      const out = await api("/api/feedback/rate", { method: "POST", body: JSON.stringify({ id: r.id, rating, comment: box.querySelector(".rcom").value, corrected_sql: box.querySelector(".rfix").value }) });
      Object.assign(r, out);
      delete cache.feedback;
      st.textContent = rating ? `saved: ${rating === "up" ? "👍 right" : "👎 wrong"}` : "saved";
      st.className = "small rstat";
      if (out.corrected_sql) box.querySelector(".rfixres").innerHTML = out.corrected_exec === "ok" ? `<p class="small">${badge("yes", "fix runs")}</p>` : `<p class="err small">fix fails: ${esc(out.corrected_error)}</p>`;
    } catch (e) { st.textContent = e.message; st.className = "small err rstat"; }
  };
  box.querySelectorAll(".rbtn").forEach(b => b.onclick = () => { rating = rating === b.dataset.v ? null : b.dataset.v; mark(); save(); });
  box.querySelector(".rsave").onclick = save;
  box.querySelector(".rtest").onclick = async () => {
    const res = await api("/api/sql", { method: "POST", body: JSON.stringify({ variant: r.variant, sql: box.querySelector(".rfix").value }) });
    box.querySelector(".rfixres").innerHTML = resultTable(res, 10);
  };
}

/* ------------------------------------------------------------ feedback */

async function pageFeedback() {
  const d = await cached("feedback", "/api/feedback");
  const st = state.fb = state.fb || { sort: "time", desc: true };
  const rows = d.rows;
  const rated = rows.filter(r => r.rating);
  const up = rows.filter(r => r.rating === "up").length;
  const groupBars = (g) => bars(Object.entries(g).map(([k, v]) => ({ label: `${esc(k.replace(/_/g, " "))} <span class="muted small">(${v.up + v.down} rated)</span>`,
    value: v.up + v.down ? (100 * v.up) / (v.up + v.down) : null, text: v.up + v.down ? `${v.up}/${v.up + v.down}` : "–", color: "var(--ok)" })));
  const models = [...new Set(rows.map(r => r.model))].sort();
  app.innerHTML = `<div class="row spread"><div><h1>Feedback</h1><p class="muted">Every question asked on the Ask page, with its answer and rating: question–SQL pairs with a human verdict. Stored in <code>dashboard/feedback/feedback.jsonl</code>.</p></div>
    <div class="row"><a href="/api/feedback/export?only=up"><button class="ghost" title="👍 pairs (and fixed ones) in the fine-tuning format">Export 👍 pairs</button></a>
    <a href="/api/feedback/export?only=fixed"><button class="ghost" title="only pairs with a fixed SQL that runs">Export fixed pairs</button></a></div></div>
  <div class="notice small">A 👍 means “looked right to the person who asked”. There is no gold SQL for free questions, so these numbers are <b>not</b> benchmark scores (EX). Exports leave out questions that look like a test question.</div>
  <div class="tiles">
    <div class="tile"><div class="v">${rows.length}</div><div class="l">questions asked</div></div>
    <div class="tile"><div class="v">${rated.length}</div><div class="l">rated</div></div>
    <div class="tile"><div class="v">${rated.length ? pct((100 * up) / rated.length) : "–"}</div><div class="l">👍 of rated (${up} 👍 / ${rated.length - up} 👎)</div></div>
    <div class="tile"><div class="v">${rows.length ? pct((100 * rows.filter(r => r.exec === "ok").length) / rows.length) : "–"}</div><div class="l">SQL ran without error</div></div>
    <div class="tile"><div class="v">${rows.filter(r => r.corrected_sql && r.corrected_exec === "ok").length}</div><div class="l">with a fixed SQL</div></div>
  </div>
  ${rows.length ? `<div class="grid g3">
    <div class="panel"><h2>👍 share by model</h2>${groupBars(d.by_model)}</div>
    <div class="panel"><h2>👍 share by schema</h2>${groupBars(d.by_variant)}</div>
    <div class="panel"><h2>👍 share by pipeline</h2>${groupBars(d.by_pipeline)}</div></div>` : ""}
  <div class="panel"><div class="filters">
    ${select("fb-r", [["", "all"], ["up", "👍"], ["down", "👎"], ["none", "not rated"], ["fixed", "has a fix"]], st.rating, "Rating")}
    ${select("fb-m", [["", "all"], ...models], st.model, "Model")}
    ${select("fb-v", [["", "all"], ...VARIANTS], st.variant, "Schema")}
    ${select("fb-p", [["", "all"], "one_pass", "two_pass_llm", "two_pass_bm25"], st.pipeline, "Pipeline")}
    ${search("fb-q", st.q, "Search", "question or SQL")}<span class="small muted" id="fb-count"></span></div>
    <div id="fb-t"></div></div>
  <div id="fb-detail"></div>`;
  const draw = () => {
    const q = (st.q || "").toLowerCase();
    const shown = rows.filter(r => (!st.rating || (st.rating === "none" ? !r.rating : st.rating === "fixed" ? r.corrected_sql : r.rating === st.rating)) &&
      (!st.model || r.model === st.model) && (!st.variant || r.variant === st.variant) && (!st.pipeline || r.pipeline === st.pipeline) &&
      (!q || `${r.question} ${r.sql}`.toLowerCase().includes(q)));
    document.getElementById("fb-count").textContent = `${shown.length} shown`;
    sortable(document.getElementById("fb-t"), [
      { key: "time", label: "time", cls: "nw small" },
      { key: "rating", label: "rating", html: r => r.rating === "up" ? "👍" : r.rating === "down" ? "👎" : '<span class="muted">–</span>' },
      { key: "question", label: "question", cls: "clip", html: r => `<span title="${esc(r.question)}">${esc(r.question)}</span>` },
      { key: "variant", label: "schema" },
      { key: "model", label: "model", cls: "nw" },
      { key: "pipeline", label: "pipeline", html: r => esc((r.pipeline || "").replace(/_/g, " ")) },
      { key: "exec", label: "SQL", html: r => r.exec === "ok" ? badge("yes", `ran, ${r.result_preview ? r.result_preview.row_count : "?"} rows`) : badge("no", r.exec || "none") },
      { key: "sql", label: "SQL text", cls: "clip mono", html: r => `<span title="${esc(r.sql)}">${esc(r.sql || "–")}</span>` },
      { key: "seconds", label: "s", num: true, html: r => num(r.seconds, 1) },
    ], shown, st, r => showDetail(r));
  };
  const showDetail = (r) => {
    const el = document.getElementById("fb-detail");
    renderAnswer(el, r, true);
    el.insertAdjacentHTML("beforeend", `<div class="row" style="margin:-6px 0 16px">
      <a href="#/ask?${qs({ q: r.question, variant: r.variant })}"><button class="ghost">Ask again (choose another model)</button></a>
      <button class="ghost" id="fb-del" style="color:var(--bad)">Delete this pair</button></div>`);
    document.getElementById("fb-del").onclick = async () => {
      await api("/api/feedback/delete", { method: "POST", body: JSON.stringify({ id: r.id }) });
      delete cache.feedback; route();
    };
    el.scrollIntoView({ behavior: "smooth" });
  };
  const bind = (id, key) => document.getElementById(id).addEventListener("input", ev => { st[key] = ev.target.value; draw(); });
  bind("fb-r", "rating"); bind("fb-m", "model"); bind("fb-v", "variant"); bind("fb-p", "pipeline"); bind("fb-q", "q");
  draw();
}

/* ------------------------------------------------------------ router */

async function route() {
  const h = location.hash.replace(/^#\/?/, "") || "overview";
  const [path, query] = h.split("?");
  const parts = path.split("/").map(decodeURIComponent);
  const params = new URLSearchParams(query || "");
  const page = parts[0];
  const navPage = { run: "runs", flow: "runs", question: "questions" }[page] || page;
  document.querySelectorAll("#nav a").forEach(a => a.classList.toggle("active", a.dataset.page === navPage));
  app.innerHTML = `<p class="muted">Loading…</p>`;
  try {
    if (page === "overview") await pageOverview();
    else if (page === "ask") await pageAsk(params);
    else if (page === "feedback") await pageFeedback();
    else if (page === "runs") await pageRuns();
    else if (page === "run") await pageRun(parts[1]);
    else if (page === "training" && parts[1]) await pageTrainingRun(parts[1]);
    else if (page === "training") await pageTraining();
    else if (page === "flow") await pageFlow(parts[1], parts[2]);
    else if (page === "compare") await pageCompare(params);
    else if (page === "questions") await pageQuestions(params);
    else if (page === "question") await pageQuestion(parts[1], params);
    else if (page === "schema") await pageSchema(parts[1]);
    else if (page === "sql") await pageSql(params);
    else if (page === "upload") await pageUpload();
    else app.innerHTML = `<div class="panel empty">Unknown page.</div>`;
  } catch (e) {
    app.innerHTML = `<div class="panel"><p class="err"><b>Error:</b> ${esc(e.message)}</p><p class="muted">Is the server still running?</p></div>`;
  }
  window.scrollTo(0, 0);
}

function initTheme() {
  let t = null;
  try { t = localStorage.getItem("theme"); } catch (e) { }
  if (!t) t = matchMedia("(prefers-color-scheme: dark)").matches ? "dark" : "light";
  const btn = document.getElementById("theme");
  const set = (x) => { document.documentElement.dataset.theme = x; btn.textContent = x === "dark" ? "☀ Light" : "☾ Dark"; };
  set(t);
  btn.onclick = () => {
    const n = document.documentElement.dataset.theme === "dark" ? "light" : "dark";
    set(n);
    try { localStorage.setItem("theme", n); } catch (e) { }
  };
}

initTheme();
window.addEventListener("hashchange", route);
route();
