/* Main-page chapters: start(site, companies) draws Exhibits 1-8, the benchmark and the share-price card. */
"use strict";
/* swap an exhibit title with a short fade */
function setTitle(el, text) {
  clearTimeout(el.fade); el.classList.remove("swap"); if (el.textContent === text) return;
  if (reduce || !el.textContent) { el.textContent = text; return; }
  el.classList.add("swap");
  el.fade = setTimeout(() => { el.textContent = text; el.classList.remove("swap"); }, 220);
}

function start(site, cos, analysis) {
  const F = site.features;
  const fLabel = f => f.key === "reports_to_disclosed" ? (lang === "zh" ? "识别单一上级" : "Single supervisor") : f.key === "has_ciso" ? (lang === "zh" ? "提及 CISO" : "Mentions a CISO") : (lang === "zh" ? (FEAT_ZH[f.key] || f.label) : f.label);
  const has = (c, key) => { const j=F.findIndex(f=>f.key===key); return j>=0 && !!(c.f & (1 << j)); };
  const live = cos.filter(c => c.l != null);
  const share = (arr, fn) => arr.length ? 100 * arr.filter(fn).length / arr.length : null;
  const median = (arr, k) => d3.median(arr, c => c[k]);
  const yoy = live.filter(c => c.yy != null);
  const matX = (site.xbrl.find(x => x.flag.startsWith("Risks materially")) || {}).xbrl;
  // reliability tiers from the labelled test set (site.rules, rules v3); absent in v2 data
  const RF = (site.rules && site.rules.features) || {};
  const tierOf = key => (RF[key] || {}).tier;
  const isCaution = key => tierOf(key === "ciso_lead" ? "lead_role" : key) === "caution";
  // append a small "caution" mark to an SVG text selection, per datum key
  const markTier = (sel, keyOf) => sel.each(function (d) {
    if (!isCaution(keyOf(d))) return;
    d3.select(this).append("tspan").attr("class", "tier-c").attr("dx", 6).text(t("tier_mark")).append("title").text(t("tier_tip"));
  });
  const fmt2 = v => v == null ? "–" : v.toFixed(2);
  const [whole, large, mid, small] = site.groups;
  const triplet = key => [large, mid, small].map(g => g[key].toFixed(1)).join(" / ");
  const tag = site.xbrl.find(x=>x.flag.includes("materially"));
  const records = site.event_summary.records, counts = key => fmtInt(site.counts.find(x=>x.g==="a" && x.f===key).k);
  const signed = x => (x > 0 ? "+" : "") + x.toFixed(1).replace("-", "−");
  const cross=analysis.counts.all, qn=cross["11"]+cross["01"];
  const rates=(metric,cut)=>analysis.length.filter(x=>x.metric===metric && x.cutoff===cut).map(x=>signed(x.pp)).join(" / ");
  const mainScores=analysis.scores.filter(x=>x.group==="all").map(x=>x.same);
  Object.assign(K, {
    overlapN:fmtInt(live.filter(c=>has(c,"has_ciso")&&site.lead[c.l]==="CISO").length),
    justMention:fmtInt(live.filter(c=>has(c,"has_ciso")&&site.lead[c.l]!=="CISO").length),
    justLead:fmtInt(live.filter(c=>!has(c,"has_ciso")&&site.lead[c.l]==="CISO").length),
    beforeN:analysis.event.before.join(" / "),afterN:analysis.event.after.join(" / "),
    evPaired:analysis.event.pair[1],evGain:analysis.event.pair[0],
    both:fmtInt(cross["11"]),bothPct:fmtPct(100*cross["11"]/live.length),
    missingLine:fmtInt(cross["01"]),missingPct:fmtPct(100*cross["01"]/qn),
    sample5:analysis.sample,miss5:analysis.review.miss,amb5:analysis.review.ambiguous,ok5:analysis.review.consistent,pending5:analysis.pending,
    s5range:fmtPct(Math.min(...mainScores))+"–"+fmtPct(Math.max(...mainScores)),
    s5lo:fmtPct(site.unc.has_ciso.S[0]),s5hi:fmtPct(site.unc.has_ciso.L[0]),
    cisoLen:rates("has_ciso",10), exerciseLen:rates("tabletop",10),exerciseLen20:rates("tabletop",20),
    s5paired:site.panel.n.toLocaleString("en-US"),
    latest:fmtInt(live.length),with10k:fmtInt(site.summary.with10k),usable:fmtInt(site.summary.usable),
    largeN:fmtInt(large.n),midN:fmtInt(mid.n),smallN:fmtInt(small.n),fallbackN:site.method.fallback_count,
    tagK:fmtInt(tag.k),tagN:fmtInt(tag.n),tagCompanies:fmtInt(tag.issuers),pairsN:fmtInt(site.thresholds.valid),
    sameN:fmtInt(site.thresholds.gt095),missingN:site.thresholds.missing,
    issuers:records.all.issuers,linked:site.event_summary.linked_first.all.n,spRecords:records.sp500.n,spIssuers:records.sp500.issuers,
    totalM:triplet("maturity_score"),processM:triplet("score_process"),orgM:triplet("score_organization"),transM:triplet("score_transparency"),
    gapLarge:(large.maturity_score-small.maturity_score).toFixed(1),
    pctLead:fmtPct(site.unc.ciso_lead.a[0]),leadN:counts("ciso_lead"),mentionN:counts("has_ciso"),lineN:counts("reports_to_disclosed"),
    quarterN:fmtInt(whole.quarterly_or_more),annualN:fmtInt(whole.annual),periodN:fmtInt(whole.periodic_unspecified),noneN:fmtInt(whole.not_mentioned),
    pctCiso: fmtPct(share(live, c => has(c, "has_ciso"))),
    rules: site.rules ? site.rules.version : "rules v2",
    accRep: fmt2((RF.reports_to_disclosed || {}).value), accLead: fmt2((RF.lead_role || {}).value),
    f1Freq: fmt2((RF.quarterly || {}).f1),
    priorPct: site.summary.prior_incident != null ? fmtPct(site.summary.prior_incident) : "–",
    pctNoLine: fmtPct(share(live, c => site.reports[c.r] === "Unspecified")),
    pctQuarterly: fmtPct(share(live, c => c.q === 0)),
    pctSame: fmtPct(share(yoy, c => c.yoy_gt095)),
    holdings: site.summary.holdings_date, panelN: fmtInt(site.panel.n),
    nist0: fmtPct(site.panel.shares.fw_nist[0]), nist2: fmtPct(site.panel.shares.fw_nist[2]),
    peerMed: `${Math.round(100 * d3.median(live, c => c.ps))}%`,
    matFlag: fmtPct(matX), incidents: String(site.events.length),
    incMat: String(site.events.filter(e => e.mf === "material").length),
    incNot: String(site.events.filter(e => e.mf === "not_material").length),
    incUnd: String(site.events.filter(e => e.mf === "undetermined").length),
    incFin: String(site.events.filter(e => e.ff === "material").length),
    gapSmall:(mid.maturity_score-small.maturity_score).toFixed(1),
  });
  /* ---- depth blocks (2026-12-12): intervals, adjusted gaps, change against rule noise ---- */
  const UNC = site.unc || {}, GAPS = site.gaps || [], CHG = site.change || [], MECH = site.mech || {};
  const nk = k => k === "freq_quarterly" ? "quarterly" : k;
  const dLabel = key => { const k = nk(key), f = F.find(x => x.key === k); return f ? fLabel(f) : t("dl_" + k); };
  const p1 = v => v == null ? "–" : v.toFixed(1);
  const up = CHG.filter(r => r.lo > 0);
  Object.assign(K, {
    gapCiso: p1((GAPS.find(g => g.f === "has_ciso" && g.c === "L") || {}).adj),
    nAll: String(CHG.length), nUp: String(up.length),
    upMin: p1(d3.min(up, r => r.net)), upMax: p1(d3.max(up, r => r.net)),
    fiLo: p1(d3.min(CHG, r => r.fi)), fiHi: p1(d3.max(CHG, r => r.fi)), foLo: p1(d3.min(CHG, r => r.fo)), foHi: p1(d3.max(CHG, r => r.fo)),
    nIdent: fmtInt(MECH.n_ident || 0), lenGrow: MECH.len_grow != null ? MECH.len_grow.toFixed(2) : "–", lenFlat: MECH.len_flat != null ? MECH.len_flat.toFixed(2) : "–",
  });
  function fillCi() {
    document.querySelectorAll("[data-ci]").forEach(el => {
      const a = (UNC[el.dataset.ci] || {}).a; if (!a) { el.textContent = ""; return; }
      const inv = el.dataset.inv === "1", f = v => v == null ? null : p1(inv ? 100 - v : v);
      const [lo, hi] = inv ? [f(a[2]), f(a[1])] : [f(a[1]), f(a[2])];
      el.textContent = a[3] == null ? t("ci_tpl2", { lo, hi })
        : t("ci_tpl", { lo, hi, cl: f(a[3]), clo: inv ? f(a[5]) : f(a[4]), chi: inv ? f(a[4]) : f(a[5]) });
      if(el.dataset.ci==="ciso_lead") {
        const [,lo,hi,cl,clo,chi]=UNC.has_ciso.a.map(p1);
        const extra=document.createElement("span"); extra.className="s4-secondary";
        extra.textContent=t("mention_ci")+" · "+t("ci_tpl",{lo,hi,cl,clo,chi}); el.append(extra);
      }
    });
  }
  fillCi();
  redraws.push(fillCi);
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
    ind.setAttribute("role","group");
    const btns=steps.map((step,i)=>{
      step.id="step-"+step.dataset.step;
      const btn=document.createElement("button");
      btn.type="button";btn.id="choose-"+step.dataset.step;
      btn.setAttribute("aria-controls",step.id);
      btn.addEventListener("click",()=>reportNav.go(step.id,btn,true));
      btn.addEventListener("keydown",e=>{
        const dest={ArrowLeft:(i+steps.length-1)%steps.length,ArrowRight:(i+1)%steps.length,Home:0,End:steps.length-1}[e.key];
        if(dest!=null){e.preventDefault();btns[dest].click();}
      });
      ind.append(btn);return btn;
    });
    stage.querySelector(".ex-head").appendChild(ind);
    const labels=()=>{
      ind.setAttribute("aria-label",t("navSteps"));
      btns.forEach((b,i)=>{b.textContent=t("steps_"+name)[i];b.title=steps[i].querySelector("h3").textContent;});
    };
    labels();redraws.push(labels);
    let current = null, io = null;
    const mark = s => {
      const i = steps.indexOf(s);
      btns.forEach((b, j) => b.setAttribute("aria-pressed", j === i));
    };
    const activate = s => {
      if (s === current) return; current = s;
      steps.forEach(x => x.classList.toggle("on", x === s));
      mark(s);
      handlers[name] && handlers[name](s.dataset.step);
    };

    const jump = s => {
      activate(s);
      if(oneCol.matches)watch();
      const y = shortScreen.matches ? stage.getBoundingClientRect().top-72 :
        oneCol.matches ? s.getBoundingClientRect().top-stage.offsetHeight-document.querySelector("header.top").offsetHeight-18 :
        s.getBoundingClientRect().top+s.offsetHeight/2-innerHeight/2;
      window.scrollBy({top:y,behavior:"instant"});
    };
    steps.forEach(step=>reportNav.register(step.id,()=>jump(step)));
    const watch = () => {
      if (io) {io.takeRecords();io.disconnect();}
      io = null;
      sc.style.removeProperty("--step-h");
      steps.forEach(s => s.style.removeProperty("--text-h"));
      if (shortScreen.matches) return;
      let margin = `-${Math.round(innerHeight*.48)}px 0px -${Math.round(innerHeight*.48)}px 0px`;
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
        // Keep the switch line inside the text even with the header visible.
        // A wrapping title can change the stage height between steps.
        const bottom = 8 + stage.offsetHeight;
        const afterHeader=bottom+document.querySelector("header.top").offsetHeight+60;
        const line = Math.round(Math.min(vh - 2, Math.max(afterHeader, vh - textH - 6)));
        sc.style.setProperty("--step-h", Math.round(Math.max(textH + 24, (vh - bottom) * 0.9)) + "px");
        margin = `-${line}px 0px -${vh - line - 1}px 0px`;
      }
      io = new IntersectionObserver((es,observer) => { if(observer!==io)return;
        const pinned=reportNav.chosen();
        if(pinned && steps.includes(pinned))return;
        es.filter(e=>e.isIntersecting).forEach(e=>activate(e.target)); }, { rootMargin: margin });
      steps.forEach(s => io.observe(s));
    };
    steps[0].classList.add("on");
    mark(steps[0]);
    let timer = 0, vw = window.innerWidth, vh0 = window.innerHeight;
    const again = () => { clearTimeout(timer); timer = setTimeout(watch, 200); };
    // phone address bars change the height by a little on every swipe: only react to real changes
    window.addEventListener("resize", () => { if (window.innerWidth !== vw || Math.abs(window.innerHeight - vh0) > 120) { vw = window.innerWidth; vh0 = window.innerHeight; again(); } });
    steps.forEach(step=>step.addEventListener("restore-reading",()=>{
      clearTimeout(timer);
      jump(step);
    }));
    redraws.push(again);
    setTimeout(watch, 0);
    if (document.fonts) document.fonts.ready.then(again);
  });

  /* =========================================================
     Hero: Exhibit 1, headline shares
     ========================================================= */
  // One metric, four rows and a common denominator definition. Intervals are unadjusted.
  (function overview(){
    const section=document.getElementById("heroChart");
    const table=(head,rows)=>'<table><thead><tr>'+head.map(x=>'<th scope="col">'+x+'</th>').join('')+'</tr></thead><tbody>'+rows.map(row=>'<tr><th scope="row">'+row[0]+'</th>'+row.slice(1).map(x=>'<td>'+x+'</td>').join('')+'</tr>').join('')+'</tbody></table>';
    function draw(){
      const sizes=t("g_size"), all=t("s5all");
      section.innerHTML=["a","L","M","S"].map((key,i)=>{
        const r=site.counts.find(d=>d.f==="has_ciso" && d.g===key);
        const [v,lo,hi]=site.unc.has_ciso[key];
        return '<div class="mrow"><div class="metric"><b>'+[all,...sizes][i]+'</b><span>'+fmtInt(r.k)+' / '+fmtInt(r.n)+'</span><strong>'+fmtPct(v)+'</strong></div>'+
          '<div class="scale" aria-hidden="true"><i style="width:'+v+'%"></i><em style="left:'+lo+'%;width:'+(hi-lo)+'%"></em><b style="left:'+v+'%"></b></div>'+
          '<div class="ci5">'+t("s5ci")+' '+fmtPct(lo)+' – '+fmtPct(hi)+'</div></div>';
      }).join("")+'<div class="scale5" aria-hidden="true"><span>0%</span><span>50%</span><span>100%</span></div>';
      const c=analysis.counts.all, yes=t("s5yes"), no=t("s5no");
      const row=(label,a,b)=>[label,fmtInt(a),fmtInt(b),fmtInt(a+b)];
      document.getElementById("cross5").innerHTML=table([t("s5boss"),t("s5q"),t("s5other"),all],
        [row(yes,c["11"],c["10"]),row(no,c["01"],c["00"]),row(all,c["11"]+c["01"],c["10"]+c["00"])]);
      const weights=analysis.scores;
      document.getElementById("score5").innerHTML=table([t("s5weight"),...t("shortSchemes")],
        [all,...sizes].map((name,j)=>[name,...weights.filter(x=>x.group===["all","Large (top 200)","Mid (201-1000)","Small (1001+)"][j]).map(x=>fmtPct(x.same))]));
      for(const cut of [10,20]){
        const panel=analysis.length.filter(r=>r.cutoff===cut);
        const headings=t("s5strata").map((label,i)=>label+'<br>n = '+fmtInt(panel[i].n));
        document.getElementById("length"+cut).innerHTML=table([t("s5change"),...headings],
          site.change.map(item=>[dLabel(item.f)+(isCaution(item.f)?" · "+t("tier_mark"):""),...panel.filter(x=>x.metric===item.f).map(x=>signed(x.pp))]));
      }
    }
    draw();redraws.push(draw);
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
    let view = "lead";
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
    render("lead", false);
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
    let filt = "all", mode = "share", pinned=-1, active=0;
    const clearBtn=document.getElementById("clearCell");
    const heatBox=document.getElementById("heatReadout");
    const home=heatBox.parentElement;
    function positionReadout(){
      if(phoneNav.matches)svg.node().parentElement.before(heatBox);
      else home.querySelector("details").before(heatBox);
    }
    positionReadout();phoneNav.addEventListener("change",positionReadout);
    const fbox = d3.select("#heatFilter");
    const version="20261212-a897ea0";
    const sectorKeys=["all",...site.sectors.map(s=>s.toLowerCase().replace(/ /g,"-"))];
    const byID=id=>document.getElementById(id);
    const notice=byID("heatNotice"),feedback=byID("heatFeedback");
    let warning="",copyID=0;
    function message(){
      notice.hidden=!warning;
      notice.textContent=warning?t(warning,{version}):"";
    }
    function shareURL(reset=false){
      const col=pinned<0?null:pinned%sectorKeys.length;
      const opts=reset?{hg:null,hm:null,hs:null,hf:null,hp:null,dv:null}:
        {hg:filt,hm:mode,hp:pinned<0?"0":"1",hs:col===null?null:sectorKeys[col],
        hf:pinned<0?null:F[Math.floor(pinned/sectorKeys.length)].key,dv:version};
      const url=reportNav.params({...opts,lang});url.hash="oversight";return url;
    }
    function renderControls(){
      chips();
      d3.selectAll("#heatMode .chip").attr("aria-pressed",function(){return this.dataset.mode===mode});
      message();
    }
    function saveHeat(reset=false){
      ++copyID;feedback.replaceChildren();warning="";message();
      const url=shareURL(reset);
      if(url.href!==location.href)history.pushState({target:"oversight"},"",url);
    }
    function restoreHeat(){
      ++copyID;feedback.replaceChildren();
      const p=new URLSearchParams(location.search);
      const hg=p.get("hg")??"all",hm=p.get("hm")??"share",hp=p.get("hp")??"0";
      filt=filters.some(x=>x.id===hg)?hg:"all";
      mode=hm==="diff"?"diff":"share";
      const r=F.findIndex(x=>x.key===p.get("hf")),ci=sectorKeys.indexOf(p.get("hs"));
      const valid=filt===hg&&mode===hm&&((hp==="0"&&!p.has("hf")&&!p.has("hs"))||(hp==="1"&&r>=0&&ci>=0));
      pinned=valid&&hp==="1"?r*sectorKeys.length+ci:-1;active=Math.max(0,pinned);
      warning=!valid?"heatInvalid":p.has("dv")&&p.get("dv")!==version?"heatStale":"";
      renderControls();draw();
      if(pinned>=0)requestAnimationFrame(revealColumn);
    }
    function revealColumn(){
      if(pinned<0)return;
      const sc=svg.node().parentNode,cell=svg.node().querySelector('[aria-pressed="true"]');
      if(!cell||sc.scrollWidth<=sc.clientWidth)return;
      const a=sc.getBoundingClientRect(),b=cell.getBoundingClientRect();
      if(b.left<a.left||b.right>a.right)sc.scrollLeft+=b.left-a.left-sc.clientWidth/2+b.width/2;
    }
    byID("resetHeat").onclick=()=>{pinned=-1;active=0;filt="all";mode="share";saveHeat(true);renderControls();draw();svg.node().parentNode.scrollLeft=0};
    byID("shareHeat").onclick=async()=>{
      const url=shareURL().href,token=++copyID;
      feedback.replaceChildren();
      try{await navigator.clipboard.writeText(url);if(token===copyID)feedback.textContent=t("heatCopied")}
      catch{
        if(token!==copyID)return;
        const field=document.createElement("input");field.readOnly=true;field.value=url;field.setAttribute("aria-label",t("shareHeat"));
        feedback.append(t("heatManual"),field);field.select();
      }
    };
    window.addEventListener("popstate",restoreHeat);

    function chips() {
      fbox.selectAll("button").data(filters).join("button").attr("class", "chip").attr("type", "button")
        .attr("aria-pressed", f => f.id === filt).text(f => t(f.k))
        .on("click", (e, f) => { if(filt===f.id)return;pinned=-1;active=0;filt = f.id;saveHeat(); fbox.selectAll("button").attr("aria-pressed", d => d.id === filt); draw(); });
    }
    d3.selectAll("#heatMode .chip").on("click", function () { mode = this.dataset.mode; saveHeat(); d3.selectAll("#heatMode .chip").attr("aria-pressed", function () { return this.dataset.mode === mode; }); draw(); });
    const readout = d3.select("#heatValue");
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
      resetReadout();
      const group = t(filters.find(f=>f.id===filt).k);
      const valid = cols.slice(1).filter(c=>c.items.length>=15).length;
      document.querySelector('[data-i18n="ex3_source"]').textContent=t("ex3_source",{group,n:fmtInt(base.length),valid,total:cols.length-1});
      setTitle(document.getElementById("ex3Title"), group+" · "+t(mode === "share" ? "ex3_title" : "ex3_title_diff"));
      const W = svg.node().getBoundingClientRect().width;
      const labW = lang === "zh" ? 206 : 254, top = lang === "zh" ? 80 : 163, cw = (W - labW - 16) / cols.length, ch = 31;
      const H = top + F.length * ch + 4;
      svg.attr("height", H).attr("viewBox", `0 0 ${W} ${H}`);
      const seqStops = [0, 1, 2, 3, 4].map(i => tok(`--heat-${i}`)), divStops = [0, 1, 2, 3, 4].map(i => tok(`--div-${i}`));
      const seq = d3.piecewise(d3.interpolateLab, seqStops), div = d3.piecewise(d3.interpolateLab, divStops);
      const empty = c => c.v == null || c.n < 15;
      const color = c => empty(c) ? "transparent" : mode === "share" ? seq(c.v / 100) : div(Math.max(0, Math.min(1, (c.d + 25) / 50)));
      const textCol = c => {
        if(empty(c))return tok("--muted");
        const {r,g,b}=d3.rgb(color(c));
        const lum=v=>v<11?v/3294.6:Math.pow((v/255+.055)/1.055,2.4);
        const L=.2126*lum(r)+.7152*lum(g)+.0722*lum(b);
        return L<.18?"#ffffff":L<.247?"#000000":"#14213a";
      };
      const short = t("sec_short");

      svg.selectAll("text.colh").data(cols, d => d.id).join("text").attr("class", "colh ax-label")
        .attr("transform", (d, i) => `translate(${labW + i * cw + cw / 2 - 4},${top - 12}) rotate(-57)`)
        .style("fill", d => d.id === -1 ? "var(--ink)" : null).style("font-weight", d => d.id === -1 ? 650 : null)
        .text(d => d.id === -1 ? t("col_all") : (lang==="en"?d.name:short[d.name] || d.name));
      svg.selectAll("text.rowh").data(F).join("text").attr("class", "rowh").attr("x", labW - 14).attr("y", (d, i) => top + i * ch + ch / 2 + 4.5)
        .attr("text-anchor", "end").style("font-size", "13.5px").style("fill", "var(--ink)").text(d => lang==="en" ? fLabel(d).replace("Technology committee oversees","Tech committee oversees") : fLabel(d))
        .call(markTier, d => d.key);
      svg.selectAll("line.sep").data([0]).join("line").attr("class", "sep").attr("x1", labW + cw).attr("x2", labW + cw).attr("y1", top - 4).attr("y2", H)
        .style("stroke", "var(--surface)").style("stroke-width", 5);

      const g = svg.selectAll("g.cells").data([0]).join("g").attr("class", "cells");
      const rect = g.selectAll("rect.cell").data(cells, d => `${d.r}-${d.col.id}`).join("rect").attr("class", "cell")
        .attr("x", d => labW + d.ci * cw + 1).attr("y", d => top + d.r * ch + 1).attr("width", cw - 2).attr("height", ch - 2).attr("rx", 2)
        .style("stroke", d => empty(d) ? "var(--rule)" : "none").style("stroke-dasharray", "2 3");
      rect.style("transition-delay","0ms").style("fill",color);
      g.selectAll("text.cell-txt").data(cells, d => `${d.r}-${d.col.id}`).join("text").attr("class", "cell-txt")
        .attr("x", d => labW + d.ci * cw + cw / 2).attr("y", d => top + d.r * ch + ch / 2 + 4).attr("text-anchor", "middle")
        .style("fill", textCol)
        .text(d => empty(d) ? "–" : mode === "share" ? Math.round(d.v) : (Math.round(d.d)>0?"+":"")+Math.round(d.d));
      const hl = svg.selectAll("rect.cell-hi").data([0]).join("rect").attr("class", "cell-hi").attr("rx", 3).style("opacity", 0);
      const describe=d=>empty(d)?t("ro_few",{n:d.n}):t("ro_compare",{
        pct:fmtPct(d.v),a:fmtInt(Math.round(d.v*d.n/100)),n:fmtInt(d.n),b:fmtInt(Math.round((d.v-d.d)*base.length/100)),
        m:fmtInt(base.length),p:fmtPct(d.v-d.d),gap:signed(d.d)});
      svg.attr("role","group").attr("aria-label",t("toc_oversight"));
      rect.attr("tabindex",(d,i)=>i===active?0:-1).attr("role","button").attr("aria-pressed",(d,i)=>i===pinned)
        .attr("aria-label",d=>(d.col.id<0?t("col_all"):lang==="en"?d.col.name:short[d.col.name]||d.col.name)+" · "+fLabel(d.f)+" · "+describe(d))
        .on("keydown",function(e,d){
          if(e.key==="Escape"){e.preventDefault();clear();return;}
          const delta={ArrowLeft:-1,ArrowRight:1,ArrowUp:-cols.length,ArrowDown:cols.length}[e.key];
          if(e.key==="Enter"||e.key===" "){e.preventDefault();this.dispatchEvent(new Event("click"));return;}
          if(!delta)return;
          e.preventDefault();
          if((delta===1&&d.ci===cols.length-1)||(delta===-1&&d.ci===0))return;
          const target=rect.nodes()[d.r*cols.length+d.ci+delta];
          if(target){clear();target.focus();target.scrollIntoView({block:"nearest",inline:"nearest",behavior:"instant"});}
        }).on("mouseenter focus click",function(e,d){
          const i=d.r*cols.length+d.ci;
          if(e.type==="mouseenter" && pinned!==-1)return;
          if(e.type!=="mouseenter"){
            active=i;rect.attr("tabindex",(_,j)=>j===i?0:-1);
            if(e.type==="click"){
              if(pinned===i){clear();return;}
              pinned=i;saveHeat();this.focus({preventScroll:true});
            }else if(pinned!==-1&&pinned!==i)return;
          }
          display(d);
        });
      function clear(){
        const wasPinned=pinned!==-1;pinned=-1;if(wasPinned)saveHeat();clearBtn.hidden=true;rect.attr("aria-pressed",false);
        hl.style("opacity",0);resetReadout();
      }
      clearBtn.hidden=pinned===-1;
      clearBtn.onclick=()=>{rect.nodes()[active].focus({preventScroll:true});clear();};
      function display(d){
        clearBtn.hidden=pinned===-1;
        rect.attr("aria-pressed",(_,j)=>j===pinned);
        hl.attr("x", labW + d.ci * cw).attr("y", top + d.r * ch).attr("width", cw).attr("height", ch).style("opacity", 1);
        const fname = t(filters.find(f => f.id === filt).k);
        const colName = d.col.id === -1 ? t("col_all") : (lang==="en"?d.col.name:short[d.col.name]||d.col.name);
        readout.html("");
        readout.append("div").attr("class", "r-title").text(`${colName} · ${fLabel(d.f)}`)
          .call(s => { if (isCaution(d.f.key)) s.append("span").attr("class", "tier-tag").attr("title", t("tier_tip")).text(t("tier_caution")); });
        readout.append("div").attr("class","r-val").text(empty(d)?"–":mode==="share"?fmtPct(d.v):signed(d.d)+(lang === "zh"?" 个百分点":" pp"));
        readout.append("div").attr("class","r-sub").text(fname+" · "+describe(d));

      }
      if(pinned>=0)display(cells[pinned]);
      svg.on("mouseleave",()=>{if(pinned===-1&&!svg.node().contains(document.activeElement))clear();});
      heatBox.onkeydown=e=>{if(e.key==="Escape"){rect.nodes()[active].focus({preventScroll:true});clear();}};
      const lg = d3.select("#heatLegend").html("");
      const stops = mode === "share" ? seqStops : divStops;
      lg.append("span").text(mode === "share" ? t("lg_share_lo") : t("lg_diff_lo"));
      lg.append("span").attr("class", "ramp").style("background", `linear-gradient(90deg, ${stops.join(", ")})`);
      lg.append("span").text(mode === "share" ? t("lg_share_hi") : t("lg_diff_hi"));
      lg.append("span").style("margin-left", "auto").text(t("companies_n", { n: fmtInt(base.length) }));
    }
    restoreHeat();
    new ResizeObserver(() => draw()).observe(svg.node().parentNode);
    themeHooks.push(draw);
    redraws.push(()=>{++copyID;feedback.replaceChildren();renderControls();draw();revealColumn()});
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
    const gSlope = svg.append("g"), gNoise = svg.append("g"), gHist = svg.append("g"), gPairs = svg.append("g");
    let view = "slope", overview = false;
    const selector=document.getElementById("panelSet");
    selector.querySelectorAll("button").forEach(b=>b.addEventListener("click",()=>{
      overview=b.dataset.set==="overview";render("slope",false);
    }));
    const yearRows=document.getElementById("yearRows");
    const annualMedia=matchMedia("(max-width:900px)");
    annualMedia.addEventListener("change",()=>render(view,false));
    function mobileRows(v){
      const compact=annualMedia.matches && (v==="slope" || v==="noise");
      yearRows.hidden=!compact;
      svg.node().parentElement.classList.toggle("off6",compact);
      if(!compact)return false;
      const isOverview=v==="slope"&&overview;
      const series=isOverview?F.map(f=>({f:f.key,shares:site.panel.shares[f.key]})):CHG;
      const opened=new Set([...yearRows.querySelectorAll("details[open]")].map(e=>e.dataset.f));
      yearRows.innerHTML='<div class="yrhead"><span>'+t("measure6")+'</span><span>Y1</span><span>Y3</span><span>'+t("delta6")+'</span></div>';
      for(const r of series){
        const [a,b,c]=r.shares, tested=CHG.find(x=>x.f===r.f);
        const el=document.createElement("details");el.dataset.f=r.f;el.open=opened.has(r.f);
        const label=dLabel(r.f)+(isCaution(r.f)?" · "+t("tier_mark"):"");
        let interval=tested?t("yearCI",{lo:signed(tested.lo),hi:signed(tested.hi)}):t("noCI");
        if(v==="noise" && tested)interval+=" · "+t("yearFlip",{rate:tested.fi.toFixed(2)});
        el.innerHTML='<summary><span>'+label+'</span><span>'+fmtPct(a)+'</span><span>'+fmtPct(c)+'</span><b>'+signed(tested?tested.net:c-a)+'</b></summary><p>Y2 '+fmtPct(b)+' · '+interval+'</p>';
        yearRows.appendChild(el);
      }
      return true;
    }
    function drawSlope(W, H, animate) {
      gSlope.selectAll("*").remove();
      const left = 56, right = lang === "zh" ? 230 : 270, top = 16, bottom = 36;
      const ys = site.panel.years;
      const x = d3.scalePoint().domain(ys).range([left, W - right]);
      const y = d3.scaleLinear().domain([0, 100]).range([H - bottom, top]);
      gSlope.append("g").attr("class", "ax").attr("transform", `translate(${left - 16},0)`).call(d3.axisLeft(y).ticks(5).tickFormat(d => d + "%").tickSize(-(W - right - left + 32)))
        .call(g => g.select(".domain").remove()).call(g => g.selectAll(".tick line").style("stroke", "var(--rule-soft)"));
      ys.forEach((yv, i) => gSlope.append("text").attr("class", "ax-label").attr("x", x(yv)).attr("y", H - bottom + 24).attr("text-anchor", "middle").text(t("fy")[i]));
      const lines = overview ? F.map((f,i)=>({f,v:site.panel.shares[f.key],i})) :
        CHG.map((r,i)=>({f:{key:r.f,label:dLabel(r.f)},v:site.panel.tested_shares[r.f],i}));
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
        .text(d => `${d.v[2].toFixed(0)}%  ${dLabel(d.f.key)}`).call(markTier, d => d.f.key);
      gSlope.selectAll("circle").data(lines.flatMap(l => l.v.map((v, i) => ({ v, i, l })))).join("circle").attr("cx", d => x(ys[d.i])).attr("cy", d => y(d.v)).attr("r", 2.6)
        .style("fill", d => top3.has(d.l.f.key) ? "var(--accent)" : "var(--faint)");
    }
    function drawNoise(W, H, animate) {
      gNoise.selectAll("*").remove();
      const rows = CHG.slice().sort((a, b) => b.net - a.net);
      const narrow = false, labW = lang === "zh" ? 150 : 210, top = 44, right = 52, bottom = 6;
      const rowH = Math.max(15, Math.min(34, (H - top - bottom) / rows.length));
      const bandMax = d3.max(CHG, r => r.fi) || 0;
      const lo = Math.min(-2, d3.min(rows, r => r.lo) - 1), hi = Math.max(2, d3.max(rows, r => r.hi) + 1);
      const x = d3.scaleLinear().domain([lo, hi]).range([labW + 8, W - right]);
      gNoise.append("text").attr("class", "ax-label").attr("x", 0).attr("y", 12).text(t("ex5_noise_axis"));
      gNoise.append("rect").attr("x", x(-bandMax)).attr("width", x(bandMax) - x(-bandMax)).attr("y", top - 8).attr("height", rows.length * rowH + 8).style("fill", "var(--rule-soft)");
      gNoise.append("g").attr("class", "ax").attr("transform", `translate(0,${top - 8})`).call(d3.axisTop(x).ticks(5).tickFormat(d3.format("+d"))).call(g => g.select(".domain").remove());
      gNoise.append("line").attr("x1", x(0)).attr("x2", x(0)).attr("y1", top - 8).attr("y2", top + rows.length * rowH).style("stroke", "var(--ink)");
      const g = gNoise.selectAll("g.nr").data(rows).join("g").attr("class", "nr").attr("transform", (d, i) => `translate(0,${top + i * rowH + rowH / 2})`);
      g.append("text").attr("x", 0).attr("y", narrow ? -8 : 4.5).style("font-size", "13px").style("fill", "var(--ink)").style("paint-order", "stroke").style("stroke", "var(--surface)").style("stroke-width", "5px").text(d => dLabel(d.f)).call(markTier, d => nk(d.f));
      const my = narrow ? 8 : 0;
      g.append("line").attr("x1", d => x(d.lo)).attr("x2", d => x(d.hi)).attr("y1", my).attr("y2", my).style("stroke", "var(--primary)").style("stroke-width", 2);
      g.append("circle").attr("cx", d => x(d.net)).attr("cy", my).attr("r", 5).style("stroke", "var(--primary)").style("stroke-width", 1.5)
        .style("fill", d => d.lo > 0 || d.hi < 0 ? "var(--primary)" : "var(--surface)");
      g.append("text").attr("class", "grp-val").attr("x", d => x(d.hi) + 8).attr("y", my + 4.5).text(d => (d.net > 0 ? "+" : d.net < 0 ? "−" : "") + Math.abs(d.net).toFixed(1));
    }
    function drawHist(W, H, animate) {
      gHist.selectAll("*").remove();
      // The displayed decimal may be rounded. Respect the original comparison on the bin boundary.
      const vals = yoy.map(c=>c.yy===.95 && !c.yoy_gt095 ? .95-Number.EPSILON : c.yy);
      const left = 56, right = 16, top = 30, bottom = 44;
      const x = d3.scaleLinear().domain([0, 1]).range([left, W - right]);
      const bins = d3.bin().domain([0,1]).thresholds(d3.range(1,100).map(i=>i/100))(vals);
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
      const above = 100 * site.thresholds.gt095 / site.thresholds.valid;
      gHist.append("text").attr("x", xs - 10).attr("y", top + 8).attr("text-anchor", "end").style("font", "650 15px var(--font-body)").style("fill", "var(--ink)").text(t("hist_above", { p: above.toFixed(1) }));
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
      selector.hidden=v!=="slope";
      selector.querySelectorAll("button").forEach(b=>b.setAttribute("aria-pressed",overview===(b.dataset.set==="overview")));
      setTitle(titleEl,t("ex5_t_"+v,{n:overview?F.length:CHG.length}));
      if(mobileRows(v))return;
      const { width: W, height: H } = svg.node().getBoundingClientRect();
      const map = { slope: [gSlope, drawSlope], noise: [gNoise, drawNoise], hist: [gHist, drawHist], pairs: [gPairs, drawPairs] };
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
     3b. Gaps before and after adjusting for sector (and size)
     ========================================================= */
  (function gapExhibit() {
    const svg = d3.select("#gapChart"), seg = document.getElementById("gapSeg");
    if (!svg.node() || !GAPS.length) return;
    const titleEl = document.getElementById("ex4bTitle");
    let mode = location.hash==="#gapsReg"?"R":"L", expanded=false;
    const more=document.getElementById("gapMore");
    more.onclick=()=>{expanded=!expanded;draw();if(!expanded)document.getElementById("gapSeg").scrollIntoView({block:"center",behavior:"instant"});};
    // Same analysis order and common scale across all three contrasts.
    const priority=["has_ciso","reports_to_disclosed","quarterly","tabletop","fw_nist","board_risk_committee","employee_training","incident_response_plan","board_audit_committee"];
    const order=[...new Set([...priority,...GAPS.map(r=>r.f)])];
    const lo=Math.floor(d3.min(GAPS,r=>Math.min(r.lo,r.raw_lo))/10)*10;
    const hi=Math.ceil((d3.max(GAPS,r=>Math.max(r.hi,r.raw_hi))+1)/10)*10;
    function legend() {
      const adj = t(mode === "R" ? "ex4b_lg_adjR" : "ex4b_lg_adj");
      d3.select("#gapLegend").html(`<span><span class="sw" style="background:var(--surface);box-shadow:inset 0 0 0 1.5px var(--primary)"></span>${t("ex4b_lg_raw")}</span><span><span class="sw" style="background:var(--primary)"></span>${adj}</span>`);
    }
    function segs() {
      seg.innerHTML = ["L", "M", "R"].map(m => `<button type="button" data-m="${m}" aria-pressed="${m === mode}">${t("ex4b_s_" + m)}</button>`).join("");
      seg.querySelectorAll("button").forEach(b=>b.addEventListener("click",()=>{
        mode=b.dataset.m;seg.querySelectorAll("button").forEach(x=>x.setAttribute("aria-pressed",x===b));draw();
      }));
    }
    function draw() {
      titleEl.textContent = t("ex4b_t_" + mode); legend();
      const allRows=order.map(f=>GAPS.find(g=>g.c===mode && g.f===f));
      const rows=expanded?allRows:allRows.slice(0,priority.length);
      more.textContent=t(expanded?"gapLess":"gapMore",{n:expanded?priority.length:allRows.length});
      more.setAttribute("aria-expanded",expanded);
      const focus=rows.find(r=>r.f==="has_ciso");
      const contrast=t("ex4b_s_"+mode).replace(" vs ",lang === "zh"?"减":" minus "),control=t(mode==="R"?"gb_reg":"gb_size");
      const a=mode==="R"?live.filter(c=>!site.regimes[c.g].startsWith("None")).length:mode==="L"?large.n:mid.n;
      const b=mode==="R"?live.length-a:small.n;
      document.querySelector(".gb-text h3").textContent=t("gb_h",{contrast,value:signed(focus.adj)});
      document.querySelector('.gb-text [data-i18n="gb_p"]').textContent=t("gb_p",{a:fmtInt(a),b:fmtInt(b),control,raw:signed(focus.raw),lo:signed(focus.lo),hi:signed(focus.hi)});
      document.querySelector('[data-i18n="ex4b_source"]').textContent=t("ex4b_source",{n:fmtInt(focus.n),control});
      const iv=(v,lo,hi)=>signed(v)+" ["+signed(lo)+", "+signed(hi)+"]";
      const table=document.getElementById("gapValues");
      table.innerHTML=`<thead><tr><th>${contrast}</th><th>${t("ex4b_lg_raw")}</th><th>${t("gb_ci")}</th></tr></thead><tbody>${allRows.map(r=>`<tr><th scope="row">${dLabel(r.f)}</th><td>${iv(r.raw,r.raw_lo,r.raw_hi)}</td><td>${iv(r.adj,r.lo,r.hi)}</td></tr>`).join("")}</tbody>`;
      const W = svg.node().getBoundingClientRect().width || 600;
      const narrow=W<620,rowH=narrow?49:32,top=30,labW=narrow?0:(lang === "zh"?170:226),right=narrow?48:150;
      const H = top + rows.length * rowH + 8;
      svg.attr("height", H).attr("viewBox", `0 0 ${W} ${H}`).selectAll("*").remove();
      const x = d3.scaleLinear().domain([lo, hi]).range([labW + 8, W - right]);
      svg.append("g").attr("class", "ax").attr("transform", `translate(0,${top - 8})`).call(d3.axisTop(x).ticks(6).tickFormat(d3.format("+d"))).call(g => g.select(".domain").remove());
      svg.append("line").attr("x1", x(0)).attr("x2", x(0)).attr("y1", top - 8).attr("y2", H - 4).style("stroke", "var(--ink)");
      const g = svg.selectAll("g.gr").data(rows).join("g").attr("class", "gr").attr("transform", (d, i) => `translate(0,${top + i * rowH + rowH / 2})`);
      g.append("text").attr("x", 0).attr("y", narrow ? -9 : 4.5).style("font-size", "13px").style("fill", "var(--ink)").style("paint-order", "stroke").style("stroke", "var(--surface)").style("stroke-width", "5px").text(d => dLabel(d.f)).call(markTier, d => nk(d.f));
      const my = narrow ? 8 : 0;
      g.append("line").attr("x1", d => x(d.lo)).attr("x2", d => x(d.hi)).attr("y1", my).attr("y2", my).style("stroke", "var(--primary)").style("stroke-width", 2);
      g.append("circle").attr("cx", d => x(d.raw)).attr("cy", my).attr("r", 5).style("fill", "var(--surface)").style("stroke", "var(--primary)").style("stroke-width", 1.5);
      g.append("circle").attr("cx", d => x(d.adj)).attr("cy", my).attr("r", 4).style("fill", "var(--primary)");
      g.append("text").attr("class","grp-val").attr("x",W-2).attr("text-anchor","end").attr("y",my+4.5)
        .style("font-size",narrow?"12px":"12.5px").text(d=>narrow?signed(d.adj):iv(d.adj,d.lo,d.hi));
      g.append("title").text(d=>dLabel(d.f)+" · "+iv(d.adj,d.lo,d.hi)+" pp");
    }
    segs(); draw();
    let rw = 0;
    new ResizeObserver(() => { const w = svg.node().getBoundingClientRect().width; if (Math.abs(w - rw) > 2) { rw = w; draw(); } }).observe(svg.node());
    redraws.push(() => { segs(); draw(); });
  })();

  /* =========================================================
     8b. Recommendation register (data/register.json)
     ========================================================= */
  (function register() {
    const box = document.getElementById("register"); if (!box) return;
    let R = null;
    const iv = b => b.lo != null && b.hi != null ? ` [${b.lo.toFixed(1)}, ${b.hi.toFixed(1)}]` : "";
    const val = b => b.v == null ? "–" : (b.u === "pp" ? `${b.v > 0 ? "+" : ""}${b.v.toFixed(1)} ${t("pointsUnit")}` : b.u === "%" ? `${b.v.toFixed(1)}%` : b.v.toFixed(3)).replace("-", "−") + iv(b);
    function draw() {
      if (!R) return;
      const X = R.text[lang];
      const grp = Object.keys(R.readers).map(k => ({ k, items: R.items.filter(i => i.who === k) })).filter(g => g.items.length);
      const open = new Set([...box.querySelectorAll("details.reg-group[open]")].map(d => d.dataset.k));
      if (!box.dataset.init) { open.add("co"); box.dataset.init = "1"; }
      const NOTES_ZH = {
        R6:"等人数分档会拆开同分公司。同档率受排序影响，不能据此判断治理改善。",
        R9:"特异度为加权估计。n 指 150 份标注申报中的参考阴性数。",
        R11:"分母分别为事件披露前和披露后的 10-K 份数。"
      };
      const notes = lang === "zh" ? NOTES_ZH : {
        R6:"Equal-sized groups split ties. Agreement depends on sort order and cannot establish improvement.",
        R9:"Specificity is weighted. Here n counts reference negatives among 150 labelled filings.",
        R11:"The denominators count 10-K filings before and after the disclosure."
      };
      const evidence=["audit5","step-freq","step-lead","words5","gapsLarge","weights5","gapsReg","checkbox","checkbox","incidents","evPair5"];
      const rowLabel=b=>{
        const rec=b.row_id.split("-")[0];
        if(rec==="R6")return t("rec_r6")+" · "+t("s5schemes")[Number(b.row_id.slice(-2))-17];
        const label=lang === "zh" ? b.zh.replace("指明 CISO","提及 CISO") : b.en.replace("Names a CISO","Mentions a CISO");
        return (["R1","R4","R7","R11"].includes(rec)?t("rec_"+rec.toLowerCase())+" · ":"")+label;
      };
      // Render the complete baseline register in its original row order.
      const extra = {
        "R2-06":(lang === "zh" ? "小型组 · " : "Small companies · ")+t("g_freq").periodic_unspecified,
        "R2-07":(lang === "zh" ? "小型组 · " : "Small companies · ")+t("g_freq").quarterly_or_more
      };
      const rowsFor = i => R.baselines.filter(b=>b.rec_id===i.id).map(b=>{
        const card=i.base.find(c=>c.row_id===b.row_id);
        const flag=Number(b.row_id.slice(-2))-21;
        const label=i.id==="R8" ? (lang === "zh" ? "标签为是 · " : "Flag true · ")+t("xbrl_labels")[flag] : extra[b.row_id];
        return {...card,...b, u:card?.u??"%", v:b.baseline, [lang]:card?.[lang]||label};
      });
      const name=b=>(b.f?dLabel(b.f)+" · ":"")+rowLabel(b);
      const fact=(k,v)=>`<div><dt>${t(k)}</dt><dd>${v}</dd></div>`;
      function sourceRow(b){
        const id=b.row_id,r=b.rec_id,pp=b.u==="pp";
        const sample=r==="R8"?"flagSample":r==="R9"?"negativeSample":r==="R10"?"recordSample":r==="R11"?"eventSample":b.group.startsWith("Small")?"smallSample":"fullSample";
        const method=b.interval==="none"?"noInterval":b.interval.startsWith("issuer")?"byIssuer":"byCompany";
        const model=r==="R7"?"regFE":"sizeFE";
        const num=v=>(pp&&v>0?"+":"")+v.toFixed(b.u?1:3).replace("-","−")+(pp?" "+t("pointsUnit"):b.u);
        const count=b.k==null?"n = "+fmtInt(b.n):fmtInt(b.k)+" / "+fmtInt(b.n);
        const interval=b.lo==null?t(method):num(b.lo)+" – "+num(b.hi)+" · "+t(method);
        return `<section class="proof" id="evidence-${id}" tabindex="-1" aria-labelledby="metric-${id}">
          <p class="label">${id} · ${t("sourceRow")}${r==="R10"||r==="R11"?" · "+X.obs:""}</p>
          <h5 id="metric-${id}">${name(b)}</h5>
          <p class="proofValue">${num(b.v)} <span>· ${count}</span></p>
          <dl>${fact("evSample",t(sample))}${pp?fact("evModel",t(model)):""}${fact("evInterval",interval)}
          ${fact("evSource",b.source+" · "+id+"<br><code>"+b.metric+"</code>")}</dl>
          <a class="proofBack" href="#base-${id}">↑ ${t("evBack")} ${id}</a>
          ${id==="R1-02"?'<a href="#audit5">'+t("crossLink")+' →</a>':""}
          ${pp?'<a href="#'+(r==="R7"?"gapsReg":"gapsLarge")+'">'+t("evCompare")+' →</a>':""}
        </section>`;
      }
      function baseline(b){
        return `<a id="base-${b.row_id}" href="#evidence-${b.row_id}" class="rb evidenceLink"><span class="rl"><small>${b.row_id}</small> · ${name(b)}</span> <span class="rv">${val(b)} · n=${fmtInt(b.n)} ↘</span></a>${sourceRow(b)}`;
      }
      const item = i => `<article class="reg-item"><div class="ract"><p class="rmeta"><span class="rid">${i.id}</span><span class="rp p${i.p}">${i.p === 3 ? X.obs : "P" + i.p}</span></p><p class="act">${t(i.id+"_act")}</p></div>`
        + `<div class="rbody"><p class="rk"><b>${t("rec_check")}</b>${t(i.id+"_check")}</p><p class="rk"><b>${t("rec_limit")}</b>${t(i.id+"_limit")}</p>`
        + (i.base.length ? `<div class="rbase"><span class="rbh">${lang === "zh" ? "基线 · 方括号内为 95% 区间" : "Baseline · 95% intervals in brackets"}</span>${rowsFor(i).map(baseline).join("")}</div>` : "")
        + '<a class="rec5link" id="rec-'+i.id+'" href="#'+evidence[Number(i.id.slice(1))-1]+'">'+i.id+" · "+t("rec_link")+' ↑</a>'
        + (notes[i.id] ? `<p class="rk">${notes[i.id]}</p>` : "")
        + `</div></article>`;
      box.innerHTML = `<div class="reg-head"><div><p class="label">${t("reg_k")}</p><h3>${t("rec_title")}</h3></div><div><p class="reg-lede">${t("rec_intro")}</p><p>${t("rec_prior")}</p><p>${t("rec_last")}</p></div></div>`
        + grp.map(g => `<details class="reg-group" data-k="${g.k}"${open.has(g.k) ? " open" : ""}><summary><div class="rg-who"><p class="label">${t("reg_for")}</p><h4>${R.readers[g.k][lang]}</h4>`
          + `<p class="rg-n">${t(g.k === "ev" ? "reg_n_obs" : "reg_n", { n: g.items.length })}</p></div><p class="rg-sum">${t("reg_sum_" + g.k)}</p><span class="rg-chev" aria-hidden="true"></span></summary>`
          + `<div class="reg-list">${g.items.map(item).join("")}</div></details>`).join("");
    }
    loadAsset("data/register.json").then(r => r.ok ? r.json() : null).then(j => { R = j; draw(); if(/^#(base-|rec-|evidence-)/.test(location.hash)) requestAnimationFrame(()=>reportNav.restore()); }).catch(() => {});
    redraws.push(draw);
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
      const data=site.xbrl.map((d,i)=>({...d,label:(t("xbrl_labels")||[])[i]||d.flag,alert:d.flag.startsWith("Risks materially")}));
      document.getElementById("xContext").textContent=(lang === "zh"?"另项背景 · 最新可用文本中提及过往事件 ":"Separate context · Prior incidents mentioned in latest usable texts ")+K.priorPct+" (n="+K.latest+")";
      // the materiality flag's text proxy (prior incident mentioned) is a lower bound: high precision, low recall
      const lower = d => d.alert && site.rules;
      const W = svg.node().getBoundingClientRect().width;
      const top = 26, rowH = 70, H = top + data.length * rowH + (data.some(lower) ? 16 : 0);
      svg.attr("height", H).attr("viewBox", `0 0 ${W} ${H}`).selectAll("*").remove();
      const x = d3.scaleLinear().domain([0, 100]).range([0, W - 70]);
      svg.append("g").attr("class", "ax").attr("transform", `translate(0,${top - 8})`).call(d3.axisTop(x).ticks(5).tickFormat(d => d + "%")).call(g => g.select(".domain").remove());
      const g = svg.selectAll("g.xr").data(data).join("g").attr("class", "xr").attr("transform", (d, i) => `translate(0,${top + i * rowH + 18})`);
      g.append("text").attr("x",0).attr("y",0).style("font","600 13.5px var(--font-body)").style("fill","var(--ink)").text(d=>d.label);
      g.append("text").attr("x",W-2).attr("y",0).attr("text-anchor","end").style("font-size","12.5px").style("fill","var(--muted)").text(d=>"n = "+fmtInt(d.n));


      [["xbrl","var(--faint)",10],["text","var(--primary)",25]].forEach(([k,col,yy])=>{
        const bars=k==="text"?g.filter(d=>!d.alert):g;
        bars.append("rect").attr("x", 0).attr("y", yy).attr("height", 10).attr("rx", 1).style("fill", "var(--rule-soft)").attr("width", x(100));
        const r = bars.append("rect").attr("x", 0).attr("y", yy).attr("height", 10).attr("rx", 1).style("fill", d => d.alert && k === "xbrl" ? "var(--accent)" : col);
        if (animate && !reduce) r.attr("width", 0).transition().duration(800).delay((d, i) => i * 80 + (k === "text" ? 100 : 0)).ease(d3.easeCubicOut).attr("width", d => x(d[k]));
        else r.attr("width", d => x(d[k]));
        bars.append("text").attr("class", "grp-val").attr("x", x(100) + 10).attr("y", yy + 9.5).style("fill", "var(--ink)").style("font-weight", k === "text" ? 600 : 400)
          .text(d => d[k] == null ? "" : (k === "text" && lower(d) ? "≥" : "") + fmtPct(d[k]));
      });
      g.filter(d=>d.text==null&&!d.alert).append("text").attr("x",8).attr("y",34).style("font-size","12px").style("fill","var(--muted)").text(t("xbrl_na"));
      g.filter(lower).append("text").attr("y",36).style("font-size","12px").style("fill","var(--muted)").text(d=>fmtInt(d.k)+" / "+fmtInt(d.n)+" · 95% "+fmtPct(d.lo)+" – "+fmtPct(d.hi));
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
    const recordName=e=>e.case_id==="COR"?t("firstCOR"):e.case_id==="COR-2"?t("secondCOR"):e.case_id;
    const widthOf=e=>Math.max(36,18+[...recordName(e)].reduce((n,c)=>n+(c.charCodeAt(0)>255?14:9),0));
    const MAT = [["material", "var(--alert)"], ["undetermined", "var(--accent)"], ["not_material", "var(--cat-1)"], ["none", "var(--faint)"]];
    const matCol = Object.fromEntries(MAT);
    function side() {
      const rows = t("inc_rows"), vals = [ev.length, ev.filter(e => e.p).length, ev.filter(e => e.mf === "material").length, ev.filter(e => e.ff === "material").length, ev.filter(e => e.e).length];
      d3.select("#incLedger").selectAll("div").data(rows.map((r, i) => [r, vals[i]])).join("div").html(d => `<dt>${d[0]}</dt><dd>${d[1]}</dd>`);
      d3.select("#incLegend").html(MAT.map(m => `<span><span class="sw" style="background:${m[1]}"></span>${t("mat")[m[0]]}</span>`).join("")
        + `<span>${t("goCase")}</span>`);
    }
    function draw(animate) {
      const W = svg.node().getBoundingClientRect().width;
      const x = d3.scaleTime().domain([new Date(2023, 11, 1), new Date(2026, 11, 1)]).range([16, W - 52]);
      const lanes = [];
      ev.slice().sort((a, b) => a.date - b.date).forEach(e => { const cx = x(e.date); let r = lanes.findIndex(end => cx - 16 > end); if (r < 0) { r = lanes.length; lanes.push(0); } lanes[r] = cx + widthOf(e); });
      const H = 36 + 22 + lanes.length * 42 + 12;
      svg.attr("height", H).attr("viewBox", `0 0 ${W} ${H}`).selectAll("*").remove();
      const base = H - 36;
      const loc = lang === "zh" ? (d => d.getMonth() === 0 ? `${d.getFullYear()}` : `${d.getMonth() + 1}月`) : (d => d.getMonth() === 0 ? d3.timeFormat("%Y")(d) : d3.timeFormat("%b")(d));
      svg.append("g").attr("class", "ax").attr("transform", `translate(0,${base})`).call(d3.axisBottom(x).ticks(d3.timeMonth.every(3)).tickFormat(loc))
        .call(g => g.select(".domain").style("stroke", "var(--ink)"));
      const ends = [], pts = [];
      ev.slice().sort((a, b) => a.date - b.date).forEach(e => {
        const cx = x(e.date), w = widthOf(e);
        let r = ends.findIndex(end => cx - 16 > end);
        if (r < 0) { r = ends.length; ends.push(0); }
        ends[r] = cx + w;
        pts.push({ e, cx, cy: base - 24 - r * 42 });
      });
      const g = svg.selectAll("g.ev").data(pts).join("g").attr("class", "ev").attr("transform", d => `translate(${d.cx},${d.cy})`);
      svg.insert("g","g.ev").selectAll("line").data(pts).join("line")
        .attr("x1",d=>d.cx).attr("x2",d=>d.cx).attr("y1",d=>d.cy).attr("y2",base)
        .style("stroke","var(--rule)").style("pointer-events","none");

      g.append("rect").attr("class","hit").attr("x",-14).attr("y",-20).attr("width",d=>widthOf(d.e)+14).attr("height",40).attr("rx",4).attr("fill","var(--surface)");
      const c = g.append("circle").style("fill", d => matCol[d.e.mf] || "var(--faint)").style("stroke", d => d.e.e ? "var(--ink)" : "none").style("stroke-width", 1.6);
      if (animate && !reduce) c.attr("r", 0).transition().duration(500).delay((d, i) => i * 35).ease(d3.easeCubicOut).attr("r", 7);
      else c.attr("r", 7);
      g.append("text").attr("x", 11).attr("y", 4.5).style("font", "600 13px var(--font-body)").style("fill", "var(--ink)").text(d => recordName(d.e));
      g.append("title").text(d => `${recordName(d.e)} · ${coName(d.e.t, d.e.n)} · ${d.e.d} · ${d.e.s}${d.e.e ? " · " + t("near_earn") : ""}`);
      // every incident opens its case page
      g.classed("go",true).attr("id",d=>"event-"+d.e.case_id).attr("role","link")
        .attr("aria-label",d=>[recordName(d.e),d.e.d,t("mat")[d.e.mf]].join(" · "))
        .on("click",(ev,d)=>caseModule.fromPoint(d.e.case_id))
        .on("keydown",(ev,d)=>{if(ev.key==="Enter"||ev.key===" "){ev.preventDefault();caseModule.fromPoint(d.e.case_id);}});
      refreshFilter();
    }
    function refreshFilter(){
      svg.selectAll("g.ev")
        .classed("out6",d=>!caseModule.includes(d.e.case_id))
        .attr("aria-hidden",d=>!caseModule.includes(d.e.case_id))
        .attr("tabindex",d=>caseModule.includes(d.e.case_id)?0:-1);
    }
    document.addEventListener("filter-cases",refreshFilter);
    caseModule.setSite(site);
    caseModule.start();
    side();
    draw(false);
    let timeWidth=svg.node().parentNode.clientWidth;
    new ResizeObserver(()=>{const w=svg.node().parentNode.clientWidth;if(w!==timeWidth){timeWidth=w;draw(false);}}).observe(svg.node().parentNode);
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
    // Match aliases by stable issuer identity. Never commit text until a candidate is chosen.
    const aliases=new Map(Object.entries(T.zh.companyAliases));
    const codeIndex=new Map(pool.map(c=>[c.t.toUpperCase(),c]));
    function search(value){
      const q=value.trim().toLowerCase();
      if(!q)return [];
      const groups=[[],[],[],[]];
      for(const c of pool){
        const code=c.t.toLowerCase(), names=aliases.get(c.cik)||[];
        if(code===q||names.includes(q))groups[0].push(c);
        else if(code.startsWith(q))groups[1].push(c);
        else if(names.some(n=>n.startsWith(q)))groups[2].push(c);
        else if(c.n.toLowerCase().includes(q))groups[3].push(c);
      }
      return groups.flat().slice(0,8);
    }
    const el=id=>document.getElementById(id);
    const peerMode=el("peerMode"),status=el("searchStatus"),copy=el("copyPeer"),box=el("copyStatus");
    const restore=el("restoreCompany"),extraBox=el("extraPeer"),chart=el("benchChart").closest("figure");
    const query=()=>new URLSearchParams(location.search);
    const peerValue=()=>query().get("peer")==="sector"?"sector":"auto";
    let draft=false,copyRevision=0,expanded=false;
    function clearCopy(){copyRevision++;box.replaceChildren()}
    function closeList(){
      sug.hidden=true; input.setAttribute("aria-expanded","false");
      input.removeAttribute("aria-activedescendant");sel=-1;
    }
    function feedback(){
      const q=input.value.trim();
      restore.hidden=!draft||!current;
      restore.textContent=current?t("restore25",{tk:current.t}):"";
      const still=current?t("still25",{tk:current.t}):t("empty25");
      status.textContent=draft?(q&&!list.length?t("miss25",{q:q.slice(0,64)})+" ":"")+still:
        current?"":t("invalid25");
    }
    function resetDraft(){
      draft=false;list=[];closeList();input.value=current?current.t+" · "+current.n:"";feedback();
    }
    restore.onclick=()=>{resetDraft();input.focus();input.select()};
    function showSug(){
      draft=true;clearCopy();closeList();sug.replaceChildren();
      list=search(input.value);feedback();
      if(!list.length)return;
      list.forEach((c,i)=>{
        const b=document.createElement("button");b.type="button";b.id="sg-"+i;b.tabIndex=-1;
        b.setAttribute("role","option");b.setAttribute("aria-selected","false");
        b.innerHTML='<span class="tk"></span><span></span>';
        b.children[0].textContent=c.t;b.children[1].textContent=c.n;
        b.addEventListener("mousedown",e=>e.preventDefault());b.onclick=()=>choose(c);sug.appendChild(b);
      });
      sug.hidden=false;input.setAttribute("aria-expanded","true");
    }
    input.addEventListener("input",e=>{if(!e.isComposing)showSug()});
    input.addEventListener("compositionend",showSug);
    input.addEventListener("focus",()=>{if(draft)showSug();else input.select()});
    input.addEventListener("keydown",e=>{
      if(e.isComposing)return;
      if(e.key==="Escape"){e.preventDefault();resetDraft();input.select();return}
      if(sug.hidden)return;
      if(e.key==="ArrowDown"||e.key==="ArrowUp"){
        e.preventDefault();sel=sel<0?(e.key==="ArrowDown"?0:list.length-1):(sel+(e.key==="ArrowDown"?1:-1)+list.length)%list.length;
        [...sug.children].forEach((b,i)=>{b.classList.toggle("sel",i===sel);b.setAttribute("aria-selected",sel===i);});
        input.setAttribute("aria-activedescendant","sg-"+sel);
        sug.children[sel].scrollIntoView({block:"nearest",behavior:"instant"});
      }else if(e.key==="Enter"){e.preventDefault();choose(list[Math.max(0,sel)])}
    });
    input.addEventListener("blur",()=>setTimeout(()=>{if(document.activeElement!==input)closeList()},150));
    function choose(c,keepDraft=false){
      if(!c)return;
      const url=reportNav.params({co:c.t,peer:peerMode.value,lang});url.hash="benchmark";
      if(url.href!==location.href){
        try{history.pushState({target:"benchmark"},"",url)}
        catch{location.hash="benchmark"}
      }
      expanded=false;pick(c,keepDraft);
    }
    peerMode.addEventListener("change",()=>choose(current,draft));
    copy.onclick=async()=>{
      if(!current)return;
      const url=reportNav.params({co:current.t,peer:peerMode.value,lang});url.hash="benchmark";
      clearCopy();const rev=copyRevision;
      try{
        await navigator.clipboard.writeText(url.href);
        if(rev===copyRevision)box.textContent=t("copied6")+" · "+current.t;
      }catch{
        if(rev!==copyRevision)return;
        const field=document.createElement("input");field.readOnly=true;field.value=url.href;
        field.setAttribute("aria-label",copy.textContent);
        box.append(document.createTextNode(t("manual25",{tk:current.t})),field);field.select();
      }
    };
    const svg = d3.select("#benchChart");
    const secName = i => lang === "zh" ? (t("sec_short")[site.sectors[i]] || site.sectors[i]) : site.sectors[i];
    function peersOf(c) {
      const sep = lang === "zh" ? "，" : ", ";
      let p = live.filter(o => o.s === c.s && o.z === c.z && o !== c), basis = `${secName(c.s)}${sep}${t("peer_size")[c.z] || t("all_sizes")}`;
      const fallback=p.length<10 && peerMode.value==="auto";
      if (p.length < 10 || peerMode.value==="sector") { p = live.filter(o => o.s === c.s && o !== c); basis = `${secName(c.s)}${sep}${t("all_sizes")}`; }
      return {p,basis,fallback};
    }
    let current = null;
    const oneWindow = window.matchMedia("(min-width: 901px) and (min-height: 600px)");
    // On GitHub Pages (or with ?tvtest for a local check) the card loads TradingView's free mini-chart widget.
    // The claude.ai published page blocks outside scripts, so there the card keeps the static note.
    const LIVE_QUOTE = /\.github\.io$/i.test(location.hostname) || new URLSearchParams(location.search).has("tvtest");
    // Ticker -> TradingView exchange prefix (from the IWV holdings file). Without the prefix TradingView's
    // symbol pages return 404, so a company missing here gets no TradingView link.
    let EXCH = null;
    const exchanges = () => EXCH || (EXCH = loadAsset("data/exchanges.json").then(r => r.ok ? r.json() : {}).catch(() => ({})));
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
    function comparison(c,p){
      const data=F.map((f,i)=>({f,i,yes:has(c,f.key),peer:share(p,o=>has(o,f.key))}));
      const missing=data.filter(d=>!d.yes&&d.peer>=50).sort((a,b)=>b.peer-a.peer||a.i-b.i);
      return {data,missing};
    }
    let metrics=null;
    function pick(c,keepDraft=false) {
      current=c;clearCopy();closeList();
      peerMode.disabled=copy.disabled=!c;
      chart.hidden=extraBox.hidden=!c;el("profile").hidden=!c;el("peerEmpty").hidden=!!c;
      copy.textContent=c?t("link25",{tk:c.t}):t("copyPeer");
      if(!keepDraft)resetDraft();else feedback();
      if(!c){
        metrics=null;el("profile").replaceChildren();titleEl.textContent="";svg.selectAll("*").remove();
        extraBox.open=false;el("quote").replaceChildren();el("percentile").replaceChildren();return;
      }
      const { p, basis, fallback } = peersOf(c);
      metrics=comparison(c,p);
      const pm = d3.median(p, o => o.m), rank = 100 * p.filter(o => o.m < c.m).length / p.length;
      setTitle(titleEl, t("ex8_t", { t: c.t, n: fmtInt(p.length) }));
      const prof = d3.select("#profile").html("");
      prof.append("div").attr("class","view-name").text(t("view25")+" · "+c.t);
      prof.append("h3").text(c.n);
      const tags = prof.append("div").attr("class", "tags");
      const dateLine=(lang === "zh"?"期末 ":"Period end ")+c.report_date+(lang === "zh"?" · 申报 ":" · Filed ")+c.filing_date;
      [c.t, secName(c.s), lang === "en" ? site.subs[c.u] : null, c.p ? (lang === "zh" ? "标普 500" : "S&P 500") : null, dateLine, c.fallback?(lang === "zh"?"回退至 ":"Fallback ")+c.y:null].filter(Boolean)
        .forEach(x => tags.append("span").attr("class", "tag").text(x));
      if(c.url)prof.append("a").attr("class","secLink6").attr("href",c.url).attr("target","_blank").attr("rel","noopener").text(t("edgar"));
      if(c.review==="pending_review"){
        const note=prof.append("p").attr("class","review7");
        note.append("strong").text(t("review7")+" ");
        note.append("span").text(t(c.accession==="0001140859-26-000044"?"cor7":"pending7"));
      }
      const {missing}=metrics;
      const diff=prof.append("div").attr("class","diff6");
      const head=diff.append("div").attr("class","check-head");
      head.append("b").text(t("checks25",{n:missing.length}));
      const more=head.append("button").attr("type","button").attr("id","moreChecks")
        .attr("aria-controls","checkList").property("hidden",missing.length<=3);
      diff.append("p").text(t("compare6",{n:fmtInt(p.length)}));
      if(fallback)diff.append("p").attr("class","expandedBasis").text(t("fall6"));
      const items=diff.append("ul").attr("id","checkList").selectAll("li").data(missing).join("li")
        .attr("data-key",d=>d.f.key);
      items.append("span").text(d=>fLabel(d.f));
      items.append("strong").text(d=>fmtPct(d.peer));
      function fold(){
        items.property("hidden",(_,i)=>i>=3&&!expanded);
        more.attr("aria-expanded",String(expanded)).text(t(expanded?"less25":"more25",{n:missing.length}));
      }
      more.on("click",()=>{expanded=!expanded;fold()});fold();
      if(!missing.length)diff.append("p").text(t("noDiff6"));
      const sr=d3.select("#percentile").html("").attr("class","score-row");
      sr.append("div").html('<div class="label">'+t("gov_score")+'</div><div class="val">'+c.m.toFixed(0)+'</div>');
      sr.append("div").attr("class","vs").html(t("peer_med",{v:pm.toFixed(0)})+"<br>"+t("higher_than",{r:rank.toFixed(0),n:fmtInt(p.length)}));
      const kv = prof.append("dl").attr("class", "kv");
      const L = t("kv"), lead = site.lead[c.l], rep = site.reports[c.r];
      const rows = [[L[0], basis], [L[1], c.review==="joint_no_single_superior" ? (lang === "zh"?"共同牵头":"Joint leads") : lead === "Other/Unspecified" ? t("not_stated") : (t("g_lead")[lead] || lead)],
        [L[2], c.review==="joint_no_single_superior" ? (lang === "zh"?"分属不同上级":"Different supervisors") : rep === "Unspecified" ? t("not_stated") : ((lang === "zh" && T.zh.rep_raw[rep]) || rep)],
        [L[3], t("g_freq")[site.freq[c.q]]],
        [L[4], fmtInt(c.w)], [L[5], c.yy == null ? t("no_prior") : t("similar_p", { p: (100 * c.yy).toFixed(2) })],
        [L[6], c.xt ? `${c.xt} (${t("similar_p", { p: (100 * c.xs).toFixed(0) })})` : "–"], [L[7], c.i ? String(c.i) : t("none")]];
      rows.forEach(([k, v]) => { const d = kv.append("div").attr("class", "pair"); d.append("dt").text(k); d.append("dd").text(v); });
      const extra=document.getElementById("extraPeer");
      extra.ontoggle=()=>{if(extra.open&&current)renderQuote(current);};
      if(extra.open)renderQuote(c);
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
      const labW = lang === "zh" ? 200 : 242, x = d3.scaleLinear().domain([0, 100]).range([labW + 40, W - 60]);
      svg.selectAll("g.hdr").data([0]).join(en => { const g = en.append("g").attr("class", "hdr"); g.append("text"); g.append("g").attr("class", "ax"); return g; })
        .call(g => g.select(".ax").attr("transform", `translate(0,${top - 14})`).call(d3.axisTop(x).ticks(5).tickFormat(d => d + "%")).call(a => a.select(".domain").remove()))
        .call(g => g.select("text").attr("x", 0).attr("y", 12).style("font", "600 12.5px var(--font-body)").style("fill", "var(--muted)").text(t("bench_hdr")));
      const {data,missing}=metrics;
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
      const gapKeys=new Set(missing.map(d=>d.f.key));
      rowsG.attr("data-key",d=>d.f.key).attr("data-check",d=>String(gapKeys.has(d.f.key)));
      rowsG.select(".fl").each(function (d) { if (gapKeys.has(d.f.key)) d3.select(this).append("tspan").attr("dx", 6).style("fill", "var(--accent)").text("▲").append("title").text(t("bench_gap_tip")); });
      rowsG.select(".mark").attr("r", tight ? 5 : 6.5).attr("cx", labW + 14).attr("cy", 0).style("fill", d => d.yes ? "var(--primary)" : "var(--surface)").style("stroke", d => d.yes ? "var(--primary)" : "var(--faint)").style("stroke-width", 1.5);
      rowsG.select(".track").attr("x", x(0)).attr("y", -4).attr("width", x(100) - x(0));
      rowsG.select(".bar").attr("x", x(0)).attr("y", -4).style("fill", d => d.yes ? "var(--primary)" : "var(--faint)").style("opacity", d => d.yes ? .9 : .55)
        .transition(tr).attr("width", d => x(d.peer) - x(0));
      const wil = (pr, n) => { const q = pr / 100, z = 1.96, dn = 1 + z * z / n, ce = (q + z * z / (2 * n)) / dn, h = z * Math.sqrt(q * (1 - q) / n + z * z / (4 * n * n)) / dn; return [Math.max(0, ce - h) * 100, Math.min(1, ce + h) * 100]; };
      rowsG.select(".pv").attr("x", W - 52).attr("y", 4.5).text(d => fmtPct(d.peer, 0)).each(function (d) {
        d3.select(this).select("title").remove();
        if (p.length) { const [a, b] = wil(d.peer, p.length); d3.select(this).append("title").text(t("bench_pv_tip", { p: d.peer.toFixed(0), lo: a.toFixed(0), hi: b.toFixed(0), n: p.length })); }
      });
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
    function restoreCompany(){
      const tk=(query().get("co")??"MSFT").trim().toUpperCase();
      peerMode.value=peerValue();expanded=false;pick(codeIndex.get(tk)||null);
    }
    restoreCompany();
    window.addEventListener("popstate",restoreCompany);
    new ResizeObserver(()=>{if(current)drawBars(current,peersOf(current).p)}).observe(svg.node().parentNode);
    redraws.push(()=>{titleEl.textContent="";pick(current,draft)});
    oneWindow.addEventListener("change",()=>{if(current)drawBars(current,peersOf(current).p)});
  })();
}
