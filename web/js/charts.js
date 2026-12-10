/* Main-page chapters: start(site, companies) draws Exhibits 1-8, the benchmark and the share-price card. */
"use strict";
/* swap an exhibit title with a short fade */
function setTitle(el, text) {
  if (el.textContent === text) return;
  if (reduce || !el.textContent) { el.textContent = text; return; }
  el.classList.add("swap");
  setTimeout(() => { el.textContent = text; el.classList.remove("swap"); }, 220);
}

function start(site, cos) {
  const F = site.features;
  const fLabel = f => lang === "zh" ? (FEAT_ZH[f.key] || f.label) : f.label;
  const has = (c, key) => !!(c.f & (1 << F.findIndex(f => f.key === key)));
  const live = cos.filter(c => c.l != null);
  const share = (arr, fn) => arr.length ? 100 * arr.filter(fn).length / arr.length : null;
  const median = (arr, k) => d3.median(arr, c => c[k]);
  const yoy = live.filter(c => c.yy != null);
  const matX = (site.xbrl.find(x => x.flag.startsWith("Risks materially")) || {}).xbrl;
  // reliability tiers from the labelled test set (site.rules, rules v3); absent in v2 data
  const RF = (site.rules && site.rules.features) || {};
  const tierOf = key => (RF[key] || {}).tier;
  const isCaution = key => tierOf(key) === "caution";
  // append a small "caution" mark to an SVG text selection, per datum key
  const markTier = (sel, keyOf) => sel.each(function (d) {
    if (!isCaution(keyOf(d))) return;
    d3.select(this).append("tspan").attr("class", "tier-c").attr("dx", 6).text(t("tier_mark")).append("title").text(t("tier_tip"));
  });
  const fmt2 = v => v == null ? "–" : v.toFixed(2);

  Object.assign(K, {
    with10k: fmtInt(site.summary.with10k), usable: fmtInt(site.summary.usable), latest: fmtInt(live.length),
    pctCiso: fmtPct(share(live, c => has(c, "has_ciso"))),
    rules: site.rules ? site.rules.version : "rules v2",
    accRep: fmt2((RF.reports_to_disclosed || {}).value), accLead: fmt2((RF.lead_role || {}).value),
    f1Freq: fmt2((RF.quarterly || {}).f1),
    priorPct: site.summary.prior_incident != null ? fmtPct(site.summary.prior_incident) : "–",
    pctNoLine: fmtPct(share(live, c => site.reports[c.r] === "Unspecified")),
    pctQuarterly: fmtPct(share(live, c => c.q === 0)),
    pctSame: fmtPct(share(yoy, c => c.yy > 0.95)),
    holdings: site.summary.holdings_date, panelN: fmtInt(site.panel.n),
    nist0: fmtPct(site.panel.shares.fw_nist[0]), nist2: fmtPct(site.panel.shares.fw_nist[2]),
    peerMed: `${Math.round(100 * d3.median(live, c => c.ps))}%`,
    matFlag: fmtPct(matX), incidents: String(site.events.length),
    incMat: String(site.events.filter(e => e.mf === "material").length),
    incNot: String(site.events.filter(e => e.mf === "not_material").length),
    incUnd: String(site.events.filter(e => e.mf === "undetermined").length),
    incFin: String(site.events.filter(e => e.ff === "material").length),
    gapSmall: String(Math.round(median(live.filter(c => c.z === 1), "m") - median(live.filter(c => c.z === 2), "m"))),
  });
  applyText();

  /* ---- method note: test-set scores and tier for each practice (Section 2) ---- */
  function tierTable() {
    const box = d3.select("#tierTable");
    if (!site.rules) { box.html(""); return; }
    const H = t("tt_head"), TT = t("tt_tier");
    const keys = F.map(f => f.key).concat(["lead_role"]);
    const name = k => k === "lead_role" ? t("ex2_t_lead") : fLabel(F.find(f => f.key === k));
    const cell = (v, d = 2) => v == null ? "–" : v.toFixed(d);
    const rows = keys.map(k => {
      const r = RF[k] || { tier: "unvalidated" };
      const note = r.metric === "accuracy" ? `<small>${t("tt_acc")}</small>` : r.basis === "rare_sample" ? `<small>${t("tt_rare")}</small>` : "";
      const main = r.metric === "accuracy" || r.basis === "rare_sample" ? cell(r.value) + note : cell(r.f1);
      return `<tr><td>${name(k)}</td><td>${cell(r.p)}</td><td>${cell(r.r)}</td><td>${main}</td><td>${r.pos == null ? "–" : r.pos}</td>`
        + `<td class="${r.tier === "caution" ? "c" : ""}">${TT[r.tier] || r.tier}</td></tr>`;
    });
    box.html(`<table class="tier-table"><thead><tr>${H.map(h => `<th>${h}</th>`).join("")}</tr></thead><tbody>${rows.join("")}</tbody></table>`);
  }
  tierTable();
  redraws.push(tierTable);

  /* ---- scrollytelling driver ---- */
  const handlers = {};
  const oneCol = window.matchMedia("(max-width: 900px) and (min-height: 560px)");
  const shortScreen = window.matchMedia("(max-width: 1024px) and (max-height: 559px)");
  document.querySelectorAll(".scrolly").forEach(sc => {
    const steps = [...sc.querySelectorAll(".step")];
    const name = sc.dataset.chart;
    const stage = sc.querySelector(".stage");
    const ind = document.createElement("div");
    ind.className = "step-ind";
    ind.innerHTML = `<span></span>${steps.map(() => "<i></i>").join("")}${steps.map((s, i) => `<button type="button" aria-pressed="false">${i + 1}</button>`).join("")}`;
    stage.querySelector(".ex-head").appendChild(ind);
    const dots = [...ind.querySelectorAll("i")], btns = [...ind.querySelectorAll("button")];
    let current = null, io = null;
    const mark = s => {
      const i = steps.indexOf(s);
      ind.querySelector("span").textContent = `${i + 1} / ${steps.length}`;
      dots.forEach((d, j) => d.classList.toggle("on", j === i));
      btns.forEach((b, j) => b.setAttribute("aria-pressed", j === i));
    };
    const activate = s => {
      if (s === current) return; current = s;
      steps.forEach(x => x.classList.toggle("on", x === s));
      mark(s);
      handlers[name] && handlers[name](s.dataset.step);
    };
    btns.forEach((b, i) => b.addEventListener("click", () => activate(steps[i])));
    const watch = () => {
      if (io) io.disconnect();
      io = null;
      sc.style.removeProperty("--step-h");
      steps.forEach(s => s.style.removeProperty("--text-h"));
      if (shortScreen.matches) return;
      let margin = "-48% 0px -48% 0px";
      if (oneCol.matches) {
        // text height of each step, then switch at the point where the new text is fully on screen below the card
        const hs = steps.map(s => {
          const k = [...s.children].filter(c => c.offsetHeight);
          const h = k.length ? k[k.length - 1].getBoundingClientRect().bottom - k[0].getBoundingClientRect().top : 0;
          s.style.setProperty("--text-h", Math.ceil(h + 28) + "px");
          return h;
        });
        const textH = Math.max(...hs) + 28;
        const vh = window.innerHeight;
        // reading downwards the header is tucked away, so the card sits 8px from the top
        const bottom = 8 + stage.offsetHeight;
        const line = Math.round(Math.min(vh - 2, Math.max(bottom + 8, vh - textH - 6)));
        sc.style.setProperty("--step-h", Math.round(Math.max(textH + 24, (vh - bottom) * 0.9)) + "px");
        margin = `-${line}px 0px -${vh - line - 1}px 0px`;
      }
      io = new IntersectionObserver(es => { es.filter(e => e.isIntersecting).forEach(e => activate(e.target)); }, { rootMargin: margin });
      steps.forEach(s => io.observe(s));
    };
    steps[0].classList.add("on");
    mark(steps[0]);
    let timer = 0, vw = window.innerWidth, vh0 = window.innerHeight;
    const again = () => { clearTimeout(timer); timer = setTimeout(watch, 200); };
    // phone address bars change the height by a little on every swipe: only react to real changes
    window.addEventListener("resize", () => { if (window.innerWidth !== vw || Math.abs(window.innerHeight - vh0) > 120) { vw = window.innerWidth; vh0 = window.innerHeight; again(); } });
    redraws.push(again);
    setTimeout(watch, 0);
    if (document.fonts) document.fonts.ready.then(again);
  });

  /* =========================================================
     Hero: Exhibit 1, headline shares
     ========================================================= */
  (function hero() {
    const svg = d3.select("#heroChart");
    const rows = [
      { k: "hb_ciso", v: share(live, c => has(c, "has_ciso")) },
      { k: "hb_quarterly", v: share(live, c => c.q === 0) },
      { k: "hb_nist", v: share(live, c => has(c, "fw_nist")) },
      { k: "hb_same", v: share(yoy, c => c.yy > 0.95) },
      { k: "hb_line", v: share(live, c => site.reports[c.r] !== "Unspecified"), hi: true },
      { k: "hb_mat", v: matX, hi: true },
    ];
    let played = false;
    function draw(animate) {
      const W = svg.node().getBoundingClientRect().width;
      const rowH = 58, H = rows.length * rowH;
      svg.attr("height", H).attr("viewBox", `0 0 ${W} ${H}`);
      const x = d3.scaleLinear().domain([0, 100]).range([0, W - 90]);
      const g = svg.selectAll("g.hr").data(rows).join(en => {
        const g = en.append("g").attr("class", "hr");
        g.append("text").attr("class", "hl");
        g.append("rect").attr("class", "trk").attr("height", 14).attr("rx", 2);
        g.append("rect").attr("class", "bar").attr("height", 14).attr("rx", 2).attr("width", 0);
        g.append("line").attr("class", "half");
        g.append("text").attr("class", "hv");
        return g;
      }).attr("transform", (d, i) => `translate(0,${i * rowH})`);
      g.select(".hl").attr("x", 0).attr("y", 18).style("font", "500 15px var(--font-body)").style("fill", "var(--ink)").text(d => t(d.k));
      g.select(".trk").attr("x", 0).attr("y", 28).attr("width", x(100)).style("fill", "var(--rule-soft)");
      g.select(".half").attr("x1", x(50)).attr("x2", x(50)).attr("y1", 25).attr("y2", 45).style("stroke", "var(--faint)").style("stroke-dasharray", "2 2");
      const bar = g.select(".bar").attr("x", 0).attr("y", 28).style("fill", d => d.hi ? "var(--accent)" : "var(--primary)");
      g.select(".hv").attr("x", W).attr("y", 41).attr("text-anchor", "end").style("font", "600 22px var(--font-body)").style("font-variant-numeric", "tabular-nums")
        .style("fill", d => d.hi ? "var(--accent)" : "var(--ink)").text(d => fmtPct(d.v));
      if (animate && !reduce) bar.attr("width", 0).transition().duration(900).delay((d, i) => 150 + i * 70).ease(d3.easeCubicOut).attr("width", d => x(d.v));
      else bar.attr("width", d => x(d.v));
    }
    draw(!played); played = true;
    let rw = 0;
    new ResizeObserver(() => { const w = svg.node().getBoundingClientRect().width; if (Math.abs(w - rw) > 2) { rw = w; draw(false); } }).observe(svg.node());
    redraws.push(() => draw(false));
  })();

  /* =========================================================
     1. Waffle: each square is 1% of companies. Views change colour only, in one calm sweep.
     ========================================================= */
  (function waffle() {
    const svg = d3.select("#waffle");
    const titleEl = document.getElementById("ex2Title");
    const gW = svg.append("g"), gL = svg.append("g");
    const RGROUP = { CEO: "CEO", CIO: "CIO", CTO: "tech", CDO: "tech", CSO: "tech", CFO: "fin", CRO: "fin", Legal: "fin", COO: "other", "Other executive": "other", Board: "board", Unspecified: "none" };
    const views = {
      size: { key: c => c.z, cats: [[0, 0], [1, 1], [2, 2]], lab: id => t("g_size")[id] },
      lead: { key: c => site.lead[c.l], cats: [["CISO", 0], ["CIO", 1], ["IT VP/Director", 2], ["Security VP/Director", 3], ["CTO", 4], ["CSO", 5], ["CDO", 6], ["Other/Unspecified", 7]], lab: id => t("g_lead")[id] },
      reports: { key: c => RGROUP[site.reports[c.r]] || "none", cats: [["CIO", 1], ["board", 0], ["other", 5], ["tech", 2], ["fin", 3], ["CEO", 4], ["none", 7]], lab: id => t("g_rep")[id] },
      freq: { key: c => site.freq[c.q], cats: [["quarterly_or_more", 0], ["annual", 3], ["periodic_unspecified", 1], ["not_mentioned", 7]], lab: id => t("g_freq")[id] },
    };
    let view = "size";
    const cells = d3.range(100).map(i => ({ i, col: Math.floor(i / 10), row: i % 10 }));
    const rects = gW.selectAll("rect").data(cells).join("rect").attr("class", "wf").attr("rx", 2);

    function groups(v) {
      const def = views[v];
      const gs = def.cats.map(([id, col]) => ({ id, col, n: 0 }));
      const idx = new Map(gs.map((g, i) => [g.id, i]));
      live.forEach(c => { const i = idx.get(def.key(c)); gs[i ?? gs.length - 1].n++; });
      // categories no company falls into are dropped (rules v3 never codes a board as a reporting line)
      for (let i = gs.length - 2; i >= 0; i--) if (!gs[i].n) gs.splice(i, 1);
      const N = live.length;
      gs.forEach(g => { g.p = 100 * g.n / N; g.sq = Math.floor(g.p); g.rem = g.p - g.sq; });
      let left = 100 - d3.sum(gs, g => g.sq);
      gs.slice().sort((a, b) => b.rem - a.rem).forEach(g => { if (left > 0) { g.sq++; left--; } });
      let k = 0; gs.forEach(g => { g.start = k; k += g.sq; });
      return { gs, N };
    }
    function render(v, animate = true) {
      view = v;
      const { width: W, height: H } = svg.node().getBoundingClientRect();
      const { gs, N } = groups(v);
      setTitle(titleEl, t(`ex2_t_${v}`));
      const tg = document.getElementById("ex2Tier"); tg.hidden = !(v === "lead" && isCaution("lead_role")); tg.title = t("tier_tip");
      // waffle on the left
      const listOnly = W < 480 && (H - 8) / gs.length < 36;
      gW.style("display", listOnly ? "none" : null);
      const side = Math.min(H - 8, W * 0.46), gap = Math.max(2, side * 0.012), cs = (side - gap * 9) / 10;
      const oy = Math.max(0, (H - side) / 2);
      const owner = i => gs.find(g => i >= g.start && i < g.start + g.sq) || gs[gs.length - 1];
      rects.attr("x", d => d.col * (cs + gap)).attr("y", d => oy + d.row * (cs + gap)).attr("width", cs).attr("height", cs)
        .style("transition-delay", d => animate && !reduce ? `${d.i * 4}ms` : "0ms")
        .style("fill", d => cat(owner(d.i).col));
      // ranked list on the right
      const lx = listOnly ? 0 : side + (W < 480 ? 20 : 40), lw = W - lx;
      const rowH = Math.min(W < 480 ? 64 : 56, (H - (listOnly ? 18 : 8)) / gs.length), ly = Math.max(0, (H - rowH * gs.length - (listOnly ? 14 : 0)) / 2);
      const tight = rowH < 36;
      // narrow cards (phones): the value moves down beside the bar so the label gets the full row
      const narrow = lw < 200;
      const x = d3.scaleLinear().domain([0, 100]).range([0, narrow ? lw - 62 : lw - 70]);
      gL.attr("transform", `translate(${lx},${ly})`);
      const sel = gL.selectAll("g.row").data(gs, g => `${v}:${g.id}`);
      sel.exit().interrupt().transition().duration(animate && !reduce ? 180 : 0).style("opacity", 0).remove();
      const en = sel.enter().append("g").attr("class", "row").style("opacity", 0);
      en.append("rect").attr("class", "sw").attr("width", 10).attr("height", 10).attr("rx", 2);
      en.append("text").attr("class", "grp-name");
      en.append("rect").attr("class", "trk").attr("height", 6).attr("rx", 1);
      en.append("rect").attr("class", "bar").attr("height", 6).attr("rx", 1).attr("width", 0);
      en.append("text").attr("class", "val");
      const all = en.merge(sel).attr("transform", (g, i) => `translate(0,${i * rowH})`);
      all.select(".sw").attr("x", 0).attr("y", 6).style("fill", g => cat(g.col));
      all.select(".grp-name").attr("x", 18).attr("y", 15).style("font-size", narrow ? "12px" : null).text(g => views[v].lab(g.id));
      all.select(".trk").attr("x", 18).attr("y", 26).attr("width", x(100)).style("fill", "var(--rule-soft)");
      all.select(".val").attr("x", lw).attr("y", narrow ? 32 : 16).attr("text-anchor", "end").style("font", narrow ? "600 13px var(--font-body)" : "600 15px var(--font-body)").style("font-variant-numeric", "tabular-nums")
        .style("fill", "var(--ink)").text(g => fmtPct(g.p));
      const bar = all.select(".bar").attr("x", 18).attr("y", 26).style("fill", g => cat(g.col));
      if (tight) {   // swatch, label and value on one line with a thin bar under them
        all.select(".sw").attr("y", 2);
        all.select(".grp-name").attr("y", 11).style("font-size", "12px");
        all.select(".val").attr("y", 11).style("font", "600 12px var(--font-body)");
      }
      all.select(".trk").attr("y", tight ? 15 : 26).attr("height", tight ? 3 : 6).attr("width", tight ? lw - 18 : x(100));
      if (tight) x.range([0, lw - 18]);
      bar.attr("y", tight ? 15 : 26).attr("height", tight ? 3 : 6);
      const d0 = animate && !reduce ? 200 : 0;
      en.transition().delay(d0).duration(animate && !reduce ? 350 : 0).style("opacity", 1);
      sel.style("opacity", 1);
      bar.transition().delay((g, i) => d0 + (animate && !reduce ? i * 40 : 0)).duration(animate && !reduce ? 600 : 0).ease(d3.easeCubicOut).attr("width", g => x(g.p));
      svg.selectAll("text.n-note").data([0]).join("text").attr("class", "ax-label n-note").attr("x", lx + 18).attr("y", ly + rowH * gs.length + (tight ? 11 : 14))
        .text(t("companies_n", { n: fmtInt(N) }));
    }
    handlers.waffle = s => render(s);
    render("size", false);
    let rw = 0;
    new ResizeObserver(() => { const r = svg.node().getBoundingClientRect(); if (Math.abs(r.width - rw) > 2) { rw = r.width; render(view, false); } }).observe(svg.node());
    redraws.push(() => { titleEl.textContent = ""; render(view, false); });
  })();

  /* =========================================================
     2. Heatmap
     ========================================================= */
  (function heat() {
    const svg = d3.select("#heat");
    const filters = [
      { id: "all", k: "f_all", fn: () => true },
      { id: "sp", k: "f_sp", fn: c => c.p === 1 },
      { id: "large", k: "f_large", fn: c => c.z === 0 },
      { id: "mid", k: "f_mid", fn: c => c.z === 1 },
      { id: "small", k: "f_small", fn: c => c.z === 2 },
      { id: "reg", k: "f_reg", fn: c => !site.regimes[c.g].startsWith("None") },
    ];
    let filt = "all", mode = "share";
    const fbox = d3.select("#heatFilter");
    function chips() {
      fbox.selectAll("button").data(filters).join("button").attr("class", "chip").attr("type", "button")
        .attr("aria-pressed", f => f.id === filt).text(f => t(f.k))
        .on("click", (e, f) => { filt = f.id; fbox.selectAll("button").attr("aria-pressed", d => d.id === filt); draw(); });
    }
    d3.selectAll("#heatMode .chip").on("click", function () { mode = this.dataset.mode; d3.selectAll("#heatMode .chip").attr("aria-pressed", function () { return this.dataset.mode === mode; }); draw(); });
    const readout = d3.select("#heatReadout");
    const resetReadout = () => readout.html(`<div class="r-title">${t("ro_title")}</div><div class="r-sub">${t("ro_sub")}</div>`);
    function compute() {
      const base = live.filter(filters.find(f => f.id === filt).fn);
      const cols = [{ id: -1, name: "All", items: base }].concat(site.sectors.map((s, i) => ({ id: i, name: s, items: base.filter(c => c.s === i) })));
      const allShare = F.map(f => share(base, c => has(c, f.key)));
      const cells = [];
      F.forEach((f, r) => cols.forEach((col, ci) => {
        const v = share(col.items, c => has(c, f.key));
        cells.push({ r, ci, f, col, v, d: v == null ? null : v - allShare[r], n: col.items.length });
      }));
      return { cols, cells, base };
    }
    function draw() {
      const { cols, cells, base } = compute();
      setTitle(document.getElementById("ex3Title"), t(mode === "share" ? "ex3_title" : "ex3_title_diff"));
      const W = svg.node().getBoundingClientRect().width;
      const labW = lang === "zh" ? 190 : 214, top = 96, cw = (W - labW) / cols.length, ch = 31;
      const H = top + F.length * ch + 4;
      svg.attr("height", H).attr("viewBox", `0 0 ${W} ${H}`);
      const seqStops = [0, 1, 2, 3, 4].map(i => tok(`--heat-${i}`)), divStops = [0, 1, 2, 3, 4].map(i => tok(`--div-${i}`));
      const seq = d3.piecewise(d3.interpolateLab, seqStops), div = d3.piecewise(d3.interpolateLab, divStops);
      const empty = c => c.v == null || c.n < 15;
      const color = c => empty(c) ? "transparent" : mode === "share" ? seq(c.v / 100) : div(Math.max(0, Math.min(1, (c.d + 25) / 50)));
      const textCol = c => empty(c) ? tok("--faint") : (d3.lab(color(c)).l < 58 ? "#ffffff" : "#14213a");
      const short = t("sec_short");

      svg.selectAll("text.colh").data(cols, d => d.id).join("text").attr("class", "colh ax-label")
        .attr("transform", (d, i) => `translate(${labW + i * cw + cw / 2 - 4},${top - 12}) rotate(-40)`)
        .style("fill", d => d.id === -1 ? "var(--ink)" : null).style("font-weight", d => d.id === -1 ? 650 : null)
        .text(d => d.id === -1 ? t("col_all") : (short[d.name] || d.name));
      svg.selectAll("text.rowh").data(F).join("text").attr("class", "rowh").attr("x", labW - 14).attr("y", (d, i) => top + i * ch + ch / 2 + 4.5)
        .attr("text-anchor", "end").style("font-size", "13.5px").style("fill", "var(--ink)").text(d => fLabel(d))
        .call(markTier, d => d.key);
      svg.selectAll("line.sep").data([0]).join("line").attr("class", "sep").attr("x1", labW + cw).attr("x2", labW + cw).attr("y1", top - 4).attr("y2", H)
        .style("stroke", "var(--surface)").style("stroke-width", 5);

      const g = svg.selectAll("g.cells").data([0]).join("g").attr("class", "cells");
      const rect = g.selectAll("rect.cell").data(cells, d => `${d.r}-${d.col.id}`).join("rect").attr("class", "cell")
        .attr("x", d => labW + d.ci * cw + 1).attr("y", d => top + d.r * ch + 1).attr("width", cw - 2).attr("height", ch - 2).attr("rx", 2)
        .style("stroke", d => empty(d) ? "var(--rule)" : "none").style("stroke-dasharray", "2 3");
      rect.style("transition-delay", d => reduce ? "0ms" : `${(d.ci + d.r) * 10}ms`).style("fill", color);
      g.selectAll("text.cell-txt").data(cells, d => `${d.r}-${d.col.id}`).join("text").attr("class", "cell-txt")
        .attr("x", d => labW + d.ci * cw + cw / 2).attr("y", d => top + d.r * ch + ch / 2 + 4).attr("text-anchor", "middle")
        .style("fill", textCol)
        .text(d => empty(d) ? "–" : mode === "share" ? Math.round(d.v) : (d.d > 0 ? "+" : "") + Math.round(d.d));
      const hl = svg.selectAll("rect.cell-hi").data([0]).join("rect").attr("class", "cell-hi").attr("rx", 3).style("opacity", 0);
      rect.on("mouseenter focus", (e, d) => {
        hl.attr("x", labW + d.ci * cw).attr("y", top + d.r * ch).attr("width", cw).attr("height", ch).style("opacity", 1);
        const fname = t(filters.find(f => f.id === filt).k);
        const colName = d.col.id === -1 ? t("col_all") : (short[d.col.name] || d.col.name);
        readout.html("");
        readout.append("div").attr("class", "r-title").text(`${colName} · ${fLabel(d.f)}`)
          .call(s => { if (isCaution(d.f.key)) s.append("span").attr("class", "tier-tag").attr("title", t("tier_tip")).text(t("tier_caution")); });
        readout.append("div").attr("class", "r-val").text(d.v == null ? "–" : fmtPct(d.v, 0));
        readout.append("div").attr("class", "r-sub").text(d.n < 15 ? t("ro_few", { n: d.n }) :
          `${t("ro_of", { a: fmtInt(Math.round(d.v * d.n / 100)), n: fmtInt(d.n), f: fname })} ${d.col.id === -1 ? "" : t("ro_gap", { d: `${d.d >= 0 ? "+" : ""}${d.d.toFixed(0)}` })}`);
      });
      svg.on("mouseleave", () => hl.style("opacity", 0));
      const lg = d3.select("#heatLegend").html("");
      const stops = mode === "share" ? seqStops : divStops;
      lg.append("span").text(mode === "share" ? t("lg_share_lo") : t("lg_diff_lo"));
      lg.append("span").attr("class", "ramp").style("background", `linear-gradient(90deg, ${stops.join(", ")})`);
      lg.append("span").text(mode === "share" ? t("lg_share_hi") : t("lg_diff_hi"));
      lg.append("span").style("margin-left", "auto").text(t("companies_n", { n: fmtInt(base.length) }));
    }
    chips(); resetReadout(); draw();
    new ResizeObserver(() => draw()).observe(svg.node().parentNode);
    themeHooks.push(draw);
    redraws.push(() => { chips(); resetReadout(); draw(); });
  })();

  /* =========================================================
     3. Strip plot by size
     ========================================================= */
  (function strip() {
    const svg = d3.select("#strip");
    const titleEl = document.getElementById("ex4Title");
    const rows = [0, 1, 2].map(z => ({ z, items: live.filter(c => c.z === z && c.m != null) }));
    const gAx = svg.append("g").attr("class", "ax"), gRows = svg.append("g"), gDots = svg.append("g"), gMed = svg.append("g");
    const jitter = s => { let h = 2166136261; for (const ch of s) { h ^= ch.charCodeAt(0); h = Math.imul(h, 16777619); } return ((h >>> 0) % 10000) / 10000; };
    const all = rows.flatMap(r => r.items.map(c => ({ c, row: r.z, j: jitter(c.t), j2: jitter(c.t + "x") })));
    const dots = gDots.selectAll("circle").data(all).join("circle").attr("r", 2.2).style("fill", d => cat(d.row)).style("fill-opacity", 0.42);
    let key = "m";
    function render(k, animate = true) {
      key = k;
      setTitle(titleEl, t("ex4_t", { label: t(`sc_${k}`) }));
      const { width: W, height: H } = svg.node().getBoundingClientRect();
      const left = lang === "zh" ? 130 : 150, right = 24, top = 16, bottom = 36;
      const x = d3.scaleLinear().domain([0, 100]).range([left, W - right]);
      const rh = (H - top - bottom) / rows.length;
      const tr = d3.transition().duration(animate ? DUR : 0).ease(d3.easeCubicInOut);
      gAx.attr("transform", `translate(0,${H - bottom + 8})`).call(d3.axisBottom(x).ticks(W < 560 ? 5 : 10).tickSize(-(H - top - bottom + 8))).call(g => g.select(".domain").remove())
        .call(g => g.selectAll(".tick line").style("stroke", "var(--rule-soft)"));
      gRows.selectAll("g").data(rows).join(en => { const g = en.append("g"); g.append("text").attr("class", "grp-name"); g.append("text").attr("class", "grp-val"); return g; })
        .attr("transform", (r, i) => `translate(0,${top + i * rh + rh / 2})`)
        .call(g => g.select(".grp-name").attr("x", 0).attr("y", -4).text(r => t("g_size")[r.z]))
        .call(g => g.select(".grp-val").attr("x", 0).attr("y", 14).text(r => t("companies_n", { n: fmtInt(r.items.length) })));
      const discrete = k === "mo" || k === "mp";
      dots.transition(tr)
        .attr("cx", d => x(Math.max(0, Math.min(100, d.c[k] + (discrete ? (d.j2 - 0.5) * 3.2 : 0)))))
        .attr("cy", d => top + d.row * rh + rh / 2 + (d.j - 0.5) * rh * 0.6);
      const meds = rows.map((r, i) => { const v = r.items.map(c => c[k]).sort(d3.ascending); return { i, med: d3.median(v), q1: d3.quantile(v, 0.25), q3: d3.quantile(v, 0.75) }; });
      const mg = gMed.selectAll("g.med").data(meds).join(en => {
        const g = en.append("g").attr("class", "med");
        g.append("rect").attr("height", 6).attr("rx", 1).style("fill", "var(--ink)").style("opacity", .16);
        g.append("line").style("stroke", "var(--ink)").style("stroke-width", 2.5);
        g.append("rect").attr("class", "lbg").attr("height", 20).attr("rx", 3).style("fill", "var(--surface)");
        g.append("text").attr("class", "grp-val").attr("text-anchor", "middle").style("fill", "var(--ink)").style("font-weight", 650);
        return g;
      }).attr("transform", m => `translate(0,${top + m.i * rh + rh / 2})`);
      mg.select("rect").transition(tr).attr("x", m => x(m.q1)).attr("width", m => Math.max(2, x(m.q3) - x(m.q1))).attr("y", -3);
      mg.select("line").transition(tr).attr("x1", m => x(m.med)).attr("x2", m => x(m.med)).attr("y1", -rh * 0.36).attr("y2", rh * 0.36);
      mg.select(".lbg").transition(tr).attr("x", m => x(m.med) - 48).attr("width", 96).attr("y", -rh * 0.36 - 24);
      mg.select("text").transition(tr).attr("x", m => x(m.med)).attr("y", -rh * 0.36 - 9).tween("text", function (m) {
        const el = this, from = parseFloat(el.dataset.v || m.med), i = d3.interpolateNumber(from, m.med); el.dataset.v = m.med;
        return tt => { el.textContent = t("median_v", { v: i(tt).toFixed(1) }); };
      });
    }
    handlers.strip = s => render(s);
    render("m", false);
    let rw = 0;
    new ResizeObserver(() => { const w = svg.node().getBoundingClientRect().width; if (Math.abs(w - rw) > 2) { rw = w; render(key, false); } }).observe(svg.node());
    redraws.push(() => { titleEl.textContent = ""; render(key, false); });
  })();

  /* =========================================================
     4. Change: slope, histogram, pairs
     ========================================================= */
  (function change() {
    const svg = d3.select("#changeChart");
    const titleEl = document.getElementById("ex5Title");
    const gSlope = svg.append("g"), gHist = svg.append("g"), gPairs = svg.append("g");
    let view = "slope";
    function drawSlope(W, H, animate) {
      gSlope.selectAll("*").remove();
      const left = 56, right = lang === "zh" ? 230 : 270, top = 16, bottom = 36;
      const ys = ["Y1", "Y2", "Y3"];
      const x = d3.scalePoint().domain(ys).range([left, W - right]);
      const y = d3.scaleLinear().domain([0, 100]).range([H - bottom, top]);
      gSlope.append("g").attr("class", "ax").attr("transform", `translate(${left - 16},0)`).call(d3.axisLeft(y).ticks(5).tickFormat(d => d + "%").tickSize(-(W - right - left + 32)))
        .call(g => g.select(".domain").remove()).call(g => g.selectAll(".tick line").style("stroke", "var(--rule-soft)"));
      ys.forEach((yv, i) => gSlope.append("text").attr("class", "ax-label").attr("x", x(yv)).attr("y", H - bottom + 24).attr("text-anchor", "middle").text(t("fy")[i]));
      const lines = F.map((f, i) => ({ f, v: site.panel.shares[f.key], i }));
      const grow = lines.slice().sort((a, b) => (b.v[2] - b.v[0]) - (a.v[2] - a.v[0]));
      const top3 = new Set(grow.slice(0, 3).map(l => l.f.key));
      const line = d3.line().x((d, i) => x(ys[i])).y(d => y(d)).curve(d3.curveMonotoneX);
      const paths = gSlope.selectAll("path.sl").data(lines).join("path").attr("class", "sl").attr("d", d => line(d.v))
        .style("fill", "none").style("stroke", d => top3.has(d.f.key) ? "var(--accent)" : "var(--faint)").style("stroke-width", d => top3.has(d.f.key) ? 2.4 : 1.2)
        .style("opacity", d => top3.has(d.f.key) ? 1 : .6);
      if (animate && !reduce) paths.each(function (d, i) { const L = this.getTotalLength(); d3.select(this).attr("stroke-dasharray", `${L} ${L}`).attr("stroke-dashoffset", L).transition().duration(900).delay(i * 25).ease(d3.easeCubicOut).attr("stroke-dashoffset", 0); });
      const labs = lines.map(l => ({ ...l, ty: y(l.v[2]) })).sort((a, b) => a.ty - b.ty);
      for (let it = 0; it < 80; it++) for (let i = 1; i < labs.length; i++) { const d = labs[i].ty - labs[i - 1].ty; if (d < 14) { labs[i].ty += (14 - d) / 2; labs[i - 1].ty -= (14 - d) / 2; } }
      const lg = gSlope.selectAll("g.sl-lab").data(labs).join("g").attr("class", "sl-lab").attr("transform", d => `translate(${W - right + 12},${d.ty})`);
      lg.append("text").attr("class", "grp-val").attr("dy", 4).style("fill", d => top3.has(d.f.key) ? "var(--ink)" : "var(--muted)").style("font-weight", d => top3.has(d.f.key) ? 650 : 400)
        .text(d => `${d.v[2].toFixed(0)}%  ${fLabel(d.f)}`).call(markTier, d => d.f.key);
      gSlope.selectAll("circle").data(lines.flatMap(l => l.v.map((v, i) => ({ v, i, l })))).join("circle").attr("cx", d => x(ys[d.i])).attr("cy", d => y(d.v)).attr("r", 2.6)
        .style("fill", d => top3.has(d.l.f.key) ? "var(--accent)" : "var(--faint)");
    }
    function drawHist(W, H, animate) {
      gHist.selectAll("*").remove();
      const vals = live.filter(c => c.yy != null).map(c => c.yy);
      const left = 56, right = 16, top = 30, bottom = 44;
      const x = d3.scaleLinear().domain([0.5, 1]).range([left, W - right]);
      const bins = d3.bin().domain([0.5, 1]).thresholds(d3.range(0.5, 1.0001, 0.01))(vals.filter(v => v >= 0.5));
      const y = d3.scaleLinear().domain([0, d3.max(bins, b => b.length)]).nice().range([H - bottom, top]);
      gHist.append("g").attr("class", "ax").attr("transform", `translate(0,${H - bottom})`).call(d3.axisBottom(x).ticks(10)).call(g => g.select(".domain").style("stroke", "var(--rule)"));
      gHist.append("g").attr("class", "ax").attr("transform", `translate(${left},0)`).call(d3.axisLeft(y).ticks(5).tickSize(-(W - left - right))).call(g => g.select(".domain").remove())
        .call(g => g.selectAll(".tick line").style("stroke", "var(--rule-soft)"));
      gHist.append("text").attr("class", "ax-label").attr("x", W - right).attr("y", H - 6).attr("text-anchor", "end").text(t("hist_x"));
      gHist.append("text").attr("class", "ax-label").attr("x", left).attr("y", top - 14).text(t("hist_y"));
      const b = gHist.selectAll("rect").data(bins).join("rect").attr("x", d => x(d.x0) + 1).attr("width", d => Math.max(1, x(d.x1) - x(d.x0) - 2)).attr("rx", 1)
        .style("fill", d => d.x0 >= 0.95 ? "var(--accent)" : "var(--primary)").style("opacity", d => d.x0 >= 0.95 ? 1 : .35);
      if (animate && !reduce) b.attr("y", H - bottom).attr("height", 0).transition().duration(700).delay((d, i) => i * 10).ease(d3.easeCubicOut).attr("y", d => y(d.length)).attr("height", d => H - bottom - y(d.length));
      else b.attr("y", d => y(d.length)).attr("height", d => H - bottom - y(d.length));
      const xs = x(0.95);
      gHist.append("line").attr("x1", xs).attr("x2", xs).attr("y1", top - 6).attr("y2", H - bottom).style("stroke", "var(--ink)").style("stroke-dasharray", "3 3");
      const above = 100 * vals.filter(v => v > 0.95).length / vals.length;
      gHist.append("text").attr("x", xs - 10).attr("y", top + 8).attr("text-anchor", "end").style("font", "650 15px var(--font-body)").style("fill", "var(--ink)").text(t("hist_above", { p: above.toFixed(0) }));
      gHist.append("text").attr("class", "ax-label").attr("x", xs - 10).attr("y", top + 26).attr("text-anchor", "end").text(t("hist_copy"));
    }
    function drawPairs(W, H, animate) {
      gPairs.selectAll("*").remove();
      const byT = Object.fromEntries(cos.map(c => [c.t, c]));
      const pairs = site.pairs.slice(0, 8);
      const left = 330, right = 60, top = 36;
      const rowH = Math.min(54, (H - top - 50) / pairs.length);
      const x = d3.scaleLinear().domain([0, 1]).range([left, W - right]);
      gPairs.append("g").attr("class", "ax").attr("transform", `translate(0,${top - 10})`).call(d3.axisTop(x).ticks(5).tickFormat(d3.format(".1f"))).call(g => g.select(".domain").remove());
      const med = d3.median(live, c => c.ps);
      gPairs.append("line").attr("x1", x(med)).attr("x2", x(med)).attr("y1", top - 8).attr("y2", top + pairs.length * rowH).style("stroke", "var(--ink)").style("stroke-dasharray", "3 3");
      gPairs.append("text").attr("class", "ax-label").attr("x", x(med) + 6).attr("y", top + pairs.length * rowH + 16).text(t("pairs_med", { v: med.toFixed(2) }));
      const g = gPairs.selectAll("g.pr").data(pairs).join("g").attr("class", "pr").attr("transform", (d, i) => `translate(0,${top + i * rowH + rowH / 2})`);
      g.append("text").attr("class", "grp-name").attr("x", 0).attr("y", -3).text(d => `${d.a} & ${d.b}`);
      g.append("text").attr("class", "grp-val").attr("x", 0).attr("y", 14).style("display", rowH < 38 ? "none" : null).text(d => { const a = byT[d.a], b = byT[d.b]; const s = `${a ? a.n : d.a} / ${b ? b.n : d.b}`; return s.length > 40 ? s.slice(0, 39) + "…" : s; });
      g.append("rect").attr("x", x(0)).attr("y", -4).attr("height", 8).attr("rx", 1).style("fill", "var(--rule-soft)").attr("width", x(1) - x(0));
      const bar = g.append("rect").attr("x", x(0)).attr("y", -4).attr("height", 8).attr("rx", 1).style("fill", "var(--primary)");
      if (animate && !reduce) bar.attr("width", 0).transition().duration(800).delay((d, i) => i * 60).ease(d3.easeCubicOut).attr("width", d => x(d.sim) - x(0));
      else bar.attr("width", d => x(d.sim) - x(0));
      g.append("text").attr("class", "grp-val").attr("x", d => x(d.sim) + 8).attr("y", 4.5).style("fill", "var(--ink)").style("font-weight", 600).text(d => d.sim.toFixed(3));
    }
    function render(v, animate = true) {
      view = v;
      setTitle(titleEl, t(`ex5_t_${v}`));
      const { width: W, height: H } = svg.node().getBoundingClientRect();
      const map = { slope: [gSlope, drawSlope], hist: [gHist, drawHist], pairs: [gPairs, drawPairs] };
      Object.entries(map).forEach(([k, [g, fn]]) => {
        g.interrupt();
        if (k === v) { fn(W, H, animate); g.style("opacity", animate && !reduce ? 0 : 1).transition().delay(animate && !reduce ? 160 : 0).duration(animate && !reduce ? 450 : 0).style("opacity", 1); }
        else g.transition().duration(animate && !reduce ? 160 : 0).style("opacity", 0).on("end", () => g.selectAll("*").remove());
      });
    }
    handlers.change = s => render(s);
    render("slope", false);
    let rw = 0;
    new ResizeObserver(() => { const w = svg.node().getBoundingClientRect().width; if (Math.abs(w - rw) > 2) { rw = w; render(view, false); } }).observe(svg.node());
    redraws.push(() => { titleEl.textContent = ""; render(view, false); });
  })();

  /* =========================================================
     5. XBRL flags vs text
     ========================================================= */
  (function xbrl() {
    const svg = d3.select("#xbrl");
    function legend() {
      d3.select("#xbrlLegend").html(`<span><span class="bar" style="background:var(--faint)"></span>${t("lg_xbrl")}</span><span><span class="bar" style="background:var(--primary)"></span>${t("lg_text")}</span>`);
    }
    function draw(animate) {
      const data = site.xbrl.map((d, i) => ({ ...d, label: (t("xbrl_labels") || [])[i] || d.flag, alert: d.flag.startsWith("Risks materially") }));
      // the materiality flag's text proxy (prior incident mentioned) is a lower bound: high precision, low recall
      const lower = d => d.alert && site.rules;
      const W = svg.node().getBoundingClientRect().width;
      const top = 26, rowH = 70, H = top + data.length * rowH + (data.some(lower) ? 16 : 0);
      svg.attr("height", H).attr("viewBox", `0 0 ${W} ${H}`).selectAll("*").remove();
      const x = d3.scaleLinear().domain([0, 100]).range([0, W - 70]);
      svg.append("g").attr("class", "ax").attr("transform", `translate(0,${top - 8})`).call(d3.axisTop(x).ticks(5).tickFormat(d => d + "%")).call(g => g.select(".domain").remove());
      const g = svg.selectAll("g.xr").data(data).join("g").attr("class", "xr").attr("transform", (d, i) => `translate(0,${top + i * rowH + 18})`);
      g.append("text").attr("x", 0).attr("y", 0).style("font", "600 14.5px var(--font-body)").style("fill", "var(--ink)").text(d => d.label)
        .call(markTier, d => lower(d) ? "prior_incident_mentioned" : null);
      g.filter(lower).append("text").attr("x", 0).attr("y", 51).style("font-size", "12.5px").style("fill", "var(--muted)")
        .text(t("xbrl_prior_note"));
      [["xbrl", "var(--faint)", 10], ["text", "var(--primary)", 25]].forEach(([k, col, yy]) => {
        g.append("rect").attr("x", 0).attr("y", yy).attr("height", 10).attr("rx", 1).style("fill", "var(--rule-soft)").attr("width", x(100));
        const r = g.append("rect").attr("x", 0).attr("y", yy).attr("height", 10).attr("rx", 1).style("fill", d => d.alert && k === "xbrl" ? "var(--accent)" : col);
        if (animate && !reduce) r.attr("width", 0).transition().duration(800).delay((d, i) => i * 80 + (k === "text" ? 100 : 0)).ease(d3.easeCubicOut).attr("width", d => x(d[k]));
        else r.attr("width", d => x(d[k]));
        g.append("text").attr("class", "grp-val").attr("x", x(100) + 10).attr("y", yy + 9.5).style("fill", "var(--ink)").style("font-weight", k === "text" ? 600 : 400)
          .text(d => (k === "text" && lower(d) ? "≥" : "") + fmtPct(d[k]));
      });
    }
    legend();
    let drawn = false;
    const io = new IntersectionObserver(es => { if (es[0].isIntersecting && !drawn) { drawn = true; draw(true); } }, { threshold: 0.25 });
    io.observe(svg.node());
    draw(false);
    new ResizeObserver(() => draw(false)).observe(svg.node().parentNode);
    redraws.push(() => { legend(); draw(false); });
  })();

  /* =========================================================
     6. Incident timeline
     ========================================================= */
  (function incidents() {
    const svg = d3.select("#timeline");
    const ev = site.events.map(e => ({ ...e, date: d3.timeParse("%Y-%m-%d")(e.d) }));
    const MAT = [["material", "var(--alert)"], ["undetermined", "var(--accent)"], ["not_material", "var(--cat-1)"], ["none", "var(--faint)"]];
    const matCol = Object.fromEntries(MAT);
    function side() {
      const rows = t("inc_rows"), vals = [ev.length, ev.filter(e => e.p).length, ev.filter(e => e.mf === "material").length, ev.filter(e => e.ff === "material").length, ev.filter(e => e.e).length];
      d3.select("#incLedger").selectAll("div").data(rows.map((r, i) => [r, vals[i]])).join("div").html(d => `<dt>${d[0]}</dt><dd>${d[1]}</dd>`);
      d3.select("#incLegend").html(MAT.map(m => `<span><span class="sw" style="background:${m[1]}"></span>${t("mat")[m[0]]}</span>`).join("")
        + `<span>${lang === "zh" ? "点击任一圆点打开案例页" : "Click any dot to open its case page"}</span>`);
    }
    function draw(animate) {
      const W = svg.node().getBoundingClientRect().width;
      const x = d3.scaleTime().domain([new Date(2023, 11, 1), new Date(2026, 11, 1)]).range([16, W - 16]);
      const lanes = [];
      ev.slice().sort((a, b) => a.date - b.date).forEach(e => { const cx = x(e.date); let r = lanes.findIndex(end => cx - 9 > end); if (r < 0) { r = lanes.length; lanes.push(0); } lanes[r] = cx + 20 + e.t.length * 7.5; });
      const H = 36 + 22 + lanes.length * 30 + 12;
      svg.attr("height", H).attr("viewBox", `0 0 ${W} ${H}`).selectAll("*").remove();
      const base = H - 36;
      const loc = lang === "zh" ? (d => d.getMonth() === 0 ? `${d.getFullYear()}` : `${d.getMonth() + 1}月`) : (d => d.getMonth() === 0 ? d3.timeFormat("%Y")(d) : d3.timeFormat("%b")(d));
      svg.append("g").attr("class", "ax").attr("transform", `translate(0,${base})`).call(d3.axisBottom(x).ticks(d3.timeMonth.every(3)).tickFormat(loc))
        .call(g => g.select(".domain").style("stroke", "var(--ink)"));
      const ends = [], pts = [];
      ev.slice().sort((a, b) => a.date - b.date).forEach(e => {
        const cx = x(e.date), w = 20 + e.t.length * 7.5;
        let r = ends.findIndex(end => cx - 9 > end);
        if (r < 0) { r = ends.length; ends.push(0); }
        ends[r] = cx + w;
        pts.push({ e, cx, cy: base - 22 - r * 30 });
      });
      const g = svg.selectAll("g.ev").data(pts).join("g").attr("class", "ev").attr("transform", d => `translate(${d.cx},${d.cy})`);
      g.append("line").attr("y1", 0).attr("y2", d => base - d.cy).style("stroke", "var(--rule)");
      const c = g.append("circle").style("fill", d => matCol[d.e.mf] || "var(--faint)").style("stroke", d => d.e.e ? "var(--ink)" : "none").style("stroke-width", 1.6);
      if (animate && !reduce) c.attr("r", 0).transition().duration(500).delay((d, i) => i * 35).ease(d3.easeCubicOut).attr("r", 7);
      else c.attr("r", 7);
      g.append("text").attr("x", 11).attr("y", 4.5).style("font", "600 12px var(--font-body)").style("fill", "var(--ink)").text(d => d.e.t);
      g.append("title").text(d => `${coName(d.e.t, d.e.n)} · ${d.e.d} · ${d.e.s}${d.e.e ? " · " + t("near_earn") : ""}`);
      // every incident opens its case page
      g.classed("go", true).attr("tabindex", 0).attr("role", "link")
        .on("click", (ev, d) => { location.hash = `case/${caseModule.idOf(d.e)}`; })
        .on("keydown", (ev, d) => { if (ev.key === "Enter") location.hash = `case/${caseModule.idOf(d.e)}`; });
    }
    caseModule.setSite(site);
    side();
    let drawn = false;
    new IntersectionObserver(es => { if (es[0].isIntersecting && !drawn) { drawn = true; draw(true); } }, { threshold: 0.2 }).observe(svg.node());
    draw(false);
    new ResizeObserver(() => draw(false)).observe(svg.node().parentNode);
    redraws.push(() => { side(); draw(false); });
  })();

  /* =========================================================
     7. Benchmark
     ========================================================= */
  (function bench() {
    const input = document.getElementById("q"), sug = document.getElementById("suggest");
    const titleEl = document.getElementById("ex8Title");
    const byT = Object.fromEntries(cos.map(c => [c.t, c]));
    const pool = live.slice().sort((a, b) => (a.k ?? 1e9) - (b.k ?? 1e9));
    let sel = -1, list = [];
    function search(q) {
      q = q.trim().toLowerCase(); if (!q) return [];
      const a = pool.filter(c => c.t.toLowerCase() === q), b = pool.filter(c => c.t.toLowerCase().startsWith(q) && !a.includes(c)),
        n = pool.filter(c => c.n.toLowerCase().includes(q) && !a.includes(c) && !b.includes(c));
      return a.concat(b, n).slice(0, 8);
    }
    function showSug() {
      list = search(input.value); sel = -1;
      if (!list.length) { sug.hidden = true; return; }
      sug.innerHTML = ""; list.forEach((c, i) => {
        const b = document.createElement("button"); b.type = "button"; b.id = `sg-${i}`;
        b.innerHTML = `<span class="tk"></span><span></span>`; b.children[0].textContent = c.t; b.children[1].textContent = c.n;
        b.addEventListener("mousedown", e => { e.preventDefault(); pick(c); }); sug.appendChild(b);
      });
      sug.hidden = false;
    }
    input.addEventListener("input", showSug);
    input.addEventListener("focus", () => input.select());
    input.addEventListener("keydown", e => {
      if (sug.hidden) return;
      if (e.key === "ArrowDown" || e.key === "ArrowUp") { e.preventDefault(); sel = (sel + (e.key === "ArrowDown" ? 1 : -1) + list.length) % list.length; [...sug.children].forEach((b, i) => b.classList.toggle("sel", i === sel)); }
      if (e.key === "Enter") { e.preventDefault(); pick(list[Math.max(0, sel)]); }
      if (e.key === "Escape") sug.hidden = true;
    });
    input.addEventListener("blur", () => setTimeout(() => sug.hidden = true, 120));
    const svg = d3.select("#benchChart");
    const secName = i => lang === "zh" ? (t("sec_short")[site.sectors[i]] || site.sectors[i]) : site.sectors[i];
    function peersOf(c) {
      const sep = lang === "zh" ? "，" : ", ";
      let p = live.filter(o => o.s === c.s && o.z === c.z && o !== c), basis = `${secName(c.s)}${sep}${t("peer_size")[c.z] || t("all_sizes")}`;
      if (p.length < 10) { p = live.filter(o => o.s === c.s && o !== c); basis = `${secName(c.s)}${sep}${t("all_sizes")}`; }
      return { p, basis };
    }
    let current = null;
    const oneWindow = window.matchMedia("(min-width: 901px) and (min-height: 600px)");
    // On GitHub Pages (or with ?tvtest for a local check) the card loads TradingView's free mini-chart widget.
    // The claude.ai published page blocks outside scripts, so there the card keeps the static note.
    const LIVE_QUOTE = /\.github\.io$/i.test(location.hostname) || new URLSearchParams(location.search).has("tvtest");
    // Ticker -> TradingView exchange prefix (from the IWV holdings file). Without the prefix TradingView's
    // symbol pages return 404, so a company missing here gets no TradingView link.
    let EXCH = null;
    const exchanges = () => EXCH || (EXCH = fetch("data/exchanges.json").then(r => r.ok ? r.json() : {}).catch(() => ({})));
    const tvSym = tk => tk.replace(/-/g, ".");
    function liveWidget(box, c, ex) {
      // The widget sits behind a transparent shield (pointer-events: none): its own hover layer flashes
      // black/white in dark mode and its click-through opens a 404 page. Links are our buttons below.
      box.innerHTML = `<div class="tv-wrap"><div class="tradingview-widget-container"><div class="tradingview-widget-container__widget"></div></div></div>
        <p class="note">${t("q_tv")}</p>`;
      const wrap = box.querySelector(".tv-wrap"), cont = wrap.firstElementChild;
      new MutationObserver((m, obs) => {
        const f = cont.querySelector("iframe"); if (!f) return;
        obs.disconnect(); f.setAttribute("tabindex", "-1");
        f.addEventListener("load", () => setTimeout(() => wrap.classList.add("ready"), 250), { once: true });
      }).observe(cont, { childList: true, subtree: true });
      setTimeout(() => wrap.classList.add("ready"), 6000);
      const s = document.createElement("script");
      s.src = "https://s3.tradingview.com/external-embedding/embed-widget-mini-symbol-overview.js"; s.async = true;
      s.textContent = JSON.stringify({ symbol: ex ? `${ex}:${tvSym(c.t)}` : tvSym(c.t), width: "100%", height: oneWindow.matches ? "100%" : 200, locale: lang === "zh" ? "zh_CN" : "en",
        dateRange: "6M", colorTheme: themeNow(), isTransparent: true, autosize: oneWindow.matches, chartOnly: false, noTimeScale: false, largeChartUrl: "" });
      cont.appendChild(s);
    }
    if (LIVE_QUOTE) themeHooks.push(() => { if (current) renderQuote(current); });
    function renderQuote(c) {
      const q = document.getElementById("quote"); q.hidden = false;
      const sym = c.t.replace(/\./g, "-");
      const yahoo = `<a class="quote-link" href="https://finance.yahoo.com/quote/${encodeURIComponent(sym)}" target="_blank" rel="noopener" aria-label="${c.t} · Yahoo Finance">${t("q_link", { t: c.t })}</a>`;
      q.innerHTML = `<div class="quote-head"><span class="label">${t("q_k")}</span><span class="quote-tk">${c.t}</span></div>
        <div class="quote-body"><p class="note">${t("q_note")}</p></div>
        <div class="quote-links">${yahoo}</div>`;
      if (LIVE_QUOTE) {
        exchanges().then(map => {
          if (current !== c) return;
          const ex = map[c.t];
          liveWidget(q.querySelector(".quote-body"), c, ex);
          if (ex) q.querySelector(".quote-links").insertAdjacentHTML("beforeend",
            `<a class="quote-link" href="https://www.tradingview.com/symbols/${ex}-${encodeURIComponent(tvSym(c.t))}/" target="_blank" rel="noopener nofollow" aria-label="${c.t} · TradingView">${t("q_tvlink", { t: c.t })}</a>`);
        });
        return;
      }
      PRICES.get(c.t).then(px => {
        if (!px || !px.rows || px.rows.length < 2 || current !== c) return;
        const rows = px.rows.slice(-130), last = rows[rows.length - 1], chg = 100 * (last[1] / rows[0][1] - 1);
        const body = q.querySelector(".quote-body");
        body.innerHTML = `<div class="quote-val"><span class="v">$${(+last[1]).toFixed(2)}</span><span class="d">${chg >= 0 ? "+" : ""}${chg.toFixed(1)}% ${t("q_span")}</span></div><svg class="quote-spark" role="img" aria-label="${t("q_k")} ${c.t}"></svg><p class="note">${t("q_asof", { d: last[0], src: px.source })}</p>`;
        const sp = d3.select(body).select("svg"), W = sp.node().getBoundingClientRect().width || 300, H = 84, pd = d3.utcParse("%Y-%m-%d");
        sp.attr("viewBox", `0 0 ${W} ${H}`);
        const x = d3.scaleUtc(d3.extent(rows, r => pd(r[0])), [0, W]), y = d3.scaleLinear(d3.extent(rows, r => +r[1]), [H - 4, 4]);
        sp.append("path").attr("d", d3.area().x(r => x(pd(r[0]))).y0(H).y1(r => y(+r[1]))(rows)).attr("fill", "var(--primary-soft)");
        sp.append("path").attr("d", d3.line().x(r => x(pd(r[0]))).y(r => y(+r[1]))(rows)).attr("fill", "none").attr("stroke", "var(--primary)").attr("stroke-width", 1.75);
      });
    }
    function pick(c) {
      if (!c) return; current = c; input.value = `${c.t} · ${c.n}`; sug.hidden = true;
      const { p, basis } = peersOf(c);
      const pm = d3.median(p, o => o.m), rank = 100 * p.filter(o => o.m < c.m).length / p.length;
      setTitle(titleEl, t("ex8_t", { t: c.t, n: fmtInt(p.length) }));
      const prof = d3.select("#profile").html("");
      prof.append("h3").text(c.n);
      const tags = prof.append("div").attr("class", "tags");
      const fyi = { Y1: 0, Y2: 1, Y3: 2 }[c.y];
      [c.t, secName(c.s), lang === "en" ? site.subs[c.u] : null, c.p ? (lang === "zh" ? "标普 500" : "S&P 500") : null, t("fy_item", { fy: t("fy")[fyi] })].filter(Boolean)
        .forEach(x => tags.append("span").attr("class", "tag").text(x));
      const sr = prof.append("div").attr("class", "score-row");
      sr.append("div").html(`<div class="label">${t("gov_score")}</div><div class="val">${c.m.toFixed(0)}</div>`);
      sr.append("div").attr("class", "vs").html(`${t("peer_med", { v: pm.toFixed(0) })}<br>${t("higher_than", { r: rank.toFixed(0), n: fmtInt(p.length) })}`);
      const kv = prof.append("dl").attr("class", "kv");
      const L = t("kv"), lead = site.lead[c.l], rep = site.reports[c.r];
      const rows = [[L[0], basis], [L[1], lead === "Other/Unspecified" ? t("not_stated") : (t("g_lead")[lead] || lead)],
        [L[2], rep === "Unspecified" ? t("not_stated") : ((lang === "zh" && T.zh.rep_raw[rep]) || rep)],
        [L[3], t("g_freq")[site.freq[c.q]]],
        [L[4], fmtInt(c.w)], [L[5], c.yy == null ? t("no_prior") : t("similar_p", { p: (100 * c.yy).toFixed(0) })],
        [L[6], c.xt ? `${c.xt} (${t("similar_p", { p: (100 * c.xs).toFixed(0) })})` : "–"], [L[7], c.i ? String(c.i) : t("none")]];
      rows.forEach(([k, v]) => { const d = kv.append("div").attr("class", "pair"); d.append("dt").text(k); d.append("dd").text(v); });
      if (c.url) prof.append("a").attr("href", c.url).attr("target", "_blank").attr("rel", "noopener").text(t("edgar"));
      renderQuote(c);
      drawBars(c, p);
    }
    function drawBars(c, p) {
      const W = svg.node().getBoundingClientRect().width;
      // in one-window mode the rows shrink to what the card has; otherwise they keep their usual height
      const room = oneWindow.matches ? svg.node().parentNode.clientHeight : 0;
      const top = 56, rowH = room ? Math.max(17, Math.min(32, (room - top - 8) / (F.length + 4.4))) : 32;
      const H = room ? Math.round(top + (F.length + 4.4) * rowH + 4) : top + (F.length + 4) * rowH + 34;
      const tight = rowH < 27;
      svg.attr("height", H).attr("viewBox", `0 0 ${W} ${H}`);
      const labW = lang === "zh" ? 200 : 236, x = d3.scaleLinear().domain([0, 100]).range([labW + 40, W - 60]);
      svg.selectAll("g.hdr").data([0]).join(en => { const g = en.append("g").attr("class", "hdr"); g.append("text"); g.append("g").attr("class", "ax"); return g; })
        .call(g => g.select(".ax").attr("transform", `translate(0,${top - 14})`).call(d3.axisTop(x).ticks(5).tickFormat(d => d + "%")).call(a => a.select(".domain").remove()))
        .call(g => g.select("text").attr("x", 0).attr("y", 12).style("font", "600 12.5px var(--font-body)").style("fill", "var(--muted)").text(t("bench_hdr")));
      const data = F.map((f, i) => ({ f, i, yes: has(c, f.key), peer: share(p, o => has(o, f.key)) }));
      const scores = ["mo", "mp", "mt"].map((k, j) => ({ lab: t("sub")[j], k, j, v: c[k], peer: d3.median(p, o => o[k]) }));
      const tr = d3.transition().duration(reduce ? 0 : 600).ease(d3.easeCubicInOut);
      const rowsG = svg.selectAll("g.feat-row").data(data, d => d.f.key).join(en => {
        const g = en.append("g").attr("class", "feat-row");
        g.append("text").attr("class", "fl");
        g.append("circle").attr("class", "mark").attr("r", 6.5);
        g.append("rect").attr("class", "track").attr("height", 8).attr("rx", 1).style("fill", "var(--rule-soft)");
        g.append("rect").attr("class", "bar").attr("height", 8).attr("rx", 1).attr("width", 0);
        g.append("text").attr("class", "pv grp-val");
        return g;
      }).attr("transform", d => `translate(0,${top + d.i * rowH + rowH / 2})`);
      rowsG.select(".fl").attr("x", 0).attr("y", 4.5).style("font-size", tight ? "12.5px" : "13.5px").style("fill", "var(--ink)").text(d => fLabel(d.f))
        .call(markTier, d => d.f.key);
      rowsG.select(".mark").attr("r", tight ? 5 : 6.5).attr("cx", labW + 14).attr("cy", 0).style("fill", d => d.yes ? "var(--primary)" : "var(--surface)").style("stroke", d => d.yes ? "var(--primary)" : "var(--faint)").style("stroke-width", 1.5);
      rowsG.select(".track").attr("x", x(0)).attr("y", -4).attr("width", x(100) - x(0));
      rowsG.select(".bar").attr("x", x(0)).attr("y", -4).style("fill", d => d.yes ? "var(--primary)" : "var(--faint)").style("opacity", d => d.yes ? .9 : .55)
        .transition(tr).attr("width", d => x(d.peer) - x(0));
      rowsG.select(".pv").attr("x", W - 52).attr("y", 4.5).text(d => fmtPct(d.peer, 0));
      const y0 = top + F.length * rowH + (room ? rowH * 0.9 : 30);
      svg.selectAll("text.sc-h").data([0]).join("text").attr("class", "sc-h").attr("x", 0).attr("y", y0).style("font", "600 12.5px var(--font-body)").style("fill", "var(--muted)").text(t("bench_sub"));
      const sG = svg.selectAll("g.sc").data(scores, d => d.k).join(en => {
        const g = en.append("g").attr("class", "sc");
        g.append("text").attr("class", "fl"); g.append("rect").attr("class", "track").attr("height", 12).attr("rx", 1).style("fill", "var(--rule-soft)");
        g.append("rect").attr("class", "bar").attr("height", 12).attr("rx", 1).attr("width", 0).style("fill", "var(--primary)");
        g.append("line").attr("class", "pm").style("stroke", "var(--accent)").style("stroke-width", 3);
        g.append("text").attr("class", "pv grp-val"); return g;
      }).attr("transform", d => `translate(0,${y0 + (room ? rowH * 0.3 : 20) + d.j * rowH + rowH / 2})`);
      sG.select(".fl").attr("x", 0).attr("y", 4.5).style("fill", "var(--ink)").style("font-weight", 650).text(d => d.lab);
      sG.select(".track").attr("x", x(0)).attr("y", -6).attr("width", x(100) - x(0));
      sG.select(".bar").attr("x", x(0)).attr("y", -6).transition(tr).attr("width", d => x(d.v) - x(0));
      sG.select(".pm").transition(tr).attr("x1", d => x(d.peer)).attr("x2", d => x(d.peer)).attr("y1", -11).attr("y2", 11);
      sG.select(".pv").attr("x", W - 52).attr("y", 4.5).style("fill", "var(--ink)").style("font-weight", 600).text(d => d.v.toFixed(0));
    }
    exchanges().then(map => {
      if (current) return;                     // the reader already chose one
      const full = pool.filter(c => c.l != null && c.y && c.url && c.w && c.yy != null && c.xt);
      const listed = full.filter(c => map[c.t]);
      const from = listed.length ? listed : full.length ? full : pool;
      pick(from[Math.floor(Math.random() * from.length)]);
    });
    new ResizeObserver(() => current && drawBars(current, peersOf(current).p)).observe(svg.node().parentNode);
    redraws.push(() => { titleEl.textContent = ""; pick(current); });
    oneWindow.addEventListener("change", () => current && pick(current));
  })();
}
