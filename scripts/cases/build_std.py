"""Build web/data/cases/<ID>.json for the standard cases.
Mechanical parts (sources, timeline skeleton, materiality bands, Item 1C matrix, rail) come from the gathered
meta.json; the narrative comes from content/<ID>.json, written by hand from the filings.
Content values are [en, zh] pairs; strings may carry <a data-src="key"></a> links."""
import json, os, re, sys, datetime as dt
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]   # item1c-pipeline
CASES = str(ROOT / "data" / "cases" / "meta")
CONTENT = str(ROOT / "data" / "cases" / "content")
# CASE_OUT / CASE_ISSUES let a dry run write somewhere else
OUT = os.environ.get("CASE_OUT") or str(ROOT / "web" / "data" / "cases")
ISSUES_OUT = os.environ.get("CASE_ISSUES") or str(ROOT / "data" / "cases" / "issues.json")
ISSUES = {}
# manual overrides (2026-12-07): hand-coded materiality per filing and reviewed flags; the meta.json values stay as
# the pipeline's ("auto") and are shown next to the manual code
import csv
sys.path.insert(0, str(Path(__file__).resolve().parent))
from textfmt import plural, count  # English count agreement (DESIGN.md §5.4)
def _csv(name):
    p = ROOT / "data" / "cases" / name
    return list(csv.DictReader(open(p, encoding="utf-8-sig"))) if p.exists() else []
MANUAL = {r["case_id"]: r for r in _csv("materiality_manual_v2.csv")}
FLAGS = _csv("flags_manual_v2.csv")
FINW = {"material": ["material", "重大"], "undetermined": ["not yet determined", "尚未确定"],
        "not_material": ["not material", "不重大"], "no_statement": ["no statement", "无表述"]}

SECTOR = {"Health Care": "医疗保健", "Energy": "能源", "Real Estate": "房地产", "Information Technology": "信息技术",
          "Financials": "金融", "Industrials": "工业", "Consumer Discretionary": "可选消费", "Consumer Staples": "日常消费",
          "Materials": "原材料", "Communication Services": "通信服务", "Utilities": "公用事业"}
MAT = {"material": ["Said the incident is material", "称事件重大"],
       "undetermined": ["Impact not yet determined", "影响尚未确定"],
       "not_material": ["Not reasonably likely to be material", "认为不太可能产生重大影响"],
       "none": ["No materiality conclusion", "未给出重大性结论"]}
MATW = {"material": ["material", "重大"], "undetermined": ["not yet determined", "尚未确定"],
        "not_material": ["not material", "不重大"], "none": ["no statement", "无表述"]}
LEAD = {"Other/Unspecified": "v_unspec", "IT VP/Director": "v_itvp", "Security VP/Director": "v_secvp"}
REP = {"Unspecified": "v_unspec", "Board": "v_board", "Other executive": "v_oexec", "Legal": "v_legal"}
VTXT = {"v_unspec": ["not stated", "未说明"], "v_itvp": ["an IT vice-president or director", "IT 副总裁或总监"],
        "v_secvp": ["a security vice-president or director", "安全副总裁或总监"], "v_board": ["the board", "董事会"],
        "v_oexec": ["another executive", "其他高管"], "v_legal": ["the legal function", "法务部门"]}
ROWS = [("m_ciso", lambda r: r["has_ciso"]),
        ("m_comm", lambda r: any(r[k] for k in ("board_audit_committee", "board_risk_committee", "board_tech_committee", "board_governance_committee"))),
        ("m_q", lambda r: r["freq_quarterly"]), ("m_nist", lambda r: r["fw_nist"]), ("m_assess", lambda r: r["third_party_assessor"]),
        ("m_pen", lambda r: r["pen_testing"]), ("m_table", lambda r: r["tabletop"]), ("m_irp", lambda r: r["incident_response_plan"]),
        ("m_vendor", lambda r: r["vendor_risk_program"]), ("m_train", lambda r: r["employee_training"]),
        ("m_ins", lambda r: r["cyber_insurance"]), ("m_prior", lambda r: r["prior_incident_mentioned"]),
        ("m_nomat", lambda r: r["no_material_effect_statement"])]
ML = {"m_ciso": ["names a CISO", "指明 CISO"], "m_comm": ["names a board committee", "指明董事会委员会"],
      "m_q": ["quarterly board briefings", "每季度向董事会汇报"], "m_nist": ["NIST", "NIST 框架"],
      "m_assess": ["outside assessors", "外部评估机构"], "m_pen": ["penetration testing", "渗透测试"],
      "m_table": ["tabletop exercises", "桌面演练"], "m_irp": ["an incident response plan", "事件响应计划"],
      "m_vendor": ["third-party risk", "第三方风险管理"], "m_train": ["employee training", "员工培训"],
      "m_ins": ["cyber insurance", "网络安全保险"], "m_prior": ["a past incident", "过往事件"],
      "m_nomat": ["the “no material effect” sentence", "“未产生重大影响”表述"]}
B = lambda p: {"en": p[0], "zh": p[1]} if isinstance(p, (list, tuple)) else p
D = lambda s: dt.date.fromisoformat(s[:10])
def fen(s): d = D(s); return f"{d.day} {d.strftime('%b')} {d.year}"
def fzh(s): d = D(s); return f"{d.year}年{d.month}月{d.day}日"
def fd(s): return {"en": fen(s), "zh": fzh(s)}
def pkey(form, date): return ("k" if form.startswith("10-K") else "q") + date[2:4] + date[5:7] + date[8:10]
def listjoin(xs, lang):
    if lang == "zh": return "、".join(xs)
    return xs[0] if len(xs) == 1 else ", ".join(xs[:-1]) + " and " + xs[-1]

def build(cid):
    meta = json.load(open(os.path.join(CASES, cid, "meta.json"), encoding="utf-8"))
    C = json.load(open(os.path.join(CONTENT, cid + ".json"), encoding="utf-8"))
    tk = meta["ticker"]; issues = ISSUES.setdefault(cid, [])
    man = MANUAL.get(cid)
    for fl in FLAGS:   # reviewed flags replace the pipeline's
        if fl["incident_id"] != meta["incident_id"]: continue
        if fl["level"] == "event": meta[fl["field"]] = fl["manual_value"] == "True"; meta[fl["field"] + "_basis"] = fl["basis"]
        else:
            for r in meta["item1c"]:
                if r["accession"] == fl["accession"]: r[fl["field"]] = fl["manual_value"] == "True"
    if man:   # per-filing manual code, matched by URL; filings in between keep the pipeline code
        for f in meta["filings_8k"]:
            if f["url"] == man["first_105_url"]: f["mat"] = man["first_105_code"]
            elif f["url"] == man["last_url"]: f["mat"] = man["last_code"]
    src, sources, T = {}, [], []
    # 8-K filings that make up the incident
    for f in meta["filings_8k"]:
        k = f"k8_{f['n']}"; src[k] = f["url"]
        lab = f"{f['form']} · "
        sources.append({"src": k, "label": {"en": lab + fen(f["date"]), "zh": lab + fzh(f["date"])}})
        dflt = (["Item 1.05 report", "Item 1.05 报告"] if not f["amend"] else ["Amendment to the Item 1.05 report", "Item 1.05 报告的修订"])
        T.append({"d": f["date"], "lane": 0, "src": k, "label": f["form"], "desc": B(C.get("tl", {}).get(k, dflt)), "mat": True})
    for f in meta.get("other_8k", []):
        k = f"x8_{f['n']}"
        if k in C.get("drop", []): continue
        src[k] = f["url"]
        sources.append({"src": k, "label": {"en": f"8-K (Item {f['items'].split(',')[0]}) · " + fen(f["date"]), "zh": f"8-K（Item {f['items'].split(',')[0]}）· " + fzh(f["date"])}})
        T.append({"d": f["date"], "lane": 0, "src": k, "label": "8-K", "desc": B(C.get("tl", {}).get(k, ["Other 8-K about the incident", "关于该事件的其他 8-K"]))})
    for f in C.get("extra_8k", []):   # related 8-Ks found by hand (outside the gather window)
        k = f["key"]; src[k] = f["url"]; it = f["items"]
        sources.append({"src": k, "label": {"en": f"8-K (Item {it}) · " + fen(f["date"]), "zh": f"8-K（Item {it}）· " + fzh(f["date"])}})
        T.append({"d": f["date"], "lane": 0, "src": k, "label": "8-K", "desc": B(f["desc"])})
        meta.setdefault("other_8k", []).append({"n": int(k.split("_")[1]), "date": f["date"], "url": f["url"], "items": it, "form": "8-K"})
    first, last8 = meta["filings_8k"][0]["date"], meta["filings_8k"][-1]["date"]
    horizon = (D(last8) + dt.timedelta(days=C.get("horizon_days", 560))).isoformat()
    y1c = {r["filing_date"]: r for r in meta["item1c"]}
    for p in meta["periodic"]:
        k = pkey(p["form"], p["date"])
        keep = p["pre"] or k in C.get("tl", {}) or (p["date"] <= horizon and (p["form"].startswith("10-K") or p["hits"] > 0))
        if k in C.get("drop", []) or not keep: continue
        src[k] = p["url"]
        per = D(p["period"]) if p.get("period") else None
        qn = (per.month - 1) // 3 + 1 if per else 0
        if p["form"].startswith("10-K"):
            lab = {"en": f"10-K FY{per.year}", "zh": f"10-K {per.year} 财年"}
            dflt = ["Last annual report before the incident (Item 1C)", "事发前最后一份年报（Item 1C）"] if p["pre"] else ["Annual report (Item 1C)", "年报（Item 1C）"]
        else:
            lab = {"en": f"10-Q Q{qn} {per.year}", "zh": f"10-Q {per.year} 年 Q{qn}"}
            dflt = [f"Quarterly report for the period ended {fen(p['period'])}", f"截至 {fzh(p['period'])} 的季度报告"]
        sources.append({"src": k, "label": lab})
        short = f"10-K {per.year}" if p["form"].startswith("10-K") else f"10-Q Q{qn} {per.year}"
        T.append({"d": p["date"], "lane": 1, "src": k, "label": lab, "short": short.rsplit(" ", 1)[0] if not p["form"].startswith("10-K") else short,
                  "desc": B(C.get("tl", {}).get(k, dflt)), "mat": False})
    T.sort(key=lambda t: t["d"])
    # materiality bands, one per 8-K
    f8 = meta["filings_8k"]; bands = []
    after = [p["date"] for p in meta["periodic"] if not p["pre"] and p["date"] > last8 and pkey(p["form"], p["date"]) in src]
    for i, f in enumerate(f8):
        to = f8[i + 1]["date"] if i + 1 < len(f8) else (after[0] if after else (D(last8) + dt.timedelta(days=45)).isoformat())
        if to <= f["date"]: to = (D(f["date"]) + dt.timedelta(days=10)).isoformat()
        mo = C.get("mat", {}).get(f"k8_{f['n']}")
        txt = mo["text"] if isinstance(mo, dict) else (mo or MAT[f["mat"]])
        tone = (mo.get("tone") if isinstance(mo, dict) else None) or ("material" if f["mat"] == "material" else None)
        b = {"from": f["date"], "to": to, "text": B(txt)}
        if tone: b["tone"] = tone
        bands.append(b)
    # Item 1C matrix
    years, rows = [], []
    lead = {"k": "m_lead", "v": [], "how": "rule"}; rep = {"k": "m_rep", "v": [], "how": "rule"}
    rs = sorted(meta["item1c"], key=lambda r: r["filing_date"])
    for r in rs:
        k = pkey("10-K", r["filing_date"])
        if k not in src:
            src[k] = r.get("url")
            fy = (r.get("report_date") or str(int(r["filing_date"][:4]) - 1))[:4]
            sources.append({"src": k, "label": {"en": f"10-K FY{fy}", "zh": f"10-K {fy} 财年"}})
        fy = (r.get("report_date") or str(int(r["filing_date"][:4]) - 1))[:4]
        years.append({"fy": fy, "filed": r["filing_date"], "words": int(r["words"]) if r.get("words") == r.get("words") and r.get("words") is not None else None, "src": k})
        lead["v"].append(LEAD.get(r["lead_role"], r["lead_role"])); rep["v"].append(REP.get(r["reports_to"], r["reports_to"]))
    rows = [lead, rep] + [{"k": k, "v": [bool(fn(r)) for r in rs], "how": "rule"} for k, fn in ROWS]
    pre = [r for r in rs if r["filing_date"] < first]; post = [r for r in rs if r["filing_date"] >= first]
    # sources sorted by date-ish order: 8-K first, then periodic by date
    order = {s["src"]: i for i, s in enumerate(sources)}
    def sdate(s):
        k = s["src"]
        if k.startswith(("k8_", "x8_")):
            n = int(k.split("_")[1]); lst = meta["filings_8k"] if k.startswith("k8_") else meta["other_8k"]
            return [f for f in lst if f["n"] == n][0]["date"]
        return "20" + k[1:3] + "-" + k[3:5] + "-" + k[5:7]
    sources.sort(key=lambda s: (sdate(s), order[s["src"]]))
    # automatic paragraphs
    name = C["short"]
    sec = meta["gics_sector"]; secz = SECTOR.get(sec, sec)
    if pre:
        r = pre[-1]; k = pkey("10-K", r["filing_date"])
        lv = LEAD.get(r["lead_role"], r["lead_role"]); lve = VTXT.get(lv, [lv, lv])
        bg = [f"Its last annual report before the incident, the 10-K filed on {fen(r['filing_date'])}, gave Item 1C {int(r['words']):,} words; the security lead it named was {lve[0]}. <a data-src=\"{k}\"></a>",
              f"事发前最后一份年报（{fzh(r['filing_date'])} 提交的 10-K）的 Item 1C 共 {int(r['words']):,} 词，指明的安全负责人为{lve[1]}。<a data-src=\"{k}\"></a>"]
    else:
        bg = ["This project’s data holds no Item 1C from an annual report filed before the incident.",
              "本项目的数据中没有事发前年报的 Item 1C。"]
        issues.append("no pre-incident Item 1C in the data")
    intro = [f"{name[0]} is in the {sec} sector{' and in the S&amp;P 500' if meta['in_sp500'] else ''}. " + bg[0],
             f"{name[1]}{' ' if name[1][-1].isascii() else ''}属于{secz}行业{'，是标普 500 成分股' if meta['in_sp500'] else ''}。" + bg[1]]
    # Item 1C change paragraph
    if pre and post:
        a, z = pre[-1], post[-1]
        chg_on = [k for k, fn in ROWS if not fn(a) and fn(z)]; chg_off = [k for k, fn in ROWS if fn(a) and not fn(z)]
        wa, wz = int(a["words"]), int(z["words"])
        e = [f"Between the 10-K filed on {fen(a['filing_date'])} and the one filed on {fen(z['filing_date'])}, Item 1C went from {wa:,} to {wz:,} words."]
        zz = [f"从 {fzh(a['filing_date'])} 提交的 10-K 到 {fzh(z['filing_date'])} 提交的 10-K，Item 1C 从 {wa:,} 词变为 {wz:,} 词。"]
        if chg_on: e.append(f"The rule coding finds new mentions of {listjoin([ML[k][0] for k in chg_on], 'en')}."); zz.append(f"规则编码显示新增提及：{listjoin([ML[k][1] for k in chg_on], 'zh')}。")
        if chg_off: e.append(f"It no longer finds {listjoin([ML[k][0] for k in chg_off], 'en')}."); zz.append(f"不再检出：{listjoin([ML[k][1] for k in chg_off], 'zh')}。")
        if not chg_on and not chg_off: e.append("The rule-coded items did not change."); zz.append("规则编码的各项没有变化。")
        if a["lead_role"] != z["lead_role"]:
            la, lz = VTXT.get(LEAD.get(a["lead_role"], ""), [a["lead_role"]] * 2), VTXT.get(LEAD.get(z["lead_role"], ""), [z["lead_role"]] * 2)
            e.append(f"The named security lead changed from {la[0]} to {lz[0]}."); zz.append(f"指明的安全负责人从{la[1]}变为{lz[1]}。")
        if z["prior_incident_mentioned"]: e.append("The later Item 1C mentions a past incident."); zz.append("后一份 Item 1C 提到了过往事件。")
        else: e.append("The later Item 1C does not, by the rule coding, mention a past incident."); zz.append("按规则编码，后一份 Item 1C 没有提到过往事件。")
        i1c = [" ".join(e), "".join(zz)]
    elif post:
        i1c = ["Only annual reports filed after the incident are in the data, so there is no before-and-after comparison.", "数据中只有事发后的年报，因此无法做事发前后对比。"]
    else:
        i1c = ["No annual report filed after the incident is in the data yet, so the matrix shows only the years before it.", "数据中还没有事发后提交的年报，因此矩阵只显示事发前的年份。"]
        issues.append("no post-incident Item 1C yet")
    day0 = C.get("day0") or first
    story = [
        {"ex": "timeline", "k": ["Background", "背景"], "h": C["bg_h"], "ps": [intro] + C.get("bg", [])},
        {"ex": "timeline", "k": ["What happened", "经过"], "h": C["what_h"], "ps": C["what"]},
        {"ex": "timeline", "focus": "mat", "k": ["Materiality wording", "重大性措辞"], "h": C["mat_h"], "ps": C.get("mat_ps", []),
         "quotes": [{"src": q["src"], "text": q["text"], "gl": B(q["gl"]), "cite": next(s["label"] for s in sources if s["src"] == q["src"])} for q in C.get("quotes", [])],
         "after": C.get("mat_after", [])},
        {"ex": "cost" if C.get("cost") else "timeline", "k": ["Outcome", "结果"], "h": C["out_h"], "ps": C["out"]},
        {"ex": "matrix", "k": ["Item 1C before and after", "事发前后的 Item 1C"], "h": C.get("i1c_h", ["What the annual report said about governance", "年报里的治理表述"]), "ps": [i1c] + C.get("i1c", [])},
    ]
    def conv(x):
        if isinstance(x, list) and len(x) == 2 and all(isinstance(v, str) for v in x): return B(x)
        if isinstance(x, list): return [conv(v) for v in x]
        if isinstance(x, dict): return {k: conv(v) for k, v in x.items()}
        return x
    story = conv(story)
    for s in story:   # labels stay as dicts
        pass
    mf, ml = meta["materiality_first"], meta["materiality_last"]
    inc_rows = []
    if C.get("day0"): inc_rows.append([C.get("day0_label", ["Detected", "发现日期"]), fd(C["day0"])])
    inc_rows.append([["First 8-K", "首份 8-K"], fd(first)])
    if C.get("day0"): inc_rows.append([["Days to 8-K", "提交用时（天）"], str((D(first) - D(C["day0"])).days)])
    inc_rows.append([["8-K/A filed", "8-K/A 份数"], str(sum(1 for f in f8 if f["amend"]))])
    arrow = lambda W, a, b, i: f"{W[a][i]} → {W[b][i]}" if a != b else W[a][i]
    if man:
        hf, hl, ff, fl = man["first_105_code"], man["last_code"], man["financial_first"], man["financial_last"]
        inc_rows.append([["Materiality (hand-coded)", "重大性（人工编码）"], {"en": arrow(MATW, hf, hl, 0), "zh": arrow(MATW, hf, hl, 1)}])
        inc_rows.append([["Financial effect", "财务影响"], {"en": arrow(FINW, ff, fl, 0), "zh": arrow(FINW, ff, fl, 1)}])
    inc_rows.append([["Automatic code" if man else "Pipeline code", "自动编码" if man else "流水线编码"], {"en": arrow(MATW, mf, ml, 0), "zh": arrow(MATW, mf, ml, 1)}])
    ran_lab = ["ransomware*", "勒索软件*"] if meta.get("mentions_ransomware_basis") == "inferred_from_description" else ["ransomware", "勒索软件"]
    tags = [x for x, f in ((ran_lab, meta["mentions_ransomware"]), (["operations disrupted", "运营中断"], meta["operational_disruption"]),
                           (["data taken", "数据被窃取"], meta["data_exfiltration"]), (["third party involved", "涉及第三方"], meta["third_party_involved"])) if f]
    inc_rows.append([["Flags", "标记"], {"en": ", ".join(t[0] for t in tags) or "none", "zh": "、".join(t[1] for t in tags) or "无"}])
    if meta.get("mentions_ransomware_basis") == "inferred_from_description":
        inc_rows.append([["* Note", "* 注"], {"en": "Ransomware is inferred from the description; the company does not use the word “ransomware”.",
                                             "zh": "依据描述推断，公司未使用 ransomware 一词。"}])
    rail = [
        {"h": ["Company", "公司"], "rows": [[["Ticker", "代码"], tk], [["Name", "名称"], name], ["CIK", meta["cik"]], [["Sector", "行业"], [sec, secz]], [["S&amp;P 500", "标普 500"], ["Yes", "是"] if meta["in_sp500"] else ["No", "否"]]]},
        {"h": ["Incident", "事件"], "rows": inc_rows},
    ]
    C["figs"] = [f for f in C.get("figs", []) if not (C.get("day0") and f[0][0].startswith("Days") and "8-K/A" not in f[0][0])]
    if C.get("figs"):
        rail.append({"h": ["Key figures", "关键数字"], "rows": [[f[0], [f[1], f[2]]] for f in C["figs"]]})
    if pre:
        r = pre[-1]
        rail.append({"h": ["Item 1C before the incident", "事发前的 Item 1C"], "rows": [
            [["Security lead", "安全负责人"], LEAD.get(r["lead_role"], r["lead_role"]) if r["lead_role"] not in LEAD else VTXT[LEAD[r["lead_role"]]]],
            [["Reports to", "汇报对象"], r["reports_to"] if r["reports_to"] not in REP else VTXT[REP[r["reports_to"]]]],
            [["Words", "词数"], f"{int(r['words']):,}"]]})
    def railconv(rows):
        out = []
        for r in rows:
            lab, v = r
            lab = B(lab) if isinstance(lab, list) else lab
            if isinstance(v, list) and len(v) == 2 and isinstance(v[1], str) and v[1] in src and isinstance(v[0], list):
                v = [B(v[0]), v[1]]
            elif isinstance(v, list) and len(v) == 2 and all(isinstance(x, str) for x in v):
                v = B(v)
            out.append([lab, v])
        return out
    rail = [{"h": B(g["h"]), "rows": railconv(g["rows"])} for g in rail]
    notes = C.get("notes")
    issues.extend(C.get("issues", []))
    d = {
        "id": cid, "ticker": tk, "deep": False, "company": meta["company"], "cik": meta["cik"],
        "short": B(name), "sector": sec, "sp500": bool(meta["in_sp500"]),
        "day0": day0, "day0_is_filing": not C.get("day0"), "filed": first, "src": src,
        "eyebrow": {"en": f"Case · Item 1.05 incident · {sec}", "zh": f"案例 · Item 1.05 事件 · {secz}"},
        "h1": B(C["h1"]), "dek": B(C["dek"]),
        "ex": {"timeline": {"title": B(C.get("tl_title", [f"{len(f8)} Item 1.05 {plural(len(f8), 'filing')} and the reports that followed", f"{len(f8)} 份 Item 1.05 申报及其后的定期报告"]))},
               "matrix": {"title": B(C.get("mx_title", [f"Item 1C across {count(len(years), 'annual report')}", f"{len(years)} 份年报中的 Item 1C"]))}},
        "timeline": T, "materiality": bands,
        "item1c": {"years": years, "rows": rows if years else [], "empty": {"en": "No Item 1C in the data for this company.", "zh": "数据中没有该公司的 Item 1C。"}},
        "story": story, "rail": rail, "sources": sources,
    }
    if C.get("zoom"): d["zoom"] = C["zoom"]
    if C.get("cost"): d["cost"] = conv(C["cost"]); d["ex"]["cost"] = {"title": B(C["cost_title"]), "src": B(C["cost_src"])}
    if notes: d["notes"] = B(notes)
    # every data-src used must exist
    blob = json.dumps(d, ensure_ascii=False)
    for k in set(re.findall(r'data-src=\\"([^\\"]+)\\"', blob) + re.findall(r"data-src='([^']+)'", blob)):
        if k not in src: raise SystemExit(f"{cid}: unknown src key {k} (have {sorted(src)})")
    for q in C.get("quotes", []):
        if q["src"] not in src: raise SystemExit(f"{cid}: quote src {q['src']}")
    json.dump(d, open(os.path.join(OUT, cid + ".json"), "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
    return len(blob)

if __name__ == "__main__":
    ids = sys.argv[1:] or sorted(f[:-5] for f in os.listdir(CONTENT) if f.endswith(".json"))
    for i in ids:
        print(i, build(i))
    json.dump(ISSUES, open(ISSUES_OUT, "w", encoding="utf-8"), indent=1)
