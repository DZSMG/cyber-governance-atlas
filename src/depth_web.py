"""Depth blocks for the web data (2026-12-12): intervals, adjusted gaps, year-to-year change, recommendation register.

Reads the *_v3.csv tables written by scripts/depth_step1.py, depth_step2.py and depth_step3_baseline.py and returns
compact structures for web/data/site.json ("unc", "gaps", "change", "mech") and web/data/register.json.
Descriptive only: no causal reading, no forecasts, no investment advice.
"""
import math

import pandas as pd

from src import config

OUT = config.DATA / "output" / "russell3000"
GROUP = {"All latest-year filings": "a", "Large (top 200)": "L", "Mid (201-1000)": "M", "Small (1001+)": "S"}


def _n(x, nd=1):
    try:
        x = float(x)
    except (TypeError, ValueError):
        return None
    return None if math.isnan(x) else round(x, nd)


def available():
    return all((OUT / f).exists() for f in ("uncertainty_v3.csv", "adjusted_gaps_v3.csv", "change_vs_noise_v3.csv",
                                           "mechanical_checks_v3.csv", "retest_baseline_v3.csv"))


def depth(skip=()):
    """skip: feature keys not reported (tier removed)."""
    u = pd.read_csv(OUT / "uncertainty_v3.csv")
    unc = {}
    for r in u.itertuples(index=False):
        if r.feature in skip:
            continue
        unc.setdefault(r.feature, {})[GROUP[r.group]] = [_n(r.raw_pct), _n(r.raw_lo), _n(r.raw_hi), _n(r.corrected_pct),
                                                         _n(r.corr_lo), _n(r.corr_hi)]
    g = pd.read_csv(OUT / "adjusted_gaps_v3.csv")
    raw_m, adj_m = {"L": "size_only (raw)", "M": "size_only (raw)", "R": "regulated only (raw)"}, \
        {"L": "size + sector FE", "M": "size + sector FE", "R": "regulated + size + sector FE"}
    gaps = []
    for c, prefix in (("L", "Large"), ("M", "Mid"), ("R", "regulated")):
        sub = g[g.contrast.str.startswith(prefix)]
        for f in sub.feature.unique():
            if f in skip:
                continue
            a = sub[(sub.feature == f) & (sub.model == adj_m[c])].iloc[0]
            b = sub[(sub.feature == f) & (sub.model == raw_m[c])].iloc[0]
            gaps.append({"f": f, "c": c, "raw": _n(b.diff_pp), "adj": _n(a.diff_pp), "lo": _n(a.lo), "hi": _n(a.hi)})
    ch = pd.read_csv(OUT / "change_vs_noise_v3.csv")
    ident = [c for c in ch.columns if c.startswith("pair_flip_rate_near_identical")][0]
    change = [{"f": r["feature"], "y1": _n(r["pct_Y1"]), "y3": _n(r["pct_Y3"]), "net": _n(r["net_pp"]), "lo": _n(r["net_lo"]),
               "hi": _n(r["net_hi"]), "add": int(r["added"]), "drop": int(r["dropped"]), "fi": _n(r[ident], 2),
               "fo": _n(r["pair_flip_rate_other_text"], 2)}
              for _, r in ch.iterrows() if r["feature"] not in skip]
    m = pd.read_csv(OUT / "mechanical_checks_v3.csv")
    val = lambda s, nd=1: _n(m[m.metric.str.contains(s, regex=False)].value.iloc[0], nd)
    mech = {"self95": val("yoy_similarity > 0.95"), "peer80": val("max_peer_similarity > 0.80"),
            "overlap": val("nearest peer is also"), "len_grow": val("words grew > 20%", 2), "len_flat": val("|delta words| < 5%", 2),
            "n_ident": int(ch["n_pairs_near_identical"].iloc[0]), "n_other": int(ch["n_pairs_other"].iloc[0]),
            "n_panel": int(ch["n_companies"].iloc[0]), "tercile_lo": _n(m[m.metric.str.contains("same size-tercile")].value.min()),
            "tercile_hi": _n(m[m.metric.str.contains("same size-tercile")].value.max())}
    return {"unc": unc, "gaps": gaps, "change": change, "mech": mech}


# ---------------------------------------------------------------- recommendation register
# base: (metric substring, group substring, key, unit); labels come from LABELS below
READERS = {
    "co": {"en": "Companies (boards, CISOs)", "zh": "公司（董事会、CISO）"},
    "rd": {"en": "Readers (investors, customers, insurers)", "zh": "读者（投资者、客户、保险机构）"},
    "rg": {"en": "Regulators and standard setters", "zh": "监管者与准则制定者"},
    "rs": {"en": "Researchers and raters", "zh": "研究者与评级机构"},
    "ev": {"en": "Incident filers (observation only)", "zh": "事件披露公司（仅观察）"},
}
REGISTER = [
    {"id": "R1", "who": "co", "p": 1,
     "act": {"en": "State who the security lead reports to.", "zh": "写明安全负责人向谁汇报。"},
     "base": [("reports_to_disclosed share", "Small", "b_small", "%"), ("reports_to_disclosed share", "All", "b_all", "%"),
              ("reports_to_disclosed: Large minus Small", "", "b_gap_l", "pp")],
     "chk": {"en": "Re-measure the small-company share next year with the same frozen rules.", "zh": "下一年用同一冻结规则重测小公司比例。"},
     "wrong": {"en": "The adjusted size gap includes 0, or accuracy on a fresh 50-filing sample falls below 0.80.",
               "zh": "扣除行业后规模差距的区间含 0，或新抽 50 份申报的准确率低于 0.80。"}},
    {"id": "R2", "who": "co", "p": 2,
     "act": {"en": "Replace “reports to the board periodically” with a stated frequency.", "zh": "把“定期向董事会汇报”改成写明频率。"},
     "base": [("periodic_unspecified", "All", "b_periodic", "%"), ("quarterly_or_more", "All", "b_quarterly", "%")],
     "chk": {"en": "Share saying only “periodically” falls, with an interval that excludes 0.", "zh": "只说“定期”的占比下降，且区间排除 0。"},
     "wrong": {"en": "The share does not move.", "zh": "占比不变。"}},
    {"id": "R3", "who": "co", "p": 1,
     "act": {"en": "Name the accountable lead role and the leader’s experience. Disclosure is not the same as having the role.",
             "zh": "写明牵头岗位和领导人经验。披露不等于设有该岗位。"},
     "base": [("has_ciso share", "Small", "b_ciso_s", "%"), ("has_ciso: Large minus Small", "", "b_gap_l", "pp"),
              ("discloses_leader_experience share", "Small", "b_exp_s", "%"), ("discloses_leader_experience: Large minus Small", "", "b_gap_l", "pp")],
     "chk": {"en": "Re-measure the small-company shares next year.", "zh": "下一年重测小公司比例。"},
     "wrong": {"en": "The adjusted size gap includes 0.", "zh": "扣除行业后规模差距的区间含 0。"}},
    {"id": "R4", "who": "co", "p": 2,
     "act": {"en": "Describe tabletop exercises as done, when, and with whom, not as “regular”.", "zh": "把桌面演练写成做过、何时、谁参与，不用“定期”。"},
     "base": [("tabletop share", "Small", "b_small", "%"), ("tabletop: Large minus Small", "", "b_gap_l", "pp")],
     "chk": {"en": "As R1. Report the filing-length change alongside.", "zh": "同 R1，并同时报告篇幅变化。"},
     "wrong": {"en": "The share rises only where filings also got longer.", "zh": "占比上升只出现在篇幅同时变长的公司。"}},
    {"id": "R5", "who": "rd", "p": 1,
     "act": {"en": "Read four fields: who is the CISO, to whom they report, how often the board hears, and whether exercises happened. Do not compare length or checklists.",
             "zh": "读四个字段：谁是 CISO、向谁汇报、董事会多久听一次、有没有演练。不要比较篇幅或勾选项。"},
     "base": [("employee_training: Large minus Small", "", "b_gap_l", "pp"), ("incident_response_plan: Large minus Small", "", "b_gap_l", "pp"),
              ("board_audit_committee: Large minus Small", "", "b_gap_l", "pp")],
     "chk": {"en": "A reading method; nothing to re-measure.", "zh": "是阅读方法，无需重测。"},
     "wrong": {"en": "These basic items later show a size gap whose interval excludes 0.", "zh": "这些基础项日后出现区间排除 0 的规模差距。"}},
    {"id": "R6", "who": "rd", "p": 1,
     "act": {"en": "Do not rank companies on the maturity score. Compare within a size band.", "zh": "不要用成熟度分数给公司排名，只在同规模档内比较。"},
     "base": [("same size-tercile", "", "b_terc", "%")],
     "chk": {"en": "Recompute agreement with the alternative scores.", "zh": "重算与替代分数的一致率。"},
     "wrong": {"en": "Agreement with the alternatives rises above 90%.", "zh": "与替代分数的一致率升到 90% 以上。"}},
    {"id": "R7", "who": "rs", "p": 1,
     "act": {"en": "Adjust for size and sector before comparing regulated industries.", "zh": "比较监管行业前先扣除规模和行业。"},
     "base": [("board_risk_committee: regulated", "", "b_gap_r", "pp")],
     "chk": {"en": "Publish the adjusted gap next to the raw one.", "zh": "发布时把扣除后的差距放在原始差距旁边。"},
     "wrong": {"en": "Adjusting for sub-industry too brings the gap to 0.", "zh": "再扣除细分行业后差距为 0。"}},
    {"id": "R8", "who": "rg", "p": 2,
     "act": {"en": "For machine-readable comparison, consider graded or numeric fields instead of yes-or-no tags, and weigh the burden on small filers.",
             "zh": "机读比较可考虑分级或数量字段，不用是/否标签，并权衡对小公司的披露负担。"},
     "base": [("XBRL flag true share (%): CybersecurityRiskManagementProcessesIntegratedFlag", "", "b_flag", "%"),
              ("MateriallyAffected", "", "b_flag_mat", "%")],
     "chk": {"en": "Share of “yes” per tag next year.", "zh": "下一年各标签“是”的占比。"},
     "wrong": {"en": "A new tag is still above 95% yes, so it separates no one.", "zh": "新标签仍超过 95% 为“是”，无法区分公司。"}},
    {"id": "R9", "who": "rs", "p": 1,
     "act": {"en": "Publish coding rules and a labelled sample, and report sensitivity and specificity, not only F1.",
             "zh": "公开编码规则和标注样本，并报告灵敏度和特异度，不只报 F1。"},
     "base": [("third_party_assessor specificity", "", "b_spec", "")],
     "chk": {"en": "An independent re-labelling of a fresh sample.", "zh": "对新样本做独立复标。"},
     "wrong": {"en": "Independent agreement is below 0.80.", "zh": "独立复标的一致率低于 0.80。"}},
    {"id": "R10", "who": "ev", "p": 3,
     "act": {"en": "State the materiality determination (made or not yet made) in the first Item 1.05 filing.", "zh": "首份 Item 1.05 写明重大性认定状态（已认定或尚未认定）。"},
     "base": [("materiality 'undetermined'", "", "b_undet", "%")],
     "chk": {"en": "Counts with exact intervals for new filings.", "zh": "新申报报计数和精确区间。"},
     "wrong": {"en": "The interval keeps containing today’s value.", "zh": "区间仍包含现值。"}},
    {"id": "R11", "who": "ev", "p": 3,
     "act": {"en": "After an incident, update the governance text.", "zh": "事件之后同步更新治理叙述。"},
     "base": [("10-Ks filed before", "", "b_before", "%"), ("10-Ks filed after", "", "b_after", "%")],
     "chk": {"en": "Not re-measured: only 14 companies have a filing before and after.", "zh": "不重测：前后都有 10-K 的只有 14 家。"},
     "wrong": {"en": "Observation only; no action is recommended.", "zh": "仅观察，不建议行动。"}},
]
BASE_LABEL = {
    "b_small": ("Small companies", "小公司"), "b_all": ("All companies", "全部公司"),
    "b_gap_l": ("Large minus small, after sector", "大盘减小盘，扣除行业后"), "b_gap_r": ("Regulated minus not, after size and sector", "监管减非监管，扣除规模和行业后"),
    "b_periodic": ("Only “periodically”", "只说“定期”"), "b_quarterly": ("Quarterly or more", "至少每季度"),
    "b_ciso_s": ("Names a CISO, small", "指明 CISO，小公司"), "b_exp_s": ("Leader experience, small", "领导人经验，小公司"),
    "b_terc": ("Same size third as the score, alternatives", "与分数同一档，替代算法"), "b_flag": ("Tag “yes” (integrated processes)", "标签“是”（流程整合）"),
    "b_flag_mat": ("Tag “yes” (materially affected)", "标签“是”（重大影响）"), "b_spec": ("Outside-assessor rule specificity (dropped)", "外部评估规则特异度（已不报告）"),
    "b_undet": ("Not stated in first filing", "首份申报未说明"), "b_before": ("10-Ks before, mention an incident", "事件前 10-K 提及"),
    "b_after": ("10-Ks after, mention an incident", "事件后 10-K 提及"),
}
RULE_TEXT = {
    "en": {"h": "Recommendation register", "p": "What each reader could do with these findings, how it would be checked next year, and what would show it wrong. These are reading and disclosure suggestions drawn from description. They do not say disclosure changes outcomes, and they are not investment advice.",
           "p1": "P1: conclusive rule, gap interval excludes 0 after adjusting for size and sector, and the action is only to state a fact. P2: needs an organisational change, or the gap is under 5 points. P3: observation only.",
           "rt": "Re-measurement: with next year’s filings, same frozen rules, a change counts as “moved” only if its 95% interval excludes 0 and it exceeds the flip rate seen in near-identical texts. Moving does not show the suggestion worked, and longer filings also list more practices.",
           "chk": "Check", "wrong": "Would be wrong if", "base": "Baseline (95% interval)", "obs": "Observation, no action recommended"},
    "zh": {"h": "建议登记表", "p": "各类读者可以用这些发现做什么、下一年怎么核验、什么结果会证明它不成立。这些是根据描述得出的阅读和披露建议，不说明披露会改变结果，也不是投资建议。",
           "p1": "P1：结论级规则，扣除规模和行业后差距区间排除 0，且动作只是把事实写明。P2：需要组织变更，或差距小于 5 个点。P3：仅观察。",
           "rt": "重测：用下一年的申报、同一冻结规则，只有变化的 95% 区间排除 0、且大于相似文本的翻转率，才算“动了”。动了不说明建议有效，申报变长也会多列做法。",
           "chk": "核验", "wrong": "什么情况说明不成立", "base": "基线（95% 区间）", "obs": "观察，不建议行动"},
}


def register():
    b = pd.read_csv(OUT / "retest_baseline_v3.csv")
    items = []
    for r in REGISTER:
        rows = b[b.rec_id == r["id"]]
        base = []
        for metric, group, key, unit in r["base"]:
            sel = rows[rows.metric.str.contains(metric, regex=False)]
            if group:
                sel = sel[sel.group.str.contains(group, regex=False)]
            if sel.empty:
                continue
            for _, x in sel.iterrows():
                lab = BASE_LABEL[key]
                feat = x.metric.split(":")[0].replace(" share (%)", "")
                if r["id"] == "R6":
                    sx = {"S1": ("checklist score", "清单分数"), "S2": ("organisation + process score", "组织+流程分数"),
                          "S3": ("first principal component", "第一主成分")}[x.metric.split()[0]]
                    lab = (lab[0].replace("alternatives", sx[0]), lab[1].replace("替代算法", sx[1]))
                gap_row = r["id"] in ("R3", "R5") and key == "b_gap_l"
                base.append({"k": key, "en": lab[0], "zh": lab[1], "v": _n(x.baseline, 3 if unit == "" else 1), "lo": _n(x.lo), "hi": _n(x.hi), "u": unit,
                             "f": feat if gap_row else None})
        items.append({"id": r["id"], "who": r["who"], "p": r["p"], "act": r["act"], "chk": r["chk"], "wrong": r["wrong"], "base": base})
    return {"readers": READERS, "text": RULE_TEXT, "items": items}
