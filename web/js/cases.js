/* Case library and case detail pages (caseModule): cards, hover panel, scrollbar, routing, charts C1-C4. */
"use strict";
/* =========================================================
   Case library + case detail view
   Cards in section 6 open #case/<TICKER>; the card zooms into a full-screen
   layer (View Transitions API, FLIP fallback). Own copy table: CT.
   ========================================================= */
const caseModule = ((mt) => {
/* Shared interface text for the case library and the case pages. Case-specific copy lives in data/cases/<TICKER>.json
   as {en, zh} pairs, so one template serves every incident. */
const CT = {
en: {
  back: "← Back to records", prev: "‹ Previous", next: "Next ›", pos: "Case {i} / {n}",
  cases_k: "Case library", cases_h: "Read the filings behind each record",
  cases_p: "Each card represents one filing record. The materiality filter uses the first Item 1.05 in that record. SEC filings provide company statements. News and prices provide separate context.",
  cases_hint: "{n} {n|record|records} shown · drag the cards or use the arrows to browse",
  bar_label: "Scroll the case cards",
  f_all: "All", f_deep: "In-depth", deep_badge: "In-depth", read: "Open the case →", filings: "{n} {n|filing|filings}",
  pp_fin: "Financial effect", pp_ran_inf: "* Inferred from the description; the company does not use the word “ransomware”.", pp_ops_scope: "* Operations disrupted: only the Dropbox Sign business; the filings say operations outside it were not affected.",
  pp_sector: "Sector", pp_date: "First filed", pp_mat: "Materiality", pp_filings: "Filings", pp_risk: "Risk type", pp_none: "None stated", pp_earn: "Timing",
  tag_ops: "Operations disrupted", tag_exf: "Data taken", tag_ran: "Ransomware", tag_near: "Near earnings",
  tab_timeline: "Timeline", tab_cost: "Reported cost", tab_price: "Share price", tab_matrix: "Item 1C change",
  exn: "Exhibit C{n}", k_timeline: "Disclosure timeline", k_cost: "Reported cost", k_price: "Share price around the disclosures", k_matrix: "Item 1C before and after",
  px_lg_sec: "Incident filing (SEC)", px_lg_earn: "Earnings release", px_lg_ev: "Company event", px_lg_conf: "Concurrent news, not the incident",
  px_hint: "Hover a numbered marker for the event and its source; click to open the source.",
  px_none: "Daily price series not loaded in this version. The markers show the dated events; the price lines (rebased to 100) appear once the series is added.",
  px_win: "{a} – {b}", px_base: "= 100 on {d}", px_src: "Prices: {src}, daily adjusted close, rebased; retrieved {asof}.",
  lane0: "8-K filings", lane1: "Periodic reports", lane2: "Materiality wording",
  day0: "Day 0 · {d}", day0_filed: "First 8-K · {d}",
  tl_hint: "Hover a marker to read what the filing said; click to open it on SEC.gov.",
  lg_yes: "Mentioned", lg_no: "Not mentioned", lg_chg: "Changed from prior year",
  words: "Words", filed: "filed {d}", fy: "FY{y}",
  ex_timeline_src: "Source: SEC EDGAR, {name}: 8-K filings about the incident and later 10-Q and 10-K reports. Each marker links to the filing.",
  ex_matrix_src: "Source: Item 1C of each annual report on 10-K. Rows are rule-coded by this project’s pipeline (accuracy still being validated); † = read from the text by hand.",
  m_lead: "Security lead named", m_rep: "Lead reports to", m_ciso: "Names a CISO", m_comm: "Board committee named", m_q: "Board briefed quarterly or more",
  m_nist: "Cites NIST", m_assess: "Outside assessors", m_pen: "Penetration testing", m_table: "Tabletop exercises", m_irp: "Incident response plan",
  m_vendor: "Third-party risk programme", m_train: "Employee training", m_ins: "Cyber insurance", m_prior: "Mentions a past incident", m_nomat: "“No material effect” sentence",
  v_none: "–", v_board: "Board", v_unspec: "Not stated", v_itvp: "IT VP/Dir.", v_secvp: "Sec. VP/Dir.", v_oexec: "Other exec.", v_legal: "Legal",
  rh_src: "Sources", rh_notes: "Notes", fn: "source",
  notes_p: "Descriptive only. Where shown, news and market data provide context. Automated classifications remain provisional.",
  foot: "Company disclosures from SEC EDGAR · {name} (CIK {cik}). Supplementary sources are identified separately.",
},
zh: {
  back: "← 返回记录", prev: "‹ 上一个", next: "下一个 ›", pos: "案例 {i} / {n}",
  cases_k: "案例库", cases_h: "查阅每条记录背后的申报",
  cases_p: "每张卡片对应一条披露记录，按该记录首份 Item 1.05 的重大性判断筛选。公司陈述取自 SEC 申报，新闻和行情另作背景。",
  cases_hint: "共 {n} 条记录 · 拖动卡片或点击箭头浏览",
  bar_label: "滚动案例卡片",
  f_all: "全部", f_deep: "深度案例", deep_badge: "深度", read: "查看案例 →", filings: "{n} 份申报",
  pp_fin: "财务影响", pp_ran_inf: "* 依据描述推断，公司未使用 ransomware 一词。", pp_ops_scope: "* 运营中断：仅限 Dropbox Sign 业务；申报称其他业务的运营未受影响。",
  pp_sector: "行业", pp_date: "首次披露", pp_mat: "重大性", pp_filings: "申报份数", pp_risk: "风险类型", pp_none: "未说明", pp_earn: "披露时点",
  tag_ops: "运营中断", tag_exf: "数据被窃取", tag_ran: "勒索软件", tag_near: "临近财报",
  tab_timeline: "时间线", tab_cost: "报告成本", tab_price: "股价", tab_matrix: "Item 1C 变化",
  exn: "图表 C{n}", k_timeline: "披露时间线", k_cost: "报告成本", k_price: "披露前后的股价", k_matrix: "事发前后的 Item 1C",
  px_lg_sec: "事件申报（SEC）", px_lg_earn: "业绩发布", px_lg_ev: "公司事件", px_lg_conf: "同期其他消息（与事件无关）",
  px_hint: "把鼠标移到编号标记上查看事件和出处，点击打开原文。",
  px_none: "此版本未载入日线股价。图中标记为有日期的事件；载入数据后会显示以 100 为基准的股价线。",
  px_win: "{a} – {b}", px_base: "{d} = 100", px_src: "股价：{src} 日调整收盘价（已换算为指数），取数日期 {asof}。",
  lane0: "8-K 申报", lane1: "定期报告", lane2: "重大性措辞",
  day0: "第 0 天 · {d}", day0_filed: "首份 8-K · {d}",
  tl_hint: "把鼠标移到标记上查看申报内容，点击打开 SEC 原文。",
  lg_yes: "提及", lg_no: "未提及", lg_chg: "与上一年不同",
  words: "词数", filed: "{d} 提交", fy: "{y} 财年",
  ex_timeline_src: "来源：SEC EDGAR，{name} 关于本次事件的 8-K，以及之后的 10-Q、10-K。每个标记都链接到原文。",
  ex_matrix_src: "来源：各年度 10-K 的 Item 1C。各行由本项目的规则编码得出（准确率仍在核验）；† = 人工阅读原文判断。",
  m_lead: "指明的安全负责人", m_rep: "负责人汇报对象", m_ciso: "指明 CISO", m_comm: "指明董事会委员会", m_q: "每季度或更频繁向董事会汇报",
  m_nist: "引用 NIST", m_assess: "外部评估机构", m_pen: "渗透测试", m_table: "桌面演练", m_irp: "事件响应计划",
  m_vendor: "第三方风险管理", m_train: "员工培训", m_ins: "网络安全保险", m_prior: "提及过往事件", m_nomat: "“未产生重大影响”表述",
  v_none: "–", v_board: "董事会", v_unspec: "未说明", v_itvp: "IT 副总裁/总监", v_secvp: "安全副总裁/总监", v_oexec: "其他高管", v_legal: "法务",
  rh_src: "原文链接", rh_notes: "说明", fn: "原文",
  notes_p: "仅作描述。新闻和行情如有列示，仅供背景参考。自动编码结果为暂定。",
  foot: "公司披露来自 SEC EDGAR · {name}（CIK {cik}）。补充来源单列。",
}};
const t = (key, vars) => {
  let s = CT[lang][key]; if (s == null) s = CT.en[key]; if (s == null) return key;
  s = pluralTokens(s, k => vars ? vars[k] : null);
  return s.replace(/\{(\w+)\}/g, (m, k) => (vars && vars[k] != null) ? vars[k] : "…");
};
// a bilingual value: {en, zh} or a plain string
const L = o => o == null ? "" : typeof o === "string" ? o : (o[lang] != null && o[lang] !== "" ? o[lang] : (o.en || ""));
const P = d3.utcParse("%Y-%m-%d");
const fmtD = d => (lang === "zh" ? d3.utcFormat("%Y年%-m月%-d日") : d3.utcFormat("%-d %b %Y"))(typeof d === "string" ? P(d) : d);
const cv = document.getElementById("caseView");
const CASES = {};
let DATA = null, caseId = null, cameFromList = false, busy = false;
let ORDER = [], loadSeq=0, originCard=null, shownFilter="all";
let EX = ["timeline", "matrix"];
const caseURL = id => `data/cases/${id}.json`;

/* ---- static labels and the case-driven parts of the page ---- */
function link(src, text, cls) {
  const u = DATA && DATA.src[src];
  return u ? `<a ${cls ? `class="${cls}" ` : ""}href="${u}" target="_blank" rel="noopener">${text}</a>` : text;
}
function fillLinks(rootEl) {
  rootEl.querySelectorAll("a[data-src]").forEach(a => {
    const u = DATA.src[a.dataset.src]; if (!u) return;
    a.href = u; a.target = "_blank"; a.rel = "noopener";
    if (!a.textContent.trim()) a.textContent = "↗";
    if (!a.title) a.title = t("fn");
  });
}
function applyCaseText() {
  document.querySelectorAll('[data-c]:not([data-c="cases_hint"])').forEach(el => { el.innerHTML = t(el.dataset.c); });
  if (!DATA) return;
  const D = DATA;
  document.getElementById("cvLogo").innerHTML = logoHTML(D.ticker || caseId.split("-")[0]);
  document.getElementById("cvEyebrow").innerHTML = L(D.eyebrow);
  document.getElementById("cvTitle").innerHTML = L(D.h1);
  document.getElementById("cvDek").innerHTML = caseId==="COR-2" ?
    (lang === "zh"?'2024 年 7 月的 8-K/A 补充了 2 月的数据失窃披露。<a href="#case/COR">查看 Cencora 首报及后续披露</a>。':'The July 2024 amendment updates the February data theft disclosure. <a href="#case/COR">Read the Cencora filing history</a>.') : L(D.dek);
  // exhibits present for this case
  EX = ["timeline"].concat(D.cost ? ["cost"] : [], D.price ? ["price"] : [], ["matrix"]);
  const tabsBox = document.getElementById("cvTabs");
  // a case may name its cost exhibit after its own basis (e.g. CNDT: "Reported balances"), 2026-12-08
  const costLbl = D.cost && D.cost.label ? L(D.cost.label) : null;
  tabsBox.innerHTML = EX.map((x, i) => `<button class="tab" role="tab" data-x="${x}" aria-selected="${x === curEx}"><span class="n">${i + 1}</span>${x === "cost" && costLbl ? costLbl : t("tab_" + x)}</button>`).join("");
  const kCost = cv.querySelector('[data-c="k_cost"]');
  if (kCost && costLbl) kCost.innerHTML = costLbl;
  tabsBox.querySelectorAll(".tab").forEach(b => b.addEventListener("click", () => { focusMat = false; showEx(b.dataset.x); }));
  cv.querySelectorAll(".exhibit").forEach(f => {
    const x = f.dataset.x, i = EX.indexOf(x);
    f.hidden = i < 0; if (i < 0) return;
    const ex = (D.ex && D.ex[x]) || {};
    f.querySelector(".ex-head .n").textContent = t("exn", { n: i + 1 });
    f.querySelector(".ex-title").innerHTML = L(ex.title);
    f.querySelector(".source").innerHTML = ex.src ? L(ex.src) : t("ex_" + x + "_src", { name: L(D.short) || D.company });
    fillLinks(f);
  });
  // story
  const story = document.getElementById("cvStory");
  story.innerHTML = D.story.map((s, i) => {
    const q = (s.quotes || []).map(q => `<blockquote class="q"><p class="qt">“${q.text}”</p>${q.gl ? `<p class="gl">${L(q.gl)}</p>` : ""}<p class="qc">${link(q.src, L(q.cite) + " ↗")}</p></blockquote>`).join("");
    const ps = caseId==="COR-2" && s.h?.en==="Why it shows up twice"
      ? (lang === "zh"?"<p>修订比首报晚 155 天。时间线保留两条记录，按首报归组时只计一次。</p>":"<p>The amendment followed 155 days later. The timeline keeps both filings in one first-report group.</p>")
      : (s.ps || []).map(p => `<p>${L(p)}</p>`).join("");
    const li = s.list ? `<ul>${s.list.map(x => `<li>${L(x)}</li>`).join("")}</ul>` : "";
    const after = (s.after || []).map(p => `<p>${L(p)}</p>`).join("");
    const fD = lang === "zh" ? d3.utcFormat("%-m月%-d日") : d3.utcFormat("%-d %b");
    const nl = s.nodes && D.price ? `<ol class="px-list">${pxNodes(D).map(n => `<li><span class="no k-${n.kind}" style="background:${PX_KC[n.kind]}">${n.i}</span><span class="dt">${fD(P(n.d))}</span><span><strong>${L(n.label)}</strong> · ${link(n.src, L(n.by) + " ↗")}${n.src2 ? " · " + link(n.src2, L(n.by2) + " ↗") : ""}</span></li>`).join("")}</ol>` : "";
    return `<section class="sec${i === 0 ? " on" : ""}" data-x="${s.ex || "timeline"}"${s.focus ? ` data-focus="${s.focus}"` : ""}>
      <p class="label"><span class="n">${String(i + 1).padStart(2, "0")}</span><span>${L(s.k)}</span></p>
      <h3>${L(s.h)}</h3>${ps}${nl}${q}${li}${after}</section>`;
  }).join("");
  fillLinks(story);
  watchSections();
  // rail
  const rail = document.getElementById("cvRail");
  const val = v => Array.isArray(v) ? link(v[1], L(v[0]) + " ↗") : L(v);
  rail.innerHTML = D.rail.map(g => `<section><h4>${L(g.h)}</h4><dl>${g.rows.map(r => `<div><dt>${L(r[0])}</dt><dd>${val(r[1])}</dd></div>`).join("")}</dl>${g.note ? `<p class="note" style="margin-top:6px">${L(g.note)}</p>` : ""}</section>`).join("")
    + [[true,lang === "zh"?"公司申报 · SEC":"Company filings · SEC"],[false,lang === "zh"?"补充来源 · 新闻与背景":"Supplementary sources · News and context"]].map(([isSec,label])=>{
      const items=D.sources.filter(x=>/^https?:\/\/(?:www\.)?sec\.gov\//i.test(D.src[x.src])===isSec);
      return items.length?`<section><h4>${label}</h4><ul>${items.map(s=>`<li>${link(s.src,L(s.label)+" ↗")}</li>`).join("")}</ul></section>`:"";
    }).join("")
    + `<section><h4>${t("rh_notes")}</h4><p class="note">${caseId==="COR-2" ? (lang === "zh"?"依据首份 8-K 及其 8-K/A 修订。":"Based on the original 8-K and its amendment.") : D.notes ? L(D.notes) : t("notes_p")}</p></section>`;
  fillLinks(rail);
  document.getElementById("cvFoot").innerHTML = t("foot", { name: L(D.short) || D.company, cik: D.cik });
  // pager
  const i=ORDER.indexOf(caseId);
  const note=document.createElement("p");note.className="s4-record-note";
  if(caseId==="COR-2"||caseId==="COR")note.textContent=lang === "zh"?"COR-2 修订 COR 的首报。保留两条记录，归为一个首报组。":"COR-2 amends COR. The two records share one first report.";
  else if(caseId==="VFC")note.textContent=lang === "zh"?"公司判断见首份 Item 1.05。新闻与行情仅作背景，不能据此推断因果关系。":"See the first Item 1.05 for the company’s assessment. News and prices provide context only.";
  if(note.textContent)rail.prepend(note);
  ["", "B"].forEach(x => {
    document.getElementById("cvPos" + x).textContent = i >= 0 ? t("pos", { i: i + 1, n: ORDER.length }) + (filter==="all"?"":" · "+mt("mat")[filter]) : "";
    document.getElementById("cvPrev" + x).disabled = i <= 0;
    document.getElementById("cvNext" + x).disabled = i < 0 || i >= ORDER.length - 1;
  });
}
const go = d => { const i = ORDER.indexOf(caseId) + d; if (i >= 0 && i < ORDER.length) { history.replaceState(null, "", `#case/${ORDER[i]}`); openCase(ORDER[i], false); } };
document.getElementById("cvPrev").addEventListener("click", () => go(-1));
document.getElementById("cvNext").addEventListener("click", () => go(1));
document.getElementById("cvPrevB").addEventListener("click", () => go(-1));
document.getElementById("cvNextB").addEventListener("click", () => go(1));

/* ---- exhibit switching inside the view ---- */
let curEx = "timeline", focusMat = false;
const seen = new Set();
const firstShow = x => { if (reduce || curEx !== x || seen.has(x)) return false; seen.add(x); return true; };
const drawers = {};
function showEx(x) {
  if (!EX.includes(x)) x = "timeline";
  if (x !== curEx) {
    curEx = x;
    cv.querySelectorAll(".exhibit").forEach(el => el.classList.toggle("on", el.dataset.x === x));
    cv.querySelectorAll(".tab").forEach(b => b.setAttribute("aria-selected", b.dataset.x === x));
    if (DATA && !seen.has(x) && drawers[x]) drawers[x]();
  }
  d3.select(cv).selectAll(".band").classed("hl", focusMat && x === "timeline");
}
const wide = window.matchMedia("(min-width: 1101px)");
let io = null;
function watchSections() {
  if (!("IntersectionObserver" in window)) return;
  if (io) io.disconnect();
  const secs = [...cv.querySelectorAll(".sec")];
  io = new IntersectionObserver(es => es.forEach(e => {
    if (!e.isIntersecting || !wide.matches || cv.hidden) return;
    secs.forEach(s => s.classList.toggle("on", s === e.target));
    focusMat = e.target.dataset.focus === "mat";
    showEx(e.target.dataset.x);
  }), { root: cv, rootMargin: "-46% 0px -50% 0px" });
  secs.forEach(s => io.observe(s));
}
const cvProg = document.getElementById("cvProgress");
cv.addEventListener("scroll", () => { cvProg.style.transform = `scaleX(${Math.min(1, cv.scrollTop / Math.max(1, cv.scrollHeight - cv.clientHeight))})`; }, { passive: true });

/* ---- chart helpers ---- */
function frame(id) {
  const svg = d3.select(id); const r = svg.node().getBoundingClientRect();
  const W = Math.max(320, r.width), H = Math.max(260, r.height);
  svg.attr("viewBox", `0 0 ${W} ${H}`).selectAll("*").remove();
  return { svg, W, H };
}
function wrapText(sel, text, width, lh, maxLines) {
  const words = lang === "zh" ? [...text] : text.split(/\s+/);
  const joiner = lang === "zh" ? "" : " ";
  let line = [], ts = sel.append("tspan").attr("x", sel.attr("x")).attr("dy", 0), n = 1;
  for (const w of words) {
    line.push(w); ts.text(line.join(joiner));
    if (ts.node().getComputedTextLength() > width && line.length > 1) {
      if (maxLines && n >= maxLines) { line.pop(); ts.text(line.join(joiner) + "…"); return; }
      line.pop(); ts.text(line.join(joiner)); line = [w]; n++;
      ts = sel.append("tspan").attr("x", sel.attr("x")).attr("dy", lh).text(w);
    }
  }
}
const day = (d, n) => d3.utcDay.offset(d, n);

/* C1: disclosure timeline. Left panel zooms into the weeks around Day 0 when the story runs long. */
drawers.timeline = function drawTimeline() {
  const { svg, W, H } = frame("#cTimeline");
  const D = DATA, T = D.timeline;
  const d0 = P(D.day0);
  const all = T.map(d => P(d.d)).concat([d0]);
  const f8 = T.filter(d => d.lane === 0).map(d => P(d.d));
  const zA = D.zoom ? P(D.zoom[0]) : day(d3.min(all), -14);
  let zB = D.zoom ? P(D.zoom[1]) : day(d3.max(f8.concat([d0])), 30);
  if (zB - zA < 70 * 864e5) zB = day(zA, 70);
  const end = day(d3.max(all), 40);
  const two = end - zB > 75 * 864e5;
  const m = { t: 52, r: 8, b: 26, l: 4 }, gap = two ? 30 : 0;
  const inner = W - m.l - m.r - gap, zW = two ? inner * 0.55 : inner;
  const z = d3.scaleUtc([zA, two ? zB : d3.max([zB, end])], [m.l, m.l + zW]);
  const r = two ? d3.scaleUtc([zB, end], [m.l + zW + gap, W - m.r]) : null;
  const X = d => (!two || d < zB) ? z(d) : r(d);
  const ih = H - m.t - m.b;
  const laneY = [m.t + ih * 0.16, m.t + ih * 0.50, m.t + ih * 0.80];
  const ay = H - m.b;
  const ax = svg.append("g").attr("class", "ax");
  const tick = (x, label) => { ax.append("line").attr("x1", x).attr("x2", x).attr("y1", ay).attr("y2", ay + 4); ax.append("text").attr("x", x).attr("y", ay + 18).attr("text-anchor", "middle").text(label); };
  const zSpan = (z.domain()[1] - z.domain()[0]) / 864e5;
  const fShort = lang === "zh" ? d3.utcFormat("%-m/%-d") : d3.utcFormat("%-d %b");
  const fMon = lang === "zh" ? d3.utcFormat("%Y.%-m") : d3.utcFormat("%b %Y");
  if (two) {
    svg.append("rect").attr("x", m.l - 2).attr("y", m.t - 14).attr("width", zW + 4).attr("height", ih + 14).attr("fill", "var(--rule-soft)").attr("opacity", .55).attr("rx", 3);
    svg.append("text").attr("class", "t-cap").attr("x", m.l + 6).attr("y", 14).text(`${fShort(zA)} – ${fShort(zB)} ${lang === "zh" ? "（放大）" : "(zoomed)"}`);
    svg.append("text").attr("class", "t-cap").attr("x", m.l + zW + gap).attr("y", 14).text(`${fMon(zB)} – ${fMon(end)}`);
    ax.append("line").attr("x1", m.l + zW + gap).attr("x2", W - m.r).attr("y1", ay).attr("y2", ay);
    r.ticks(Math.max(2, Math.floor((W - m.r - m.l - zW - gap) / 90))).forEach(d => tick(r(d), fMon(d)));
    const bx = m.l + zW + gap / 2;
    [-4, 4].forEach(o => ax.append("line").attr("x1", bx + o - 3).attr("x2", bx + o + 3).attr("y1", ay + 5).attr("y2", ay - 5).attr("stroke", "var(--faint)"));
  }
  ax.append("line").attr("x1", m.l).attr("x2", m.l + zW).attr("y1", ay).attr("y2", ay);
  const zt = zSpan <= 120 ? z.ticks(d3.utcWeek.every(zSpan <= 70 ? 2 : 3)) : z.ticks(Math.max(3, Math.floor(zW / 80)));
  zt.forEach(d => tick(z(d), zSpan <= 120 ? fShort(d) : fMon(d)));
  [0, 1, 2].forEach(i => {
    svg.append("text").attr("class", "t-lane halo").attr("x", m.l + 6).attr("y", laneY[i] - (i === 2 ? 30 : 34)).text(t("lane" + i));
    if (i < 2) {
      svg.append("line").attr("x1", m.l).attr("x2", m.l + zW).attr("y1", laneY[i]).attr("y2", laneY[i]).attr("stroke", "var(--rule)");
      if (two) svg.append("line").attr("x1", m.l + zW + gap).attr("x2", W - m.r).attr("y1", laneY[i]).attr("y2", laneY[i]).attr("stroke", "var(--rule)");
    }
  });
  const x0 = X(d0);
  svg.append("line").attr("x1", x0).attr("x2", x0).attr("y1", m.t - 22).attr("y2", ay).attr("stroke", "var(--accent)").attr("stroke-width", 1.5).attr("stroke-dasharray", "4 3");
  const dl = svg.append("text").attr("y", m.t - 24).attr("class", "t-short").style("fill", "var(--accent-ink)").text(t(D.day0_is_filing ? "day0_filed" : "day0", { d: fmtD(D.day0) }));
  const dlw = dl.node().getComputedTextLength();
  dl.attr("x", x0 + 6 + dlw > W - m.r ? x0 - 6 : x0 + 6).attr("text-anchor", x0 + 6 + dlw > W - m.r ? "end" : "start");
  // materiality wording, one band per stance
  const bh = Math.min(30, ih * 0.11), by = laneY[2] - bh / 2;
  const M = D.materiality || [];
  const segX = M.map(s => {
    const a = P(s.from), b = P(s.to), parts = [];
    if (!two) parts.push([z(a), z(b)]);
    else {
      if (a < zB) parts.push([z(a), z(d3.min([b, zB]))]);
      if (b > zB) parts.push([r(d3.max([a, zB])), r(d3.min([b, end]))]);
    }
    return parts;
  });
  M.forEach((s, k) => segX[k].forEach(([x1, x2]) => svg.append("rect").attr("class", "band").attr("x", x1).attr("y", by).attr("width", Math.max(2, x2 - x1)).attr("height", bh).attr("rx", 2)
    .attr("fill", s.tone === "material" ? "color-mix(in srgb, var(--alert) 30%, transparent)" : k % 2 === 0 ? "var(--primary-soft)" : "var(--rule-soft)").attr("stroke", "transparent")));
  T.filter(d => d.mat).forEach(d => svg.append("circle").attr("cx", X(P(d.d))).attr("cy", laneY[2]).attr("r", 3.5).attr("fill", "var(--surface)").attr("stroke", "var(--primary)").attr("stroke-width", 1.5));
  // labels: each starts at its band; if two would collide, the later one drops a row
  let lastEnd = -1e9, row = 0;
  M.forEach((s, k) => {
    const x = segX[k][0][0];
    const nextX = k < M.length - 1 ? segX[k + 1][0][0] : W - m.r;
    let width = Math.max(110, Math.min(nextX - x - 10, 320));
    if (x + width > W - m.r) width = W - m.r - x;
    row = x < lastEnd + 8 ? row + 1 : 0;
    const anchorEnd = width < 110;
    const tx = svg.append("text").attr("x", anchorEnd ? W - m.r : x).attr("y", by + bh + 16 + row * 30).attr("text-anchor", anchorEnd ? "end" : "start").attr("class", "t-date").style("fill", "var(--muted)");
    wrapText(tx, L(s.text), anchorEnd ? 220 : width, 13, 2);
    lastEnd = x + width;
  });
  const read = document.getElementById("rTimeline");
  const setRead = d => { read.innerHTML = d ? `<strong>${fmtD(d.d)} · ${L(d.label)}</strong> — ${L(d.desc)} ${link(d.src, "SEC ↗")}` : t("tl_hint"); };
  setRead(null);
  d3.group(T, d => d.lane).forEach(list => {
    const lastX = { down: -1e9, up: -1e9 };
    list.slice().sort((a, b) => d3.ascending(a.d, b.d)).forEach(d => {
      const x = X(P(d.d)), y = laneY[d.lane];
      const side = x - lastX.down >= 64 ? "down" : (x - lastX.up >= 64 ? "up" : (lastX.down <= lastX.up ? "down" : "up"));
      lastX[side] = x;
      const g = svg.append("a").attr("href", D.src[d.src]).attr("target", "_blank").attr("rel", "noopener").attr("class", "mk")
        .on("mouseenter focus", () => { g.classed("hot", true); setRead(d); }).on("mouseleave blur", () => g.classed("hot", false));
      g.append("circle").attr("cx", x).attr("cy", y).attr("r", 14).attr("fill", "transparent");
      g.append("circle").attr("class", "pt").attr("cx", x).attr("cy", y).attr("r", 6).attr("fill", d.lane === 0 ? "var(--primary)" : "var(--cat-2, var(--primary))").attr("stroke", "var(--surface)").attr("stroke-width", 2);
      const ty = side === "up" ? y - 26 : y + 22;
      const dd = P(d.d), far = !two || dd >= zB ? zSpan > 120 || dd >= zB : false;
      const df = lang === "zh" ? d3.utcFormat(far ? "%Y/%-m/%-d" : "%-m/%-d") : d3.utcFormat(far ? "%b %Y" : "%-d %b");
      g.append("text").attr("class", "t-short halo").attr("x", x).attr("y", ty).attr("text-anchor", "middle").text(L(d.short || d.label));
      g.append("text").attr("class", "t-date halo").attr("x", x).attr("y", ty + 14).attr("text-anchor", "middle").text(df(dd));
    });
  });
  d3.select(cv).selectAll(".band").classed("hl", focusMat && curEx === "timeline");
};

/* C2 (optional): reported cost by period, only figures the company itself disclosed */
drawers.cost = function drawCost() {
  const C = DATA.cost; if (!C) return;
  const { svg, W, H } = frame("#cCost");
  const hasExtra = !!C.extra;
  const m = { t: 26, r: 10, b: hasExtra ? 104 : 40, l: 56 };
  const S = C.series, B = C.bars;
  document.getElementById("lgCost").innerHTML = S.map(s => `<span><span class="sw" style="background:var(--${s.color})"></span>${L(s.label)}</span>`).join("");
  const tot = b => d3.sum(S, s => b.vals[s.k] || 0);
  const x = d3.scaleBand(B.map((b, i) => i), [m.l, W - m.r]).padding(.42);
  const y = d3.scaleLinear([0, d3.max(B, tot)], [H - m.b, m.t]).nice();
  const fmtM = v => lang === "zh" ? d3.format(",")(v) : `$${d3.format(",")(v)}M`;
  const g = svg.append("g").attr("class", "grid");
  y.ticks(4).forEach(v => {
    g.append("line").attr("x1", m.l).attr("x2", W - m.r).attr("y1", y(v)).attr("y2", y(v));
    svg.append("text").attr("class", "t-date").attr("x", m.l - 8).attr("y", y(v) + 4).attr("text-anchor", "end").text(fmtM(v));
  });
  if (lang === "zh") svg.append("text").attr("class", "t-date").attr("x", m.l - 8).attr("y", m.t - 12).attr("text-anchor", "end").text("百万美元");
  const first = firstShow("cost");
  B.forEach((b, i) => {
    const bx = x(i), bw = x.bandwidth(); let y0 = 0;
    S.forEach(s => {
      const v = b.vals[s.k] || 0; if (!v) return;
      const rect = svg.append("a").attr("href", DATA.src[b.src]).attr("target", "_blank").attr("rel", "noopener")
        .append("rect").attr("x", bx).attr("width", bw).attr("rx", 1).attr("fill", `var(--${s.color})`);
      const yTop = y(y0 + v), hh = y(y0) - y(y0 + v);
      if (first) rect.attr("y", y(y0)).attr("height", 0).transition().delay(150 + i * 70).duration(700).ease(d3.easeCubicOut).attr("y", yTop).attr("height", hh);
      else rect.attr("y", yTop).attr("height", hh);
      if (hh > 20) svg.append("text").attr("class", "t-val").attr("x", bx + bw / 2).attr("y", yTop + hh / 2 + 4.5).attr("text-anchor", "middle").style("fill", "var(--bg)").style("pointer-events", "none").text(fmtM(v));
      y0 += v;
    });
    // a nil balance is shown the way the filing shows it ("—"), not as a measured $0
    svg.append("text").attr("class", "t-val").attr("x", bx + bw / 2).attr("y", y(tot(b)) - 8).attr("text-anchor", "middle").text(tot(b) ? fmtM(tot(b)) : "—");
    svg.append("text").attr("class", "t-short").attr("x", bx + bw / 2).attr("y", H - m.b + 20).attr("text-anchor", "middle").text(L(b.label));
  });
  svg.append("line").attr("x1", m.l).attr("x2", W - m.r).attr("y1", H - m.b).attr("y2", H - m.b).attr("stroke", "var(--rule)");
  if (hasExtra) {
    const ly = H - m.b + 44;
    svg.append("line").attr("x1", m.l).attr("x2", W - m.r).attr("y1", ly).attr("y2", ly).attr("stroke", "var(--rule-soft)");
    svg.append("text").attr("class", "t-lane").attr("x", m.l).attr("y", ly + 18).text(L(C.extra.label));
    C.extra.items.forEach((l, i) => {
      const cx = x(i) + x.bandwidth() / 2;
      svg.append("text").attr("class", "t-val").attr("x", cx).attr("y", ly + 40).attr("text-anchor", "middle").text(L(l.v));
      svg.append("text").attr("class", "t-date").attr("x", cx).attr("y", ly + 55).attr("text-anchor", "middle").text(L(l.note));
    });
  }
  const rd = document.getElementById("rCost"); rd.innerHTML = L(C.note); fillLinks(rd);
};

/* C (optional): share price around the disclosures. The dated events always show; price lines only when a
   daily series was built locally into data/prices/ (scripts/fetch_prices.py). Descriptive, no attribution. */
const PX_KC = { sec: "var(--primary)", earn: "var(--cat-2, var(--primary))", ev: "var(--accent)", conf: "var(--faint)" };
const pxNodes = D => (D.price ? D.price.nodes.slice().sort((a, b) => d3.ascending(a.d, b.d)).map((n, i) => Object.assign({ i: i + 1 }, n)) : []);
let pxRun = 0;
drawers.price = function drawPrice() {
  const X = DATA.price; if (!X) return;
  const D = DATA, run = ++pxRun, tk = D.ticker || caseId.split("-")[0], syms = [tk].concat(X.peers || []);
  const { svg, W, H } = frame("#cPrice");
  const nodes = pxNodes(D), A = P(X.win[0]), B = P(X.win[1]);
  const m = { t: 26, r: 46, b: 26, l: 4 }, R = 9, rowGap = 22;
  const x = d3.scaleUtc([A, B], [m.l + R, W - m.r - R]);
  const rowEnd = [];
  nodes.forEach(n => { n.x = x(P(n.d)); let k = 0; while (rowEnd[k] != null && n.x - rowEnd[k] < 2 * R + 3) k++; rowEnd[k] = n.x; n.row = k; });
  const ay = H - m.b, plotB = ay - (16 + 2 * R + (rowEnd.length - 1) * rowGap + 12), rowY = k => plotB + 16 + R + k * rowGap;
  // axis: months, with the window dates as a caption
  const ax = svg.append("g").attr("class", "ax");
  ax.append("line").attr("x1", m.l).attr("x2", W - m.r).attr("y1", ay).attr("y2", ay);
  const fM = lang === "zh" ? d3.utcFormat("%-m月") : d3.utcFormat("%b");
  x.ticks(d3.utcMonth.every(1)).forEach(d => { ax.append("line").attr("x1", x(d)).attr("x2", x(d)).attr("y1", ay).attr("y2", ay + 4); ax.append("text").attr("x", x(d)).attr("y", ay + 18).attr("text-anchor", "middle").text(fM(d)); });
  const cap = svg.append("text").attr("class", "t-cap").attr("x", m.l).attr("y", 12).text(t("px_win", { a: fmtD(A), b: fmtD(B) }));
  // price area: placeholder until a series loads
  const gL = svg.append("g"), gPh = svg.append("g");
  gPh.append("rect").attr("class", "px-ph").attr("x", m.l).attr("y", m.t).attr("width", W - m.r - m.l).attr("height", Math.max(40, plotB - m.t)).attr("rx", 3);
  const ph = gPh.append("text").attr("class", "t-date halo").attr("x", (m.l + W - m.r) / 2).attr("y", (m.t + plotB) / 2 - 8).attr("text-anchor", "middle").style("fill", "var(--muted)");
  wrapText(ph, t("px_none"), Math.min(440, (W - m.r - m.l) * 0.72), 15, 3);
  // first 8-K
  const xf = x(P(D.filed || D.day0));
  svg.append("line").attr("x1", xf).attr("x2", xf).attr("y1", m.t).attr("y2", plotB).attr("stroke", "var(--accent)").attr("stroke-width", 1.5).attr("stroke-dasharray", "4 3");
  const fl = svg.append("text").attr("class", "t-short halo").attr("y", m.t + 14).style("fill", "var(--accent-ink)").text(t("day0_filed", { d: fmtD(D.filed || D.day0) }));
  fl.attr("x", xf + 6);
  // guides and numbered markers
  nodes.forEach(n => svg.append("line").attr("x1", n.x).attr("x2", n.x).attr("y1", m.t).attr("y2", rowY(n.row) - R).attr("stroke", n.kind === "conf" ? "var(--faint)" : PX_KC[n.kind]).attr("stroke-dasharray", "2 3").attr("opacity", .5));
  const read = document.getElementById("rPrice");
  const setRead = n => { read.innerHTML = n ? `<strong>${n.i}. ${fmtD(n.d)} · ${L(n.label)}</strong> — ${L(n.note)} ${link(n.src, L(n.by) + " ↗")}${n.src2 ? " · " + link(n.src2, L(n.by2) + " ↗") : ""}` : t("px_hint"); };
  setRead(null);
  nodes.forEach(n => {
    const y = rowY(n.row), hollow = n.kind === "conf";
    const g = svg.append("a").attr("href", D.src[n.src]).attr("target", "_blank").attr("rel", "noopener").attr("class", "mk")
      .on("mouseenter focus", () => { g.classed("hot", true); setRead(n); }).on("mouseleave blur", () => g.classed("hot", false));
    g.append("circle").attr("cx", n.x).attr("cy", y).attr("r", R + 4).attr("fill", "transparent");
    g.append("circle").attr("class", "px-dot").attr("cx", n.x).attr("cy", y).attr("r", R).attr("fill", hollow ? "var(--surface)" : PX_KC[n.kind]).attr("stroke", hollow ? "var(--faint)" : "var(--surface)").attr("stroke-width", 1.5);
    g.append("text").attr("class", "px-n").attr("x", n.x).attr("y", y + 3.7).attr("text-anchor", "middle").style("fill", hollow ? "var(--muted)" : "var(--surface)").text(n.i);
    g.append("title").text(`${n.i}. ${fmtD(n.d)} · ${L(n.label).replace(/&amp;/g, "&")}`);
  });
  // legend: event kinds now, price lines when loaded
  const lg = document.getElementById("lgPrice");
  const kinds = ["sec", "earn", "ev", "conf"].filter(k => nodes.some(n => n.kind === k));
  const lgNodes = kinds.map(k => `<span><span class="sw" style="${k === "conf" ? "background:var(--surface);box-shadow:inset 0 0 0 1.5px var(--faint)" : "background:" + PX_KC[k]}"></span>${t("px_lg_" + k)}</span>`).join("");
  lg.innerHTML = lgNodes;
  const LS = [{ c: "var(--primary)", w: 2.25 }, { c: "var(--muted)", w: 1.4 }, { c: "var(--muted)", w: 1.4, dash: "5 3" }];
  // data/prices/<case>.json: values already rebased to 100 on the first-disclosure day (no raw prices on the page)
  PRICES.case(caseId).then(px => {
    if (run !== pxRun || DATA !== D || !px || !px.series) return;
    const base = P(px.base || X.base || D.filed);
    const ser = syms.map((k, j) => px.series[k] ? { k, j, src: px.source, asof: px.as_of,
      pts: px.series[k].map(r => [P(r[0]), +r[1]]).filter(r => r[0] >= A && r[0] <= B) } : null).filter(Boolean);
    if (!ser.length || ser[0].j !== 0) return;
    gPh.remove();
    const y = d3.scaleLinear(d3.extent(ser.flatMap(s => s.pts.map(p => p[1]))), [plotB - 6, m.t + 6]).nice();
    y.ticks(4).forEach(v => {
      gL.append("line").attr("x1", m.l).attr("x2", W - m.r).attr("y1", y(v)).attr("y2", y(v)).attr("stroke", v === 100 ? "var(--rule)" : "var(--rule-soft)");
      gL.append("text").attr("class", "t-date").attr("x", W - m.r + 8).attr("y", y(v) + 4).text(v);
    });
    cap.text(`${t("px_win", { a: fmtD(A), b: fmtD(B) })} · ${t("px_base", { d: fmtD(base) })}`);
    ser.slice().reverse().forEach(s => {
      const st = LS[Math.min(s.j, 2)];
      gL.append("path").attr("d", d3.line().x(p => x(p[0])).y(p => y(p[1]))(s.pts)).attr("fill", "none").attr("stroke", st.c).attr("stroke-width", st.w).attr("stroke-dasharray", st.dash || null);
    });
    lg.innerHTML = ser.map(s => { const st = LS[Math.min(s.j, 2)]; return `<span><span class="bar" style="height:${st.w + 0.5}px;background:${st.dash ? "repeating-linear-gradient(90deg," + st.c + " 0 5px,transparent 5px 8px)" : st.c}"></span>${s.k}</span>`; }).join("")
      + lgNodes + `<span>${t("px_src", { src: ser[0].src, asof: ser[0].asof })}</span>`;
  });
};

/* C3: Item 1C across the annual reports */
drawers.matrix = function drawMatrix() {
  const { svg, W, H } = frame("#cMatrix");
  const I = DATA.item1c, n = I.rows.length, ny = I.years.length;
  if (!ny) { svg.append("text").attr("class", "t-row").attr("x", 12).attr("y", 30).text(L(I.empty) || "–"); return; }
  const labW = Math.min(W * 0.56, 420), colW = (W - labW) / ny;
  const head = 44, foot = 34;
  const rh = Math.min(30, (H - head - foot) / n);
  const cx = i => labW + colW * (i + 0.5);
  const d0 = P(DATA.day0);
  I.years.forEach((yv, i) => {
    const after = P(yv.filed) >= d0;
    if (!after && i < ny - 1 && P(I.years[i + 1].filed) >= d0) {
      const xx = labW + colW * (i + 1);
      svg.append("line").attr("x1", xx).attr("x2", xx).attr("y1", 4).attr("y2", head + rh * n + 4).attr("stroke", "var(--accent)").attr("stroke-dasharray", "4 3");
    }
    svg.append("text").attr("class", "t-short").attr("x", cx(i)).attr("y", 14).attr("text-anchor", "middle").text(t("fy", { y: yv.fy }));
    svg.append("a").attr("href", DATA.src[yv.src]).attr("target", "_blank").attr("rel", "noopener")
      .append("text").attr("class", "t-date").attr("x", cx(i)).attr("y", 30).attr("text-anchor", "middle").style("fill", "var(--primary)")
      .text((lang === "zh" ? d3.utcFormat("%Y/%-m/%-d") : d3.utcFormat("%-d %b %Y"))(P(yv.filed)) + " ↗")
      .append("title").text(t("filed", { d: fmtD(yv.filed) }));
  });
  const first = firstShow("matrix");
  I.rows.forEach((row, j) => {
    const yy = head + rh * j + rh / 2;
    const changed = row.v.some((v, i) => i > 0 && v !== row.v[i - 1]);
    if (j % 2 === 0) svg.append("rect").attr("x", 0).attr("y", yy - rh / 2).attr("width", W).attr("height", rh).attr("fill", "var(--rule-soft)").attr("opacity", .5);
    if (changed) svg.append("rect").attr("x", 0).attr("y", yy - rh / 2 + 4).attr("width", 3).attr("height", rh - 8).attr("fill", "var(--accent)");
    const label = row.label ? L(row.label) : t(row.k);
    svg.append("text").attr("class", "t-row" + (changed ? " chg" : "")).attr("x", 12).attr("y", yy + 4.5).text(label + (row.how === "read" ? " †" : ""));
    row.v.forEach((v, i) => {
      const g = svg.append("g").attr("opacity", first ? 0 : 1);
      if (v == null) g.append("text").attr("class", "t-date").attr("x", cx(i)).attr("y", yy + 4.5).attr("text-anchor", "middle").text("n/a");
      else if (typeof v === "string") g.append("text").attr("class", "t-val").attr("x", cx(i)).attr("y", yy + 4.5).attr("text-anchor", "middle").text(v.startsWith("v_") ? t(v) : v);
      else g.append("circle").attr("cx", cx(i)).attr("cy", yy).attr("r", 6).attr("fill", v ? "var(--primary)" : "none").attr("stroke", v ? "none" : "var(--faint)").attr("stroke-width", 1.5);
      if (i > 0 && v != null && row.v[i - 1] != null && v !== row.v[i - 1]) {
        if (typeof v === "string") { const w = Math.max(44, 9 * String(v.startsWith("v_") ? t(v) : v).length + 14); g.append("rect").attr("x", cx(i) - w / 2).attr("y", yy - 10).attr("width", w).attr("height", 20).attr("rx", 10).attr("fill", "none").attr("stroke", "var(--accent)").attr("stroke-width", 1.5); }
        else g.append("circle").attr("cx", cx(i)).attr("cy", yy).attr("r", 10).attr("fill", "none").attr("stroke", "var(--accent)").attr("stroke-width", 1.5);
      }
      if (first) g.transition().delay(i * 160 + j * 18).duration(380).attr("opacity", 1);
    });
  });
  const fy = head + rh * n + 22;
  svg.append("line").attr("x1", 0).attr("x2", W).attr("y1", fy - 16).attr("y2", fy - 16).attr("stroke", "var(--ink)").attr("stroke-width", 1.5);
  svg.append("text").attr("class", "t-row").attr("x", 12).attr("y", fy + 2).text(t("words"));
  I.years.forEach((yv, i) => svg.append("text").attr("class", "t-val").attr("x", cx(i)).attr("y", fy + 2).attr("text-anchor", "middle").text(yv.words != null ? d3.format(",")(yv.words) : "–"));
};
const drawAll = () => { if (DATA && !cv.hidden) EX.forEach(x => drawers[x]()); };
let rto; window.addEventListener("resize", () => { clearTimeout(rto); rto = setTimeout(drawAll, 150); });

/* ---- open / close with the shared-element zoom ---- */
const canVT = typeof document.startViewTransition === "function";
const cardOf = id => document.querySelector(`.ccard[data-t="${id}"]`);
function resetView() {
  cv.scrollTop = 0; seen.clear(); focusMat = false;
  curEx = ""; showEx("timeline");
}
let pageY = 0;
const setBehind = on => document.querySelectorAll("body > header, body > main, body > .skip-link").forEach(el => { el.inert = on; });
if ("scrollRestoration" in history) history.scrollRestoration = "manual";
function reveal() {
  pageY = root.scrollTop;
  cv.hidden = false; root.classList.add("cv-open"); setBehind(true);
  applyCaseText(); resetView(); drawAll();
  if (!reduce) { cv.classList.add("entering"); setTimeout(() => cv.classList.remove("entering"), 1200); }
  cv.focus({ preventScroll: true });
}
function conceal() {
  cv.hidden = true; root.classList.remove("cv-open"); cv.classList.remove("entering");
  const sb = root.style.scrollBehavior; root.style.scrollBehavior = "auto"; root.scrollTop = pageY; root.style.scrollBehavior = sb;
}
function flip(card, opening, done) {
  const r = card.getBoundingClientRect();
  const from = { left: r.left, top: r.top, width: r.width, height: r.height, borderRadius: "14px" };
  const to = { left: 0, top: 0, width: innerWidth, height: innerHeight, borderRadius: "0px" };
  const px = b => ({ left: b.left + "px", top: b.top + "px", width: b.width + "px", height: b.height + "px", borderRadius: b.borderRadius });
  const ghost = document.createElement("div"); ghost.className = "cv-ghost"; document.body.appendChild(ghost);
  if (!opening) done();
  const a = ghost.animate(opening ? [px(from), px(to)] : [px(to), px(from)],
    { duration: opening ? 450 : 300, easing: opening ? "cubic-bezier(.2,.8,.2,1)" : "cubic-bezier(.4,0,1,1)", fill: "forwards" });
  a.finished.then(() => {
    if (opening) done();
    ghost.animate([{ opacity: 1 }, { opacity: 0 }], { duration: opening ? 180 : 140, fill: "forwards" }).finished.then(() => ghost.remove());
  });
}
function zoom(card, opening, update) {
  if (!card || reduce || innerWidth<=900) { update(); return; }
  if (canVT) {
    const [a, b] = opening ? [card, cv] : [cv, card];
    a.style.viewTransitionName = "case-zoom";
    root.classList.toggle("vt-close", !opening);
    busy = true;
    const tr = document.startViewTransition(() => { a.style.viewTransitionName = ""; update(); b.style.viewTransitionName = "case-zoom"; });
    const cleanup=()=>{ b.style.viewTransitionName=""; root.classList.remove("vt-close"); busy=false; };
    tr.finished.then(cleanup,cleanup);
  } else flip(card, opening, update);
}
function openCase(id, animate) {
  loadLogos();
  const ticket=++loadSeq;
  if(site&&!ORDER.includes(id)){
    if(!site.events.some(e=>idOf(e)===id)){history.replaceState(null,"","#incidents");closeCase(false);return;}
    filter="all";reportNav.update({mf:null});cards();
  }
  const load = CASES[id] ? Promise.resolve(CASES[id]) : loadAsset(caseURL(id)).then(r => { if (!r.ok) throw new Error(r.status); return r.json(); }).then(d => (CASES[id] = d));
  load.then(d => {
    if(ticket!==loadSeq||location.hash.toUpperCase()!=="#CASE/"+id.toUpperCase())return;
    DATA = d; caseId = id;
    if (DATA.item1c && DATA.item1c.rows) DATA.item1c.rows = DATA.item1c.rows.filter(r => r.k !== "m_assess");   // rule not reported (specificity 0.43)
    if (!cv.hidden) { applyCaseText(); resetView(); drawAll(); return; }
    zoom(animate&&!originPoint ? cardOf(id) : null, true, ()=>{if(ticket===loadSeq)reveal();});
  }).catch(e => { console.error("case data", id, e); if (!cv.hidden) closeCase(false); });
}
function closeCase(animate) {
  loadSeq++; if (cv.hidden) return;
  setBehind(false);
  const point=originPoint&&document.getElementById("event-"+originPoint);
  if(point){
    originPoint=null;conceal();point.focus({preventScroll:true});return;
  }
  const card = cardOf(originCard||caseId);
  if (card) {
    const sb = root.style.scrollBehavior; root.style.scrollBehavior = "auto"; root.scrollTop = pageY;
    const r = card.getBoundingClientRect();
    if (r.bottom < 0 || r.top > innerHeight) { card.scrollIntoView({ block: "center" }); pageY = root.scrollTop; }
    // make sure the card is visible inside the horizontal track
    const tr = card.parentElement, cr = card.getBoundingClientRect(), trr = tr.getBoundingClientRect();
    if (cr.left < trr.left || cr.right > trr.right) tr.scrollLeft += cr.left - trr.left - (trr.width - cr.width) / 2;
    root.style.scrollBehavior = sb;
  }
  const ticket=loadSeq;
  zoom(animate ? card : null, false, ()=>{
    if(ticket!==loadSeq)return;
    conceal();
    card?.focus({preventScroll:true});
  });
}
function route(animate) {
  const mm = location.hash.match(/^#case\/([A-Za-z0-9.\-]+)$/);
  const id = mm && mm[1].toUpperCase();
  if (id) { if(!cameFromList){originPoint=null;originCard=null;}openCase(id, animate); }
  else { cameFromList=false; closeCase(animate); }
}
function goBack() {
  if (cameFromList) { cameFromList = false; history.back(); }
  else { history.replaceState(null, "", "#incidents"); closeCase(true); }
}
window.addEventListener("hashchange", () => route(!busy));
document.getElementById("cvBack").addEventListener("click", goBack);
document.getElementById("cvTheme").addEventListener("click", () => document.getElementById("themeBtn").click());
document.addEventListener("keydown", e => {
  if (cv.hidden) return;
  if (e.key === "Escape") goBack();

});

/* ---- case library cards (built once site.json is loaded) ---- */
let site=null, filter=new URLSearchParams(location.search).get("mf")||"all", originPoint=null;
window.addEventListener("popstate",()=>{
  const next=new URLSearchParams(location.search).get("mf")||"all";
  if(site && next!==filter){filter=next;cards();}
});
function fromPoint(id){
  if(!ORDER.includes(id))return;
  originPoint=id;originCard=id;cameFromList=true;location.hash="case/"+id;
}
// COR-2 is an amendment.
const idOf=e=>e.case_id||e.t;
const MATC = { material: "var(--alert)", undetermined: "var(--accent)", not_material: "var(--cat-1)", none: "var(--faint)" };
function cards() {
  if (!site) return;
  const ev = site.events.map(e => ({ ...e, id: idOf(e) })).sort((a, b) => d3.ascending(a.d, b.d));

  // static labels follow the current language (they were set only once before)
  document.querySelectorAll("[data-c]").forEach(el => { el.innerHTML = t(el.dataset.c); });
  const fl = [["all", t("f_all"), ev.length]]
    .concat(Object.keys(MATC).map(k => [k, mt("mat")[k], ev.filter(e => e.mf === k).length]).filter(f => f[2] > 0));
  if (!fl.some(f => f[0] === filter)) filter = "all";
  ORDER=ev.filter(e=>filter==="all"||e.mf===filter).map(e=>e.id);
  for(const fbox of [document.getElementById("caseFilter"),document.getElementById("timeFilter")]){
  fbox.setAttribute("aria-label",mt("filter6"));
  fbox.innerHTML = fl.map(([k, l, n]) => `<button type="button" class="chip" data-f="${k}" aria-pressed="${k === filter}">${l}<span class="ct">${n}</span></button>`).join("");
  fbox.querySelectorAll(".chip").forEach(b => b.addEventListener("click", () => { filter = b.dataset.f; reportNav.update({mf:filter==="all"?null:filter},fbox.id==="caseFilter"?"cases":"incidents"); cards(); fbox.querySelector('[aria-pressed="true"]')?.focus({preventScroll:true}); }));
  }
  document.getElementById("timeStatus").textContent=mt("timeCount",{n:ORDER.length,total:ev.length});
  document.dispatchEvent(new Event("filter-cases"));
  const box = document.getElementById("caseList");
  hidePop(true);
  const savedOffset=box.scrollLeft;box.innerHTML = "";
  let shown = 0;
  ev.forEach((e, i) => {
    const el = document.createElement("a");
    el.className = "ccard"; el.draggable = false; el.dataset.t = e.id; el.dataset.i = i;
    el.href = `#case/${e.id}`;
    el.addEventListener("click", (event) => { if(event.ctrlKey||event.metaKey)return; originPoint=null;originCard=e.id;cameFromList = true; hidePop(true); });
    el.setAttribute("aria-describedby", "ccPop");
    el.innerHTML = `${logoHTML(e.t)}<span class="cc-tk"></span><span class="cc-name"></span>`;
    el.querySelector(".cc-tk").textContent = e.id==="COR"?mt("firstCOR"):e.id==="COR-2"?mt("secondCOR"):e.id;
    el.querySelector(".cc-name").textContent = coName(e.t, nice(e.n));
    const label=document.createElement("span"); label.className="card-state";
    label.textContent=mt("mat")[e.mf];label.dataset.status=e.mf;
    const stamp=document.createElement("time");stamp.dateTime=e.d;stamp.textContent=e.d;
    el.append(stamp,label);
    el.hidden = !(filter === "all" || e.mf === filter);
    if (!el.hidden) shown++;
    el.addEventListener("mouseenter", () => { if (hoverOK.matches && !dragging) showPop(el, e, 90); });
    el.addEventListener("mouseleave", () => { if (hoverOK.matches) hidePop(); });
    el.addEventListener("focus", () => showPop(el, e, 0));
    el.addEventListener("blur", () => hidePop());
    box.appendChild(el);
  });
  document.querySelector('[data-c="cases_hint"]').innerHTML = t("cases_hint", { n: shown });
  if(shownFilter!==filter)box.scrollLeft=0;
  else box.scrollLeft=savedOffset;
  shownFilter=filter;syncTrack();syncBar();
  if (DATA && !cv.hidden) applyCaseText();
}

/* ---- logos and the hover panel ---- */
let LOGOS = {};
let logoReq = null;
// swap the monograms in place, so the card strip keeps its scroll position and focus
function paintLogos() {
  document.querySelectorAll(".ccard").forEach(el => {
    const lg = el.querySelector(".lg");
    if (lg) lg.outerHTML = logoHTML(el.dataset.t.replace(/-\d+$/, ""));
  });
  if (DATA && !cv.hidden) document.getElementById("cvLogo").innerHTML = logoHTML(DATA.ticker || caseId.split("-")[0]);
}
function loadLogos() {
  return logoReq || (logoReq = loadAsset("data/logos.json").then(r => r.ok ? r.json() : {})
    .then(d => { LOGOS = d || {}; paintLogos(); }).catch(() => { logoReq = null; }));
}
if ("IntersectionObserver" in window) {
  const lo = new IntersectionObserver(es => { if (es.some(e => e.isIntersecting)) { lo.disconnect(); loadLogos(); } }, { rootMargin: "400px 0px" });
  lo.observe(document.getElementById("incidents"));
} else loadLogos();
function logoHTML(tk, sm) {
  const L = LOGOS[tk], cls = "lg" + (sm ? " sm" : "");
  return L ? `<span class="${cls} lg-${L.m}${L.w ? " lg-w" : ""}"><img src="${L.src}" alt="" loading="lazy" decoding="async"></span>`
    : `<span class="${cls} lg-mono" aria-hidden="true">${tk.slice(0, 4)}</span>`;
}
// "Unitedhealth Group Inc" -> drop legal suffixes, keep the rest as filed
const nice = n => n.replace(/\s*\/[A-Z]+\/?$/, "").replace(/,?\s+(Inc\.?|Corp\.?|Co\.?|Plc|Corporation|Holdings?,? Inc\.?)$/i, "").trim();
const hoverOK = window.matchMedia("(hover: hover)");
const pop = document.getElementById("ccPop"), scrim = document.getElementById("ccScrim");
let popFor = null, popTimer = 0;
function showPop(el, e, delay) {
  clearTimeout(popTimer);
  popTimer = setTimeout(() => {
    if (popFor && popFor !== el) popFor.classList.remove("lift");
    popFor = el; el.classList.add("lift");
    const tags = [e.ops && "tag_ops", e.exf && "tag_exf", e.ran && "tag_ran"].filter(Boolean);
    const secN = lang === "zh" ? (mt("sec_short")[e.s] || e.s) : e.s;
    pop.innerHTML = `<div class="pp-head">${logoHTML(e.t, true)}<div><div class="tk"></div><div class="nm"></div></div></div>
      <dl class="pp-kv">
        <dt>${t("pp_sector")}</dt><dd>${secN}</dd>
        <dt>${t("pp_date")}</dt><dd>${fmtD(e.d)}</dd>
        <dt>${t("pp_mat")}</dt><dd><span class="sw" style="background:${MATC[e.mf] || "var(--faint)"}"></span>${mt("mat")[e.mf] || "–"}</dd>
        ${e.ff ? `<dt>${t("pp_fin")}</dt><dd>${mt("fin")[e.ff] || "–"}</dd>` : ""}
        <dt>${t("pp_filings")}</dt><dd>${t("filings", { n: e.k })}</dd>
        <dt>${t("pp_risk")}</dt><dd><span class="pp-tags">${tags.length ? tags.map(k => `<span>${t(k)}${(k === "tag_ran" && e.rb) || (k === "tag_ops" && e.ob) ? "*" : ""}</span>`).join("") : `<span>${t("pp_none")}</span>`}</span>${e.rb ? `<small class="pp-note">${t("pp_ran_inf")}</small>` : ""}${e.ob ? `<small class="pp-note">${t("pp_ops_scope")}</small>` : ""}</dd>
        ${e.e ? `<dt>${t("pp_earn")}</dt><dd>${t("tag_near")}</dd>` : ""}
      </dl>
      <p class="pp-foot deep">${t("read")}</p>`;
    pop.querySelector(".tk").textContent = e.t; pop.querySelector(".nm").textContent = coName(e.t, e.n);
    const r = el.getBoundingClientRect(), pw = pop.offsetWidth, ph = pop.offsetHeight, gap = 12;
    const left = Math.max(12, Math.min(innerWidth - pw - 12, r.left + r.width / 2 - pw / 2));
    const above = r.top - ph - gap > 70;
    pop.style.left = left + "px"; pop.style.top = (above ? r.top - ph - gap : r.bottom + gap) + "px";
    pop.classList.toggle("below", !above);
    pop.classList.add("on"); scrim.classList.add("on");
  }, reduce ? 0 : delay);
}
function hidePop(now) {
  clearTimeout(popTimer);
  const done = () => { pop.classList.remove("on"); scrim.classList.remove("on"); if (popFor) popFor.classList.remove("lift"); popFor = null; };
  if (now) done(); else popTimer = setTimeout(done, 80);
}
window.addEventListener("scroll", () => hidePop(true), { passive: true });
const track = document.getElementById("caseList");
const bPrev = document.getElementById("trackPrev"), bNext = document.getElementById("trackNext");
function syncTrack() {
  bPrev.disabled = track.scrollLeft < 8;
  bNext.disabled = track.scrollLeft + track.clientWidth > track.scrollWidth - 8;
}
track.addEventListener("scroll", () => { hidePop(true); syncTrack(); syncBar(); }, { passive: true });
/* scrollbar: thumb size and position mirror the row; drag the thumb, click the rail, or use the keyboard */
const bar = document.getElementById("trackBar"), thumb = document.getElementById("trackThumb");
function barGeom() { const max = track.scrollWidth - track.clientWidth, bw = bar.clientWidth, tw = Math.max(40, bw * track.clientWidth / track.scrollWidth); return { max, bw, tw, span: Math.max(1, bw - tw) }; }
function syncBar() {
  const g = barGeom();
  bar.hidden = g.max <= 2;
  if (bar.hidden) return;
  const p = g.max ? track.scrollLeft / g.max : 0;
  thumb.style.width = g.tw + "px"; thumb.style.left = (p * g.span) + "px";
  bar.setAttribute("aria-valuenow", Math.round(p * 100)); bar.setAttribute("aria-label", t("bar_label"));
}
let barDrag = null;
bar.addEventListener("pointerdown", ev => {
  if (ev.button !== 0) return;
  const g = barGeom(), r = bar.getBoundingClientRect(), tl = thumb.offsetLeft;
  const x = ev.clientX - r.left;
  if (ev.target !== thumb) {  // click on the rail: centre the thumb there
    track.classList.add("dragging");
    track.scrollLeft = Math.max(0, Math.min(1, (x - g.tw / 2) / g.span)) * g.max;
  }
  barDrag = { off: ev.target === thumb ? x - tl : g.tw / 2 };
  bar.classList.add("active"); track.classList.add("dragging"); bar.setPointerCapture(ev.pointerId); hidePop(true); ev.preventDefault();
});
bar.addEventListener("pointermove", ev => {
  if (!barDrag) return;
  const g = barGeom(), r = bar.getBoundingClientRect();
  track.scrollLeft = Math.max(0, Math.min(1, (ev.clientX - r.left - barDrag.off) / g.span)) * g.max;
});
const endBar = () => { if (!barDrag) return; barDrag = null; bar.classList.remove("active"); track.classList.remove("dragging"); };
bar.addEventListener("pointerup", endBar); bar.addEventListener("pointercancel", endBar);
bar.addEventListener("keydown", ev => {
  const step = 182, page = track.clientWidth * 0.8;
  const d = { ArrowRight: step, ArrowLeft: -step, PageDown: page, PageUp: -page }[ev.key];
  if (d != null) track.scrollBy({ left: d });
  else if (ev.key === "Home") track.scrollTo({ left: 0 });
  else if (ev.key === "End") track.scrollTo({ left: track.scrollWidth });
  else return;
  ev.preventDefault();
});
/* drag the card row itself with the mouse; a drag of more than 6px cancels the click on the card */
let dragging = false, rowDrag = null;
track.addEventListener("pointerdown", ev => {
  if (ev.pointerType !== "mouse" || ev.button !== 0) return;
  rowDrag = { x: ev.clientX, left: track.scrollLeft, id: ev.pointerId };
});
track.addEventListener("pointermove", ev => {
  if (!rowDrag) return;
  const dx = ev.clientX - rowDrag.x;
  if (!dragging && Math.abs(dx) > 6) { dragging = true; track.classList.add("dragging"); track.setPointerCapture(rowDrag.id); hidePop(true); }
  if (dragging) track.scrollLeft = rowDrag.left - dx;
});
const endRow = () => {
  if (!rowDrag) return;
  rowDrag = null;
  if (!dragging) return;
  track.classList.remove("dragging");
  setTimeout(() => { dragging = false; }, 0);  // the click that ends a drag is swallowed below
};
track.addEventListener("pointerup", endRow); track.addEventListener("pointercancel", endRow);
track.addEventListener("click", ev => { if (dragging) { ev.preventDefault(); ev.stopPropagation(); } }, true);
track.addEventListener("dragstart", ev => ev.preventDefault());
bPrev.addEventListener("click", () => track.scrollBy({ left: -track.clientWidth * 0.8 }));
bNext.addEventListener("click", () => track.scrollBy({ left: track.clientWidth * 0.8 }));
window.addEventListener("resize", () => { syncTrack(); syncBar(); });
function apply() { cards(); if (DATA && !cv.hidden) { applyCaseText(); seen.add("timeline"); seen.add("cost"); seen.add("price"); seen.add("matrix"); drawAll(); } }
redraws.push(apply);
applyCaseText();
return {
  idOf,fromPoint,includes:id=>ORDER.includes(id),
  setSite(s) { site = s; cards(); if(DATA&&!cv.hidden)applyCaseText(); },
  start() { route(false); },
};
})(t);
// Initial route runs after site data is available.
