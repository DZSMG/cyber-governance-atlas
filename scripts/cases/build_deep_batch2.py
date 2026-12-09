"""python -I scripts/cases/build_deep_batch2.py [ID ...]

Deep modules for batch 2, one case per round (PRU first; COR, DBX, BDN, SAH, HAL after approval). Same template and
builder as scripts/cases/build_deep_batch1.py (DESIGN.md §7B.9-10): this file only holds the per-case content and
reuses build_deep_batch1.build(). Run after scripts/cases/merge_price.py; idempotent; backs up each case once to
web/_backup/<ID>_20261208_pre_deep.json. Quotes are checked verbatim by scripts/cases/verify_quotes.py and
tests/test_deep_batch2.py.
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import build_deep_batch1 as b1  # noqa: E402

B, Q, OBS, NO_COST = b1.B, b1.Q, b1.OBS, b1.NO_COST

DEEP = {}
# Per-case corrections to existing timeline descriptions: {(date, src): desc}.
TIMELINE_FIX = {}

# ---------------------------------------------------------------- PRU
DEEP["PRU"] = dict(
    zoom=["2024-01-25", "2024-04-04"],
    ex={
        "timeline": {
            "title": B("The amendment widened the data taken to client information; the materiality sentence stayed word for word",
                       "修订把被窃数据扩大到客户信息；重大性表述一字未改"),
            "src": B("Source: SEC EDGAR, Prudential Financial 8-K (Item 1.05) of 13 Feb 2024, 8-K/A of 21 Feb 2024 and 10-K filings for fiscal 2022–2024. The left panel zooms into late Jan – early Apr 2024.",
                     "来源：SEC EDGAR，保德信金融 2024年2月13日 8-K（Item 1.05）、2024年2月21日 8-K/A、2022 至 2024 财年 10-K。左侧面板放大显示 2024年1月下旬至4月上旬。"),
        },
        "matrix": {
            "title": B("Every Item 1C since the incident mentions it, yet the rule-coded “prior incident” and “no material effect” rows stay off",
                       "事发后的每份 Item 1C 都提到这次事件，但规则编码的“提及过往事件”和“无重大影响”两行始终为否"),
            "src": B("Source: Item 1C of the 10-K for fiscal 2023, 2024 and 2025, all filed after the incident. Rows are rule-coded by this project’s pipeline; the incident sentences were read by hand (see the text).",
                     "来源：2023、2024、2025 财年 10-K 的 Item 1C，均在事发后提交。各行由本项目的规则编码得出；涉及事件的句子为人工阅读原文（见正文）。"),
        },
    },
    mat_first=Q("k8_1", "As of the date of this Report, the incident has not had a material impact on the Company’s operations, and the Company has not determined the incident is reasonably likely to materially impact the Company’s financial condition or results of operations.",
                "截至本报告日，事件未对公司运营产生重大影响，公司也尚未认定事件合理可能对公司的财务状况或经营成果产生重大影响。", "8-K · 13 Feb 2024", "8-K · 2024年2月13日"),
    outcome_add=[
        B("No cost figure appears in the 8-K, the amendment, the 10-K for 2023, the 10-Qs for the first three quarters of 2024 or the first-quarter 2025 10-Q, and the 2024 results releases do not mention the incident. The later 10-Ks refer to it only in Item 1C and, for 2025, in a risk factor. <a data-src='k250213'></a> <a data-src='k260212'></a>",
          "8-K、修订、2023 财年 10-K、2024 年前三季度 10-Q 和 2025 年一季度 10-Q 中都没有成本数字，2024 年各季业绩新闻稿也未提及此事件。之后的 10-K 只在 Item 1C 以及（2025 财年）一条风险因素中提到它。<a data-src='k250213'></a> <a data-src='k260212'></a>"),
        NO_COST,
    ],
    outcome_quotes=[
        Q("k8_2", "On the basis of the investigation to date, we have not found any evidence of malware, ransomware, data destruction or alteration, or that the threat actor currently has access to our systems.",
          "根据迄今为止的调查，我们没有发现恶意软件、勒索软件、数据被破坏或篡改的证据，也没有发现攻击者目前仍能访问我们的系统。", "8-K/A · 21 Feb 2024", "8-K/A · 2024年2月21日"),
        Q("k240221", "On February 13, 2024, as amended on February 21, 2024, the Company disclosed the occurrence of a cybersecurity incident.",
          "公司于 2024年2月13日 披露发生了一起网络安全事件，并于 2024年2月21日 作出修订。", "10-K FY2023 · Item 1C", "10-K 2023 财年 · Item 1C"),
    ],
    i1c_ps=[B(
        "Item 1C first applied to the 10-K for 2023, so the data has no Item 1C from before the incident and no before-and-after comparison of practices. Read by hand, the fiscal 2023 Item 1C notes the February 2024 disclosure, which falls after the year it covers, and says that no threats materially affected the company during that year. The fiscal 2024 and 2025 versions name the incident as one the company learns from and keep the same “did not identify” sentence. The rule-coded “no material effect” row is off in all three years although that sentence is there, and the “prior incident” row is off although the incident is named. The penetration-testing row turns off after fiscal 2023; that change was not checked by hand.",
        "Item 1C 从 2023 财年 10-K 开始适用，因此数据中没有事发前的 Item 1C，也无法比较事发前后的做法。人工阅读原文：2023 财年 Item 1C 提到 2024 年 2 月的披露（发生在该财年之后），并称该年度没有网络安全威胁对公司产生重大影响；2024 和 2025 财年版本点名这次事件，称公司从中吸取经验，并保留同一句“未发现”。规则编码的“无重大影响”一行三年都为否，但这句话一直在；“提及过往事件”一行也为否，但事件已被点名。渗透测试一行在 2023 财年之后变为否，这一变化未经人工核对。")],
    i1c_quotes=[
        Q("k240221", "During the period covered by this Report, we did not identify any cybersecurity threats that have materially affected or are reasonably likely to materially affect our business strategy, results of operations, or financial condition.",
          "在本报告所涵盖的期间内，我们没有发现任何已对或合理可能对我们的业务战略、经营成果或财务状况产生重大影响的网络安全威胁。", "10-K FY2023 · Item 1C", "10-K 2023 财年 · Item 1C"),
        Q("k250213", "When we do experience cybersecurity incidents, like the cybersecurity incident we disclosed in February 2024, we aim to utilize that experience to inform and strengthen our information security program.",
          "当我们确实遭遇网络安全事件时（例如我们在 2024 年 2 月披露的那次事件），我们力求利用这些经验来完善和加强信息安全计划。", "10-K FY2024 · Item 1C", "10-K 2024 财年 · Item 1C"),
    ],
    obs=[
        OBS("Timing", "节奏",
            "The 8-K came eight days after detection, after the close on 13 February. The amendment came eight days later, before the open on 21 February, and the 10-K for 2023 followed during trading the same day.",
            "8-K 在发现后 8 天、于 2月13日收盘后提交。修订在 8 天后、2月21日开盘前提交，2023 财年 10-K 于同日交易时段提交。"),
        OBS("Wording", "措辞",
            "Both filings use the same sentence: no material impact on operations, and not determined to be reasonably likely to affect financial condition or results. The amendment widened the data taken to some client information but kept that sentence. The pipeline coded both filings as “not material”.",
            "两份申报使用同一句话：对运营没有重大影响，尚未认定合理可能影响财务状况或经营成果。修订把被窃数据扩大到部分客户信息，但保留了这句话。流水线把两份都编码为“不重大”。"),
        OBS("Cost channel", "成本渠道",
            "No filing gathered gives a cost figure, and the 2024 results releases do not mention the incident.",
            "收集到的申报中没有任何成本数字，2024 年各季业绩新闻稿也未提及此事件。"),
        OBS("Item 1C", "Item 1C",
            "All three Item 1C sections mention the incident and keep the “did not identify” sentence; the rule-coded rows for both are off in every year.",
            "三份 Item 1C 都提到这次事件并保留“未发现”一句；规则编码的相应两行每年都为否。"),
        OBS("Share price", "股价",
            "On the filing days PRU moved close to the financials ETF (−1.9% vs −1.4% on 13 February, before the 8-K; +1.1% vs +1.0% the next day; +0.3% vs +0.3% on 21 February). The largest moves came the days after results.",
            "申报日 PRU 的波动与金融 ETF 相近（2月13日 8-K 前 −1.9% 对 −1.4%；次日 +1.1% 对 +1.0%；2月21日 +0.3% 对 +0.3%）。最大的波动出现在业绩发布次日。"),
    ],
)
TIMELINE_FIX["PRU"] = {
    ("2023-02-16", "k230216"): B("Last annual report before the incident; filed before Item 1C was required",
                                 "事发前最后一份年报；提交时尚无 Item 1C 要求"),
}


# ---------------------------------------------------------------- COR
C = b1.SEC + "1140859/"
COR_LETTER = C + "000114085924000101/filename1.htm"   # Cencora's reply of 20 Jun 2024, quoting the SEC staff comment
DEEP["COR"] = dict(
    zoom=["2024-02-10", "2024-05-10"],
    src_add={"q240731": C + "000114085924000119/cor-20240630.htm", "c_sec": COR_LETTER},
    sources_add=[
        ("q240731", B("10-Q Q3 FY2024 (June quarter) · 31 Jul 2024", "10-Q 2024 财年三季度（6 月季度）· 2024年7月31日")),
        ("c_sec", B("Cencora reply to SEC staff comment (CORRESP) · 20 Jun 2024", "Cencora 回复 SEC 审阅意见（CORRESP）· 2024年6月20日")),
    ],
    source_fix={"x8_1": B("8-K/A (Item 1.05) · 31 Jul 2024", "8-K/A（Item 1.05）· 2024年7月31日"),
                "q240501": B("10-Q Q2 FY2024 (March quarter) · 1 May 2024", "10-Q 2024 财年二季度（3 月季度）· 2024年5月1日")},
    ex={
        "timeline": {
            "title": B("Materiality stayed open for 155 days, through an SEC staff query, until the 8-K/A said “not reasonably likely”",
                       "重大性悬而未决 155 天，其间 SEC 工作人员提出询问，直到 8-K/A 称“不太可能重大”"),
            "src": B("Source: SEC EDGAR, Cencora 8-K (Item 1.05) of 27 Feb 2024, 8-K/A of 31 Jul 2024, 10-Q filings for the March and June 2024 quarters, 10-K filings for fiscal 2023–2024, and Cencora’s reply of 20 Jun 2024 to an SEC staff comment. The left panel zooms into mid-Feb – early May 2024.",
                     "来源：SEC EDGAR，Cencora 2024年2月27日 8-K（Item 1.05）、2024年7月31日 8-K/A、2024 年 3 月和 6 月季度的 10-Q、2023 至 2024 财年 10-K，以及 Cencora 2024年6月20日 对 SEC 审阅意见的回复。左侧面板放大显示 2024年2月中旬至5月上旬。"),
        },
        "matrix": {
            "title": B("Only the first Item 1C names the incident; the later ones say no incident has been material, yet the rule-coded rows stay off",
                       "只有第一份 Item 1C 点名事件；之后两份称没有事件产生重大影响，但规则编码的相应行始终为否"),
            "src": B("Source: Item 1C of the 10-K for fiscal 2024, 2025 and 2026 (fiscal years end 30 September), all filed after the incident. Rows are rule-coded by this project’s pipeline; the incident sentences were read by hand (see the text).",
                     "来源：2024、2025、2026 财年 10-K 的 Item 1C（财年截至 9 月 30 日），均在事发后提交。各行由本项目的规则编码得出；涉及事件的句子为人工阅读原文（见正文）。"),
        },
    },
    mat_first=Q("k8_1", "The Company has not yet determined whether the incident is reasonably likely to materially impact the Company’s financial condition or results of operations.",
                "公司尚未确定事件是否合理可能对公司的财务状况或经营成果产生重大影响。", "8-K · 27 Feb 2024", "8-K · 2024年2月27日"),
    outcome_replace=(
        "Later 10-Qs did not discuss this incident. They did discuss about",
        "The 10-Qs for the March and June quarters say the incident’s costs were recorded in “Other, net” (see below). The March-quarter 10-Q also reports about",
        "之后的 10-Q 没有讨论这起事件，但讨论了另一起事件，即",
        "3 月和 6 月季度的 10-Q 称事件成本计入“其他净额”（见下）；10-Q 还讨论了另一起事件，即"),
    outcome_add=[
        B("No filing gives a figure for the incident itself. The 10-Qs and the 10-K say that most of “Other, net” in restructuring and other expenses related to it: $30.2 million in the quarter to March 2024, $2.8 million in the quarter to June 2024 and $33.6 million for fiscal 2024. That line also holds other items, so these are not the incident’s cost, and this page has no cost chart. The fiscal 2024 10-K dates the event to March 2024; the 8-K says Cencora learned of it on 21 February. <a data-src='q240501'></a> <a data-src='q240731'></a> <a data-src='k241126'></a>",
          "没有任何申报给出事件本身的成本数字。10-Q 和 10-K 称，“重组及其他费用”中“其他净额”的大部分与事件有关：截至 2024 年 3 月的季度 3,020 万美元，截至 2024 年 6 月的季度 280 万美元，2024 财年 3,360 万美元。这一行还包含其他项目，所以这些数字不是事件成本，本页不画成本图。2024 财年 10-K 把事件写成发生在 2024 年 3 月，而 8-K 称公司于 2 月 21 日得知。<a data-src='q240501'></a> <a data-src='q240731'></a> <a data-src='k241126'></a>"),
    ],
    outcome_quotes=[
        Q("q240501", "In connection with this event, the Company incurred costs that were recorded in Other, net in the above table. The majority of Other, net in the three and six months ended March 31, 2024 related to this cybersecurity event.",
          "公司因此事件发生的成本计入上表的“其他净额”。截至 2024年3月31日 的三个月和六个月中，“其他净额”的大部分与此次网络安全事件有关。", "10-Q · quarter to 31 Mar 2024", "10-Q · 截至 2024年3月31日 的季度"),
        Q("k241126", "In March 2024, we experienced a cybersecurity event where data from our information systems was exfiltrated.",
          "2024 年 3 月，我们发生了一起网络安全事件，信息系统中的数据被窃取。", "10-K FY2024 · MD&amp;A", "10-K 2024 财年 · MD&amp;A"),
    ],
    i1c_ps=[B(
        "Cencora’s fiscal year ends on 30 September, so its first Item 1C is in the 10-K for fiscal 2024, filed in November 2024; there is no before-and-after comparison of practices. Read by hand, the fiscal 2024 Item 1C names the February 2024 incident and repeats that it is not reasonably likely to be material. The fiscal 2025 and 2026 versions no longer name it; they say the systems have been subject to incidents in the past and that the company is not aware of any incident that has materially affected it. The rule-coded “prior incident” and “no material effect” rows are off in all three years although these sentences are there. The risk factors of each 10-K still name the February 2024 incident (fiscal 2024 and 2025 also a March 2023 incident at a foreign business unit). The NIST row turns on in fiscal 2026; that change was not checked by hand.",
        "Cencora 的财年截至 9 月 30 日，所以第一份 Item 1C 在 2024 年 11 月提交的 2024 财年 10-K 中，无法比较事发前后的做法。人工阅读原文：2024 财年 Item 1C 点名 2024 年 2 月的事件，并重申它不太可能产生重大影响；2025 和 2026 财年版本不再点名，只说系统过去曾遭遇事件，公司不知道有任何事件对其产生重大影响。规则编码的“提及过往事件”和“无重大影响”两行三年都为否，但这些句子都在。各年 10-K 的风险因素仍点名 2024 年 2 月的事件（2024、2025 财年还提到 2023 年 3 月一家海外业务单位的事件）。NIST 一行在 2026 财年变为是，这一变化未经人工核对。")],
    i1c_quotes=[
        Q("k241126", "Our information systems have been subject to cybersecurity incidents in the past, including the incident disclosed in February 2024 relating to certain exfiltrated data.",
          "我们的信息系统过去曾遭遇网络安全事件，包括 2024 年 2 月披露的涉及部分数据被窃取的事件。", "10-K FY2024 · Item 1C", "10-K 2024 财年 · Item 1C"),
        Q("k251125", "Our information systems have been subject to cybersecurity incidents in the past. To date, we are not aware of cybersecurity incidents that have materially affected or are reasonably likely to materially affect us.",
          "我们的信息系统过去曾遭遇网络安全事件。迄今为止，我们不知道有任何网络安全事件已对或合理可能对我们产生重大影响。", "10-K FY2025 · Item 1C", "10-K 2025 财年 · Item 1C"),
    ],
    obs=[
        OBS("Timing", "节奏",
            "The 8-K came six days after Cencora learned of the theft, after the close on 27 February. The 8-K/A came 155 days later, after the close on 31 July, the day of third-quarter results. In between, in June 2024, the SEC staff asked why the company had used Item 1.05 while materiality was undetermined; Cencora replied that it would amend once it had decided.",
            "8-K 在 Cencora 得知数据被窃 6 天后、于 2月27日收盘后提交。8-K/A 在 155 天后、于 7月31日（三季度业绩发布当天）收盘后提交。其间，2024 年 6 月 SEC 工作人员询问公司为何在重大性未确定时使用 Item 1.05；Cencora 回复称确定后会提交修订。"),
        OBS("Wording", "措辞",
            "The stance moved from “not yet determined” to “does not believe the incident is reasonably likely” to be material. The pipeline coded the first filing as “not material”, which matches the amendment rather than the first filing.",
            "立场从“尚未确定”变为“不认为事件合理可能”产生重大影响。流水线把首份申报编码为“不重大”，这与修订一致，而不是首份申报。"),
        OBS("Cost channel", "成本渠道",
            "No filing gives the incident’s own cost. Most of “Other, net” related to it: $30.2 million in the March 2024 quarter and $33.6 million for fiscal 2024. The about $600 million of delayed collections in the same 10-Q came from the separate Change Healthcare attack.",
            "没有任何申报给出事件本身的成本。“其他净额”的大部分与事件有关：2024 年 3 月季度 3,020 万美元，2024 财年 3,360 万美元。同一份 10-Q 中约 6 亿美元的回款延迟来自另一起 Change Healthcare 攻击。"),
        OBS("Item 1C", "Item 1C",
            "Only the fiscal 2024 Item 1C names the incident; the next two say no incident has been material. The rule-coded “prior incident” and “no material effect” rows are off in every year.",
            "只有 2024 财年 Item 1C 点名事件；之后两份称没有事件产生重大影响。规则编码的“提及过往事件”和“无重大影响”两行每年都为否。"),
        OBS("Share price", "股价",
            "COR fell 0.2% the day after the 8-K (XLV −0.5%) and rose 2.8% the day after the 8-K/A (XLV +1.0%). Results days moved more: +5.5%, −4.1% and +3.0%.",
            "8-K 次日 COR 下跌 0.2%（XLV −0.5%），8-K/A 次日上涨 2.8%（XLV +1.0%）。业绩日的波动更大：+5.5%、−4.1% 和 +3.0%。"),
    ],
)
TIMELINE_FIX["COR"] = {
    ("2023-11-21", "k231121"): B("Last annual report before the incident; filed before Item 1C was required",
                                 "事发前最后一份年报；提交时尚无 Item 1C 要求"),
    ("2024-05-01", "q240501"): B("10-Q: incident costs in “Other, net”; separately, about $600 million of delayed collections from the Change Healthcare attack",
                                 "10-Q：事件成本计入“其他净额”；另有 Change Healthcare 攻击导致约 6 亿美元回款延迟"),
}
# COR-2 is the pointer page for the same incident (the pipeline split the 8-K/A off): only shared corrections.
TIMELINE_FIX["COR-2"] = {("2023-11-21", "k231121"): TIMELINE_FIX["COR"][("2023-11-21", "k231121")]}


def patch_cor(d):
    for t in d["timeline"]:
        if t["src"] == "x8_1":
            t["label"] = "8-K/A"
    d["materiality"] = [
        {"from": "2024-02-27", "to": "2024-07-31", "text": B("Not yet determined", "尚未确定")},
        {"from": "2024-07-31", "to": "2024-11-26", "text": B("Not reasonably likely to be material", "认为不太可能产生重大影响")},
    ]
    for g in d["rail"]:
        for row in g["rows"]:
            if isinstance(row[0], dict) and row[0].get("en") == "8-K/A filed":
                row[1] = "1"
    m = b1.sec(d, "Materiality wording")
    for q in m.get("quotes", []):
        if q["src"] == "x8_1":
            q["cite"] = B("8-K/A · 31 Jul 2024", "8-K/A · 2024年7月31日")
    para = B("Before the amendment, the SEC staff asked in a letter of 6 June 2024 why Cencora had filed under Item 1.05 while it had not yet determined materiality. Cencora replied on 20 June that its investigation and materiality analysis were still ongoing and that it would amend the 8-K once it had decided. SEC correspondence is made public only after a review ends, so investors could not see this exchange at the time. <a data-src='c_sec'></a>",
             "修订之前，SEC 工作人员在 2024年6月6日 的信中询问 Cencora 为何在尚未确定重大性时按 Item 1.05 申报。Cencora 于 6月20日 回复称调查和重大性分析仍在进行，确定后会修订 8-K。SEC 往来函件要在审阅结束后才公开，所以投资者当时看不到这次往来。<a data-src='c_sec'></a>")
    if para not in m["ps"]:
        m["ps"].append(para)
    b1.add_quotes(m, [
        Q("c_sec", "Please advise us as to why you determined to file under Item 1.05 of Form 8-K given the statement that you have not yet determined whether the incident is reasonably likely to materially impact your financial condition or results of operations.",
          "请说明：既然你们声明尚未确定事件是否合理可能对财务状况或经营成果产生重大影响，为何决定按 8-K 的 Item 1.05 申报。", "SEC staff comment, quoted in Cencora’s reply · 20 Jun 2024", "SEC 工作人员意见（引自 Cencora 回复）· 2024年6月20日"),
    ])
    for g in d["rail"]:
        if g["h"]["en"] == "Key figures":
            for row in ([B("“Other, net”, quarter to Mar 2024 (mostly the incident)", "“其他净额”，截至 2024年3月 的季度（大部分与事件有关）"), [B("$30.2m", "3,020 万美元"), "q240501"]],
                        [B("“Other, net”, fiscal 2024 (mostly the incident)", "“其他净额”，2024 财年（大部分与事件有关）"), [B("$33.6m", "3,360 万美元"), "k241126"]]):
                if row not in g["rows"]:
                    g["rows"].append(row)


# ---------------------------------------------------------------- DBX
DX = b1.SEC + "1467623/"
DEEP["DBX"] = dict(
    zoom=["2024-04-10", "2024-06-20"],
    src_add={"c_sec": DX + "000146762324000036/filename1.htm"},
    sources_add=[("c_sec", B("Dropbox reply to SEC staff comment (CORRESP) · 14 Jun 2024", "Dropbox 回复 SEC 审阅意见（CORRESP）· 2024年6月14日"))],
    ex={
        "timeline": {
            "title": B("Operations “not material”, finances “not determined”, and never updated: no 8-K/A and no cost figure",
                       "运营“不重大”、财务“尚未确定”，此后再未更新：没有 8-K/A，也没有成本数字"),
            "src": B("Source: SEC EDGAR, Dropbox 8-K (Item 1.05) of 1 May 2024, 10-Q filings for Q1–Q3 2024, 10-K filings for fiscal 2023–2024, and Dropbox’s reply of 14 Jun 2024 to an SEC staff comment. The left panel zooms into mid-Apr – late Jun 2024.",
                     "来源：SEC EDGAR，Dropbox 2024年5月1日 8-K（Item 1.05）、2024 年一至三季度 10-Q、2023 至 2024 财年 10-K，以及 Dropbox 2024年6月14日 对 SEC 审阅意见的回复。左侧面板放大显示 2024年4月中旬至6月下旬。"),
        },
        "matrix": {
            "title": B("Item 1C never names the incident; it points to a risk factor whose heading changed from “if there is any unauthorized access” to “we have in the past”",
                       "Item 1C 从未点名事件；它指向的风险因素标题从“如果发生未经授权访问”改为“我们过去曾经遭遇”"),
            "src": B("Source: Item 1C of the 10-K for fiscal 2023 (filed before the incident), 2024 and 2025. Rows are rule-coded by this project’s pipeline; the cross-reference and the risk factor were read by hand (see the text).",
                     "来源：2023 财年（事发前提交）、2024、2025 财年 10-K 的 Item 1C。各行由本项目的规则编码得出；交叉引用和风险因素为人工阅读原文（见正文）。"),
        },
    },
    mat_first=Q("k8_1", "We have not determined that the incident is reasonably likely to materially impact our financial condition or results of operations.",
                "我们尚未认定事件合理可能对我们的财务状况或经营成果产生重大影响。", "8-K · 1 May 2024", "8-K · 2024年5月1日"),
    outcome_add=[
        B("Every 10-Q for 2024 repeats a short paragraph on the incident; the first adds that the investigation is ongoing. The 10-K for 2024 says, in a risk factor, that Dropbox faces a consolidated class action in federal court in Northern California and regulatory scrutiny over the incident. No filing gives a cost figure, so this page has no cost chart. <a data-src='q240510'></a> <a data-src='q240809'></a> <a data-src='q241108'></a> <a data-src='k250221'></a>",
          "2024 年的每份 10-Q 都重复一小段关于事件的说明；第一份还说调查仍在进行。2024 财年 10-K 在风险因素中称，Dropbox 因事件面临北加州联邦法院的合并集体诉讼和监管审查。没有任何申报给出成本数字，因此本页不画成本图。<a data-src='q240510'></a> <a data-src='q240809'></a> <a data-src='q241108'></a> <a data-src='k250221'></a>"),
    ],
    outcome_quotes=[
        Q("q240510", "Our investigation of this incident is ongoing and we may discover other impacts or new events related to this incident may occur that could affect our business operations, financial condition or results of operation.",
          "我们对事件的调查仍在进行，可能会发现其他影响，或发生与事件相关的新情况，进而影响业务运营、财务状况或经营成果。", "10-Q Q1 2024", "10-Q 2024 年一季度"),
        Q("k250221", "We continue to face risks relating to this incident, including harm to our reputation and customer relationships, and ongoing litigation, in the form of a consolidated class action lawsuit that has been filed in federal court in the Northern District of California, and regulatory scrutiny related to this incident…",
          "我们仍面临与事件相关的风险，包括声誉和客户关系受损、正在进行的诉讼（已在北加州联邦法院提起的合并集体诉讼），以及与事件相关的监管审查。", "10-K FY2024 · Item 1A", "10-K 2024 财年 · 第 1A 项"),
    ],
    i1c_ps=[B(
        "The fiscal 2023 Item 1C was filed before the incident, so here there is a before-and-after comparison. Read by hand, none of the three Item 1C sections names the incident. Each says that the effect of past incidents is described in a risk factor, and the heading of that risk factor changed: from “Our business could be damaged … if there is any unauthorized access” in fiscal 2023 to “We have in the past and may continue to experience privacy and data security breaches or incidents” from fiscal 2024. The risk factor itself names the April 2024 incident. The rule-coded “prior incident” row is off in all three years, which is right for the Item 1C text itself. The rule-coded security lead changes from not stated to CTO in fiscal 2025; that change was not checked by hand. Item 1C went from 931 to 875 and then 882 words.",
        "2023 财年 Item 1C 在事发前提交，所以本案可以做事发前后对比。人工阅读原文：三份 Item 1C 都没有点名事件。每份都说过往事件的影响写在一条风险因素里，而这条风险因素的标题变了：2023 财年是“如果发生未经授权访问……我们的业务可能受损”，2024 财年起改为“我们过去曾经并可能继续遭遇隐私和数据安全事件”。风险因素正文点名了 2024 年 4 月的事件。规则编码的“提及过往事件”一行三年都为否，就 Item 1C 正文而言是对的。规则编码的安全负责人在 2025 财年从未说明变为 CTO，这一变化未经人工核对。Item 1C 篇幅从 931 词变为 875 词，再到 882 词。")],
    i1c_quotes=[
        Q("k240216", "…under the heading “Our business could be damaged, and we could be subject to liability, if there is any unauthorized access to our data or our users’ content, including through privacy and data security breaches or incidents,” included as part of our risk factor disclosures at Item 1A…",
          "……见风险因素中题为“如果我们的数据或用户内容遭未经授权访问（包括通过隐私和数据安全事件），我们的业务可能受损，我们可能承担责任”的一条。", "10-K FY2023 · Item 1C (before the incident)", "10-K 2023 财年 · Item 1C（事发前）"),
        Q("k250221", "…under the heading “We have in the past and may continue to experience privacy and data security breaches or incidents” included as part of our risk factor disclosures at Item 1A…",
          "……见风险因素中题为“我们过去曾经并可能继续遭遇隐私和数据安全事件”的一条。", "10-K FY2024 · Item 1C", "10-K 2024 财年 · Item 1C"),
    ],
    obs=[
        OBS("Timing", "节奏",
            "The 8-K came seven days after Dropbox became aware of the access, after the close on 1 May. No 8-K/A followed. In June 2024 the SEC staff asked why the company had used Item 1.05; Dropbox replied that, in light of a later statement by the SEC’s Division of Corporation Finance, it might have chosen a different item.",
            "8-K 在 Dropbox 得知遭访问 7 天后、于 5月1日收盘后提交，此后没有 8-K/A。2024 年 6 月 SEC 工作人员询问公司为何使用 Item 1.05；Dropbox 回复称，鉴于 SEC 公司财务部之后发表的声明，它可能会选择别的条目。"),
        OBS("Wording", "措辞",
            "The 8-K split the question: not material to overall operations, financial effect not determined. The reply to the SEC adds the reason: Dropbox Sign is a low single-digit share of revenue and largely separate from other services.",
            "8-K 把问题分开：对整体运营不重大，财务影响尚未确定。给 SEC 的回复补充了理由：Dropbox Sign 只占营收的个位数低段百分比，且与其他服务基本分离。"),
        OBS("Cost channel", "成本渠道",
            "No filing gives a cost figure. The later channel is legal: the 10-K for 2024 reports a consolidated class action and regulatory scrutiny.",
            "没有任何申报给出成本数字。之后的渠道是法律层面的：2024 财年 10-K 披露了合并集体诉讼和监管审查。"),
        OBS("Item 1C", "Item 1C",
            "Item 1C never names the incident; it points to a risk factor, whose heading moved from a hypothetical (“if there is any unauthorized access”) to a past fact (“we have in the past”).",
            "Item 1C 从未点名事件；它指向一条风险因素，其标题从假设（“如果发生未经授权访问”）变为既成事实（“我们过去曾经”）。"),
        OBS("Share price", "股价",
            "DBX rose 0.4% the day after the 8-K, less than the tech ETF (+1.4%). Over the window it gained 11.9% against +19.7% for XLK.",
            "8-K 次日 DBX 上涨 0.4%，低于科技 ETF（+1.4%）。整个窗口 DBX 上涨 11.9%，XLK 上涨 19.7%。"),
    ],
)
TIMELINE_FIX["DBX"] = {
    ("2024-08-09", "q240809"): B("10-Q repeats the Dropbox Sign paragraph; no cost figure", "10-Q 重复 Dropbox Sign 一段；没有成本数字"),
    ("2024-11-08", "q241108"): B("10-Q repeats the Dropbox Sign paragraph; no cost figure", "10-Q 重复 Dropbox Sign 一段；没有成本数字"),
    ("2025-02-21", "k250221"): B("10-K: risk factor names the incident, a class action and regulatory scrutiny", "10-K：风险因素点名事件、集体诉讼和监管审查"),
}


def patch_dbx(d):
    s = b1.sec(d, "Background")
    for p in s["ps"]:
        p["en"] = p["en"].replace("; the security lead it named was not stated.", "; by the rule coding it named no security lead.")
        p["zh"] = p["zh"].replace("，指明的安全负责人为未说明。", "，按规则编码未指明安全负责人。")
    d["materiality"] = [
        {"from": "2024-05-01", "to": "2025-02-21", "text": B("Operations not material; financial impact not determined", "运营不重大；财务影响尚未确定")},
    ]
    # User decision 2026-12-08: keep "operations disrupted" but limit it to Dropbox Sign (data/cases/flags_manual_v3.csv).
    for g in d["rail"]:
        if g["h"]["en"] == "Incident":
            for row in g["rows"]:
                if isinstance(row[0], dict) and row[0]["en"] == "Flags" and isinstance(row[1], dict):
                    row[1]["en"] = row[1]["en"].replace("operations disrupted,", "operations disrupted*,") if "disrupted*" not in row[1]["en"] else row[1]["en"]
                    row[1]["zh"] = row[1]["zh"].replace("运营中断、", "运营中断*、") if "中断*" not in row[1]["zh"] else row[1]["zh"]
            note = [B("* Note", "* 注"), B("Operations disrupted: only the Dropbox Sign business; the filings say operations outside it were not affected.",
                                          "运营中断：仅限 Dropbox Sign 业务；申报称其他业务的运营未受影响。")]
            if note not in g["rows"]:
                g["rows"].append(note)
    m = b1.sec(d, "Materiality wording")
    b1.add_quotes(m, [
        Q("k8_1", "As of the date of this filing, the incident has not had, and we do not believe it is reasonably likely to have, a material impact on our overall business operations, given our current understanding that this incident is limited to the Dropbox Sign infrastructure.",
          "截至提交日，事件没有、我们也不认为它合理可能对整体业务运营产生重大影响，因为目前我们了解到事件仅限于 Dropbox Sign 的基础设施。", "8-K · 1 May 2024", "8-K · 2024年5月1日"),
        Q("c_sec", "Please advise us as to why you determined to file under Item 1.05 of Form 8-K given your statement that the incident has not had a material impact on your business operations, you do not believe it is likely to have a material impact on your overall business operations and you have not determined whether the incident is reasonably likely to material impact financial condition or results of operations.",
          "请说明：既然你们声明事件未对业务运营产生重大影响、认为不太可能对整体业务运营产生重大影响，且尚未确定事件是否合理可能对财务状况或经营成果产生重大影响，为何决定按 8-K 的 Item 1.05 申报。", "SEC staff comment, quoted in Dropbox’s reply · 14 Jun 2024", "SEC 工作人员意见（引自 Dropbox 回复）· 2024年6月14日"),
    ])
    para = B("The SEC staff asked in a letter of 3 June 2024 why Dropbox had filed under Item 1.05 given these statements. Dropbox replied on 14 June that Dropbox Sign is a low single-digit percentage of revenue and largely separate from its other services, that qualitative factors made the incident possibly important to investors, and that, in light of a statement of 21 May 2024 by the director of the SEC’s Division of Corporation Finance, published after its 8-K, it might have chosen a different item. SEC correspondence is made public only after a review ends, so investors could not see this exchange at the time. <a data-src='c_sec'></a>",
             "SEC 工作人员在 2024年6月3日 的信中询问，既然有上述表述，Dropbox 为何按 Item 1.05 申报。Dropbox 于 6月14日 回复：Dropbox Sign 只占营收的个位数低段百分比，且与其他服务基本分离；考虑到定性因素，投资者可能认为事件重要；鉴于 SEC 公司财务部主任在其 8-K 之后于 2024年5月21日 发表的声明，它可能会选择别的条目。SEC 往来函件要在审阅结束后才公开，所以投资者当时看不到这次往来。<a data-src='c_sec'></a>")
    if para not in m["ps"]:
        m["ps"].append(para)
    b1.add_quotes(m, [
        Q("c_sec", "Dropbox Sign represents a low single-digit percentage of our total revenue, its infrastructure is largely separate from other Dropbox services, and the unauthorized access did not impact our operations or the operations of our users outside of Dropbox Sign.",
          "Dropbox Sign 占我们总营收的个位数低段百分比，其基础设施与其他 Dropbox 服务基本分离，未经授权的访问没有影响 Dropbox Sign 以外我们自身或用户的运营。", "Dropbox reply to SEC staff (CORRESP) · 14 Jun 2024", "Dropbox 回复 SEC 工作人员（CORRESP）· 2024年6月14日"),
        Q("c_sec", "In light of this statement, we may have made a different decision with regard to the item number under which we filed our disclosure.",
          "鉴于这一声明，我们在选择披露所依据的条目时可能会作出不同的决定。", "Dropbox reply to SEC staff (CORRESP) · 14 Jun 2024", "Dropbox 回复 SEC 工作人员（CORRESP）· 2024年6月14日"),
    ])


# ---------------------------------------------------------------- BDN
BD = b1.SEC + "790816/"
DEEP["BDN"] = dict(
    zoom=["2024-04-25", "2024-07-05"],
    src_add={"c_sec": BD + "000079081624000029/filename1.htm", "c_sec2": BD + "000079081624000052/filename1.htm"},
    sources_add=[
        ("c_sec", B("Brandywine reply to SEC staff comment (CORRESP) · 20 Jun 2024", "Brandywine 回复 SEC 审阅意见（CORRESP）· 2024年6月20日")),
        ("c_sec2", B("Brandywine reply to a second SEC staff comment (CORRESP) · 6 Nov 2024", "Brandywine 回复 SEC 第二次审阅意见（CORRESP）· 2024年11月6日")),
    ],
    ex={
        "timeline": {
            "title": B("Both filings said “not reasonably likely” to be material; to the SEC, Brandywine said it had found the incident material",
                       "两份申报都称“不太可能”重大；但 Brandywine 对 SEC 说，它认定事件是重大的"),
            "src": B("Source: SEC EDGAR, Brandywine Realty Trust 8-K (Item 1.05) of 7 May 2024, 8-K/A of 28 May 2024, 10-Q for Q2 2024, 10-K filings for fiscal 2023–2025, and Brandywine’s replies of 20 Jun and 6 Nov 2024 to SEC staff comments. The left panel zooms into late Apr – early Jul 2024.",
                     "来源：SEC EDGAR，Brandywine Realty Trust 2024年5月7日 8-K（Item 1.05）、2024年5月28日 8-K/A、2024 年二季度 10-Q、2023 至 2025 财年 10-K，以及 Brandywine 2024年6月20日 和 11月6日 对 SEC 审阅意见的回复。左侧面板放大显示 2024年4月下旬至7月上旬。"),
        },
        "matrix": {
            "title": B("The Item 1C sections after the incident name it and the insurance recovery, yet the rule-coded “prior incident” row stays off",
                       "事发后的 Item 1C 点名了事件和保险赔付，但规则编码的“提及过往事件”一行始终为否"),
            "src": B("Source: Item 1C of the 10-K for fiscal 2023 (filed before the incident), 2024 and 2025. Rows are rule-coded by this project’s pipeline; the incident sentences were read by hand (see the text).",
                     "来源：2023 财年（事发前提交）、2024、2025 财年 10-K 的 Item 1C。各行由本项目的规则编码得出；涉及事件的句子为人工阅读原文（见正文）。"),
        },
    },
    mat_first=Q("k8_1", "As of the date of this filing, the Company does not believe the incident is reasonably likely to materially impact the Company’s financial condition or results of operations.",
                "截至提交日，公司认为事件不太可能对公司的财务状况或经营成果产生重大影响。", "8-K · 7 May 2024", "8-K · 2024年5月7日"),
    outcome_add=[
        B("The 10-Q for the third quarter of 2024 does not mention the incident. The 10-K for 2024 says, in Item 1C, that a substantial portion of the direct costs of containment, investigation and remediation were reimbursed through insurance, and repeats that the incident had no material impact; the 10-K for 2025 repeats both. No filing gives an amount. <a data-src='k250227'></a> <a data-src='k260223'></a>",
          "2024 年三季度 10-Q 没有提到事件。2024 财年 10-K 在 Item 1C 中称，遏制、调查和修复的大部分直接成本已由保险赔付，并重申事件没有产生重大影响；2025 财年 10-K 重复了这两点。没有任何申报给出金额。<a data-src='k250227'></a> <a data-src='k260223'></a>"),
        NO_COST,
    ],
    outcome_quotes=[
        Q("q240809", "One such event occurred on May 1, 2024 when we detected unauthorized occurrences by a third party on portions of our information technology systems that consisted of the third party’s unauthorized access to, and deployment of encryption to, a portion of our internal corporation information technology systems and the exfiltration of certain files, including files containing personal information.",
          "其中一起事件发生在 2024年5月1日：我们发现第三方在部分信息技术系统上的未经授权活动，包括第三方未经授权访问并对部分内部公司信息技术系统部署加密，以及窃取了部分文件，其中包括含有个人信息的文件。", "10-Q Q2 2024 · risk factor", "10-Q 2024 年二季度 · 风险因素"),
        Q("k250227", "A substantial portion of our direct costs incurred relating to containing, investigating and remediating the cybersecurity incident were reimbursed through insurance recoveries.",
          "我们为遏制、调查和修复网络安全事件发生的直接成本，大部分已通过保险赔付获得补偿。", "10-K FY2024 · Item 1C", "10-K 2024 财年 · Item 1C"),
    ],
    i1c_ps=[B(
        "The fiscal 2023 Item 1C was filed in February 2024, before the incident, so here there is a before-and-after comparison. Read by hand, the fiscal 2023 version says Brandywine had not had a breach in three years that materially impaired operations or caused a financial loss. The fiscal 2024 and 2025 versions name the 1 May 2024 incident, describe the response and the insurance recovery, and say no incident in three years materially affected results or financial condition. The rule-coded “prior incident” row is off in both later years although the incident is named. All three versions say threats are reported to a Chief Technology and Innovation Officer (CTIO); the rule-coded security lead is “not stated”, so that row misses it.",
        "2023 财年 Item 1C 于 2024 年 2 月、事发前提交，所以本案可以做事发前后对比。人工阅读原文：2023 财年版本称 Brandywine 三年内没有发生对运营造成重大损害或造成财务损失的数据泄露。2024 和 2025 财年版本点名 2024年5月1日 的事件，描述应对措施和保险赔付，并称三年内没有事件对经营成果或财务状况产生重大不利影响。规则编码的“提及过往事件”一行在之后两年都为否，但事件已被点名。三份都写明威胁会上报给首席技术与创新官（CTIO）；规则编码的安全负责人为“未说明”，这一行漏掉了它。")],
    i1c_quotes=[
        Q("k240222", "We have not experienced a data or other cybersecurity breach in the past three years that have materially impaired our operations or resulted in a financial loss.",
          "过去三年中，我们没有发生对运营造成重大损害或造成财务损失的数据泄露或其他网络安全事件。", "10-K FY2023 · Item 1C (before the incident)", "10-K 2023 财年 · Item 1C（事发前）"),
        Q("k250227", "As we previously disclosed, on May 1, 2024, we detected unauthorized occurrences by a third party on portions of our information technology systems.",
          "如我们此前所披露，2024年5月1日，我们发现第三方在部分信息技术系统上的未经授权活动。", "10-K FY2024 · Item 1C", "10-K 2024 财年 · Item 1C"),
        Q("k250227", "We have not experienced a cybersecurity threat or cybersecurity incident in the past three years that has materially adversely affected our results of operations or financial condition.",
          "过去三年中，我们没有遭遇对经营成果或财务状况产生重大不利影响的网络安全威胁或事件。", "10-K FY2024 · Item 1C", "10-K 2024 财年 · Item 1C"),
    ],
    obs=[
        OBS("Timing", "节奏",
            "The 8-K came six days after detection, after the close on 7 May. The 8-K/A came 21 days later, before the open on 28 May; Brandywine told the SEC it filed it within four business days of regaining access and verifying the data.",
            "8-K 在发现后 6 天、于 5月7日收盘后提交。8-K/A 在 21 天后、于 5月28日开盘前提交；Brandywine 对 SEC 说，它在恢复访问并核验数据后的四个工作日内提交了修订。"),
        OBS("Wording", "措辞",
            "Both filings call the incident not reasonably likely to be material, and the pipeline codes both “not material”. In its reply of 20 June, Brandywine told the SEC it used Item 1.05 because it had determined the incident was material, on qualitative grounds. In November it agreed to consider Item 8.01 in future cases like this.",
            "两份申报都称事件不太可能重大，流水线也把两份都编码为“不重大”。但在 6月20日 的回复中，Brandywine 对 SEC 说，它使用 Item 1.05 是因为基于定性因素认定事件是重大的。11 月它同意今后遇到类似情况会考虑使用 Item 8.01。"),
        OBS("Cost channel", "成本渠道",
            "Insurance: the 8-K/A expected it to cover a substantial portion of direct costs, and the 10-K for 2024 says it did. No amount is given.",
            "保险：8-K/A 预计保险将覆盖大部分直接成本，2024 财年 10-K 称确已赔付。没有给出金额。"),
        OBS("Item 1C", "Item 1C",
            "The later Item 1C sections name the incident and the insurance recovery; the rule-coded “prior incident” row misses both years. The filings never use the word ransomware; the ransomware flag is inferred from “deployment of encryption”.",
            "之后的 Item 1C 点名了事件和保险赔付；规则编码的“提及过往事件”一行两年都漏掉。申报中从未使用 ransomware 一词；勒索软件标记是根据“部署加密”推断的。"),
        OBS("Share price", "股价",
            "BDN fell 1.7% on 7 May before the 8-K was filed and 0.2% the next day, when the real estate ETF fell 0.9%. Its largest move, −13.6% on 23 October, came with third-quarter impairments.",
            "8-K 提交前的 5月7日 BDN 下跌 1.7%，次日下跌 0.2%，当天房地产 ETF 下跌 0.9%。最大的波动是 10月23日 的 −13.6%，发生在三季度计提减值时。"),
    ],
)
TIMELINE_FIX["BDN"] = {
    ("2025-02-27", "k250227"): B("10-K: Item 1C names the incident; a substantial portion of direct costs reimbursed by insurance",
                                 "10-K：Item 1C 点名事件；大部分直接成本已由保险赔付"),
}


def patch_bdn(d):
    s = b1.sec(d, "Background")
    for p in s["ps"]:
        p["en"] = p["en"].replace("; the security lead it named was not stated.", "; by the rule coding it named no security lead, although it says threats are reported to a Chief Technology and Innovation Officer.")
        p["zh"] = p["zh"].replace("，指明的安全负责人为未说明。", "；按规则编码未指明安全负责人，但原文写明威胁会上报给首席技术与创新官。")
    d["materiality"] = [
        {"from": "2024-05-07", "to": "2024-05-28", "text": B("Not reasonably likely to be material", "认为不太可能产生重大影响")},
        {"from": "2024-05-28", "to": "2025-02-27", "text": B("No material impact so far; not reasonably likely", "迄今无重大影响；认为不太可能")},
    ]
    m = b1.sec(d, "Materiality wording")
    for q in m.get("quotes", []):   # the existing quote began mid-sentence in lower case; use the sentence as filed
        if q["src"] == "k8_2" and "substantial portion of its direct costs" in q["text"]:
            q["text"] = "The Company currently expects that a substantial portion of its direct costs incurred relating to containing, investigating and remediating the cybersecurity incident will be reimbursed through insurance recoveries."
    para = B("The SEC staff asked in a letter of 10 June 2024 why Brandywine had filed under Item 1.05 given these statements. Brandywine replied on 20 June that it had determined it had experienced a material cybersecurity incident, citing the SEC’s point that qualitative factors count and that the incident resembled the rule’s example of one affecting key systems. After a further letter of 1 November it agreed to consider Item 8.01 in future cases where it had not determined an incident to be material. SEC correspondence is made public only after a review ends, so investors could not see this exchange at the time. <a data-src='c_sec'></a> <a data-src='c_sec2'></a>",
             "SEC 工作人员在 2024年6月10日 的信中询问，既然有上述表述，Brandywine 为何按 Item 1.05 申报。Brandywine 于 6月20日 回复称，它认定自己遭遇了一起重大网络安全事件，理由是 SEC 指出定性因素也应考虑，且事件类似规则中影响关键系统的例子。在 11月1日 的再次来信后，它同意今后在未认定事件重大时考虑使用 Item 8.01。SEC 往来函件要在审阅结束后才公开，所以投资者当时看不到这次往来。<a data-src='c_sec'></a> <a data-src='c_sec2'></a>")
    if para not in m["ps"]:
        m["ps"].append(para)
    b1.add_quotes(m, [
        Q("c_sec", "In response to the Staff’s comment, the Company determined to file the Initial Form 8-K under Item 1.05 of Form 8-K because the Company determined that it had experienced a material cybersecurity incident.",
          "针对工作人员的意见：公司决定按 8-K 的 Item 1.05 提交初始 8-K，是因为公司认定自己遭遇了一起重大网络安全事件。", "Brandywine reply to SEC staff (CORRESP) · 20 Jun 2024", "Brandywine 回复 SEC 工作人员（CORRESP）· 2024年6月20日"),
        Q("c_sec2", "The Company acknowledges the Staff’s comment and confirms that in future filings where the Company has not determined that a cybersecurity incident has had a material impact to the Company or is reasonably likely to have a material impact to the Company, including the Company’s financial condition and results of operations, the Company will consider filing disclosures under Item 8.01 of Form 8-K rather than under Item 1.05 of Form 8-K.",
          "公司知悉工作人员的意见，并确认：今后如公司未认定网络安全事件已对或合理可能对公司（包括财务状况和经营成果）产生重大影响，公司将考虑按 8-K 的 Item 8.01 而非 Item 1.05 披露。", "Brandywine reply to SEC staff (CORRESP) · 6 Nov 2024", "Brandywine 回复 SEC 工作人员（CORRESP）· 2024年11月6日"),
    ])


# ---------------------------------------------------------------- SAH
DEEP["SAH"] = dict(
    zoom=["2024-06-10", "2024-08-19"],
    ex={
        "timeline": {
            "title": B("From “not yet determined” under Item 8.01 to “material” to one quarter: three filings in 45 days",
                       "从 Item 8.01 的“尚未确定”到对一个季度“重大”：45 天内三份申报"),
            "src": B("Source: SEC EDGAR, Sonic Automotive 8-K (Item 8.01) of 21 Jun 2024, 8-K (Item 1.05) of 5 Jul 2024, 8-K/A of 5 Aug 2024, 10-Q filings for Q2 2024 – Q3 2025 and 10-K filings for fiscal 2023–2025. The left panel zooms into mid-Jun – mid-Aug 2024.",
                     "来源：SEC EDGAR，Sonic Automotive 2024年6月21日 8-K（Item 8.01）、2024年7月5日 8-K（Item 1.05）、2024年8月5日 8-K/A、2024 年二季度至 2025 年三季度 10-Q、2023 至 2025 财年 10-K。左侧面板放大显示 2024年6月中旬至8月中旬。"),
        },
        "cost": {
            "title": B("The outage cut 2024 pre-tax income by an estimated $30.0 million and $17.2 million; insurance later paid $10.0, $30.0 and $10.0 million",
                       "停机估计使 2024 年税前利润减少 3,000 万和 1,720 万美元；之后保险分别赔付 1,000 万、3,000 万和 1,000 万美元"),
            "src": B("Source: Sonic Automotive 10-Q and 10-K filings, $ millions; the basis differs by company, as each discloses it. Two bases, never added: the company’s estimate of the outage’s effect on pre-tax income in each quarter (lost income and extra costs), and cyber insurance proceeds recognised as pre-tax income in each quarter. No estimate is given for Q4 2024.",
                     "来源：Sonic Automotive 各期 10-Q 与 10-K，单位百万美元；口径因公司披露而异。两种口径，不相加：公司估计停机对各季税前利润的影响（减少的收入和额外成本），以及各季确认为税前收益的网络保险赔付。2024 年四季度没有影响估计。"),
        },
        "matrix": {
            "title": B("Item 1C names the CDK outage from fiscal 2024 and drops the “prior incidents have not materially affected” sentence, yet the rule-coded “prior incident” row stays off",
                       "从 2024 财年起 Item 1C 点名 CDK 停机，并删去“过往事件未产生重大影响”一句，但规则编码的“提及过往事件”一行始终为否"),
            "src": B("Source: Item 1C of the 10-K for fiscal 2023 (filed before the incident), 2024 and 2025. Rows are rule-coded by this project’s pipeline; the incident sentences were read by hand (see the text).",
                     "来源：2023 财年（事发前提交）、2024、2025 财年 10-K 的 Item 1C。各行由本项目的规则编码得出；涉及事件的句子为人工阅读原文（见正文）。"),
        },
    },
    cost={
        "label": B("Estimated effect and insurance proceeds", "估计影响与保险赔付"),
        "series": [
            {"k": "est", "label": B("Estimated effect on pre-tax income", "对税前利润的估计影响"), "color": "primary"},
            {"k": "ins", "label": B("Cyber insurance proceeds (income)", "网络保险赔付（收益）"), "color": "cat-2"},
        ],
        "bars": [
            {"label": B("Q2 2024", "2024 年 Q2"), "src": "q240808", "vals": {"est": 30.0}},
            {"label": B("Q3 2024", "2024 年 Q3"), "src": "q241024", "vals": {"est": 17.2}},
            {"label": B("Q4 2024", "2024 年 Q4"), "src": "k250219", "vals": {"ins": 10.0}},
            {"label": B("Q1 2025", "2025 年 Q1"), "src": "q250424", "vals": {"ins": 30.0}},
            {"label": B("Q2 2025", "2025 年 Q2"), "src": "q250724", "vals": {"ins": 10.0}},
        ],
        "note": B(
            "As reported: the estimates include about $11.6 million (Q2 2024) and $1.8 million (Q3 2024) of extra compensation; the 10-K puts the 2024 effect at about <strong>$47.2 million</strong>, including about $13.4 million of extra compensation. The 8-K/A put the Q2 2024 effect at about $0.64 of $1.18 diluted EPS, before any recoveries. The 10-K for 2025 reports $40.0 million of proceeds for 2025. <a data-src=\"k8_2\">8-K/A ↗</a> <a data-src=\"k250219\">10-K 2024 ↗</a> <a data-src=\"k260223\">10-K 2025 ↗</a>",
            "按原文：估计数中包括约 1,160 万美元（2024 年 Q2）和 180 万美元（2024 年 Q3）的额外薪酬；10-K 称 2024 年影响约 <strong>4,720 万美元</strong>，其中额外薪酬约 1,340 万美元。8-K/A 称 2024 年 Q2 的影响约为每股 0.64 美元（稀释每股收益 1.18 美元），未计任何赔付。2025 财年 10-K 披露 2025 年赔付 4,000 万美元。<a data-src=\"k8_2\">8-K/A ↗</a> <a data-src=\"k250219\">10-K 2024 ↗</a> <a data-src=\"k260223\">10-K 2025 ↗</a>"),
    },
    outcome_ex="cost",
    mat_first=Q("k8_1", "…based on the information available to the Company on the date hereof, the Company concluded that the Incident is reasonably likely to have a material impact on the Company’s results of operation for the second fiscal quarter ended June 30, 2024 due to, among other thing, a slower rate of vehicle sales during the period since June 19, 2024 due to the impact of the Incident on the Affected Systems.",
                "……根据提交日公司掌握的信息，公司认定，由于事件对受影响系统的冲击导致 6月19日以来汽车销售放缓等原因，事件很可能对公司截至 2024年6月30日 的第二财季经营成果产生重大影响。", "8-K (Item 1.05) · 5 Jul 2024", "8-K（Item 1.05）· 2024年7月5日"),
    outcome_quotes=[
        Q("q241024", "We estimate the disruption from the CDK outage negatively impacted reported income before taxes by approximately $30.0 million and $17.2 million during the three months June 30 and September 30, 2024, respectively, which includes approximately $11.6 million and $1.8 million in additional compensation expenses incurred as a result of the incident, respectively.",
          "我们估计，CDK 停机造成的干扰使截至 2024年6月30日 和 9月30日 的三个月报告税前利润分别减少约 3,000 万美元和 1,720 万美元，其中分别包括约 1,160 万美元和 180 万美元因事件产生的额外薪酬费用。", "10-Q Q3 2024 · MD&amp;A", "10-Q 2024 年 Q3 · MD&amp;A"),
        Q("q250724", "In connection with the CDK outage, we recognized $10.0 million in pre-tax income from cyber insurance proceeds during the three months ended December 31, 2024, $30.0 million in pre-tax income from cyber insurance proceeds during the three months ended March 31, 2025, and $10.0 million in pre-tax income from cyber insurance proceeds during the three months ended June 30, 2025, which were each recorded as a reduction to selling, general and administrative expenses.",
          "就 CDK 停机，我们在截至 2024年12月31日 的三个月确认网络保险赔付税前收益 1,000 万美元，在截至 2025年3月31日 的三个月确认 3,000 万美元，在截至 2025年6月30日 的三个月确认 1,000 万美元，均作为销售、一般及管理费用的减项入账。", "10-Q Q2 2025 · MD&amp;A", "10-Q 2025 年 Q2 · MD&amp;A"),
        Q("q240808", "While the CRM remained, and certain CDK applications continue to remain unavailable into the third quarter, we do not anticipate a material impact to our business, including our results of operations or financial condition, beyond those experienced in the quarter ended June 30, 2024.",
          "虽然 CRM 及部分 CDK 应用在第三季度仍无法使用，但我们预计，除截至 2024年6月30日 的季度已经历的影响外，不会对业务（包括经营成果或财务状况）产生重大影响。", "10-Q Q2 2024 · MD&amp;A", "10-Q 2024 年 Q2 · MD&amp;A"),
    ],
    i1c_ps=[B(
        "The fiscal 2023 Item 1C was filed in February 2024, before the outage, so here there is a before-and-after comparison. Read by hand, the fiscal 2023 version says prior incidents had not materially affected the business. From fiscal 2024 that sentence is gone; Item 1C instead names the CDK outage, describes the restoration of the affected systems by 31 July 2024 and says results in the second and third quarters of 2024 were adversely affected. The fiscal 2025 version keeps a shorter account. The rule-coded “prior incident” row is off in both later years although the outage is named. The security lead, a Vice President of Information Security, is the same in all three years.",
        "2023 财年 Item 1C 于 2024 年 2 月、停机前提交，所以本案可以做事发前后对比。人工阅读原文：2023 财年版本称过往事件没有对业务产生重大影响。从 2024 财年起这句话被删去；Item 1C 改为点名 CDK 停机，描述受影响系统在 2024年7月31日 前恢复，并称 2024 年二、三季度业绩受到不利影响。2025 财年版本保留了较短的叙述。规则编码的“提及过往事件”一行在之后两年都为否，但停机已被点名。安全负责人三年都是信息安全副总裁。")],
    i1c_quotes=[
        Q("k240222", "While prior incidents have not materially affected our business strategy, results of operations or financial condition, and although our processes are designed to help prevent, detect, respond to, and mitigate the impact of such incidents, there is no guarantee that a future cyber incident would not materially affect our business strategy, results of operations or financial condition.",
          "虽然过往事件没有对我们的业务战略、经营成果或财务状况产生重大影响，且我们的流程旨在帮助预防、发现、应对和减轻此类事件的影响，但不能保证未来的网络事件不会对我们的业务战略、经营成果或财务状况产生重大影响。", "10-K FY2023 · Item 1C (before the outage)", "10-K 2023 财年 · Item 1C（停机前）"),
        Q("k250219", "As a result of the CDK outage, our business and results of operations during the second and third fiscal quarters of 2024 were adversely affected.",
          "由于 CDK 停机，我们 2024 年第二、第三财季的业务和经营成果受到不利影响。", "10-K FY2024 · Item 1C", "10-K 2024 财年 · Item 1C"),
    ],
    obs=[
        OBS("Timing", "节奏",
            "CDK suspended its systems on 19 June. Sonic filed under Item 8.01 two days later, under Item 1.05 on 5 July and amended on 5 August, after second-quarter results. All three filings came after the close.",
            "CDK 于 6月19日暂停系统。Sonic 两天后按 Item 8.01 申报，7月5日按 Item 1.05 申报，8月5日（二季度业绩发布当天）提交修订。三份申报都在收盘后提交。"),
        OBS("Wording", "措辞",
            "The scope narrowed as it firmed: “not yet determined”, then “reasonably likely” material to the second quarter, then material to that quarter but not beyond. The pipeline codes the Item 8.01 filing “not yet determined” and both Item 1.05 filings “material”.",
            "范围随结论确定而收窄：先是“尚未确定”，然后是对二季度“很可能”重大，最后是对该季度重大、此外不重大。流水线把 Item 8.01 申报编码为“尚未确定”，两份 Item 1.05 申报都编码为“重大”。"),
        OBS("Cost channel", "成本渠道",
            "Lost sales, not response costs: the estimates are mostly lost income, with extra compensation as the named expense. The 10-Q for Q2 2024 expected no material impact beyond that quarter; the next 10-Q estimated $17.2 million for the third quarter. Insurance then paid $10.0 million in Q4 2024 and $40.0 million in 2025.",
            "主要是销售损失，而非应对成本：估计数大部分是减少的收入，点名的费用是额外薪酬。2024 年 Q2 的 10-Q 预计该季度之后不会有重大影响；下一份 10-Q 估计三季度影响 1,720 万美元。之后保险在 2024 年 Q4 赔付 1,000 万美元，2025 年赔付 4,000 万美元。"),
        OBS("Item 1C", "Item 1C",
            "After the outage, Item 1C drops “prior incidents have not materially affected” and names the CDK outage instead; the rule-coded “prior incident” row misses it.",
            "停机后，Item 1C 删去“过往事件未产生重大影响”，改为点名 CDK 停机；规则编码的“提及过往事件”一行漏掉了它。"),
        OBS("Share price", "股价",
            "SAH fell 8.4% from the eve of the outage to the Item 1.05 8-K, against +4.9% for the consumer ETF; on the days after each filing it moved by about 1% or less. On the results day with the $30.0 million estimate it rose 3.4% while the market fell.",
            "从停机前一天到 Item 1.05 8-K，SAH 下跌 8.4%，可选消费 ETF 上涨 4.9%；每份申报次日的波动约在 1% 以内。公布 3,000 万美元估计的业绩日，大盘下跌，SAH 上涨 3.4%。"),
    ],
)
TIMELINE_FIX["SAH"] = {
    ("2024-10-24", "q241024"): B("10-Q: outage cut Q3 pre-tax income by about $17.2 million", "10-Q：停机使三季度税前利润减少约 1,720 万美元"),
    ("2025-02-19", "k250219"): B("10-K: Item 1C names the CDK outage; 2024 effect about $47.2 million", "10-K：Item 1C 点名 CDK 停机；2024 年影响约 4,720 万美元"),
    ("2025-04-24", "q250424"): B("10-Q: $30.0 million of cyber insurance proceeds, after $10.0 million in Q4 2024", "10-Q：网络保险赔付 3,000 万美元（2024 年 Q4 已获 1,000 万美元）"),
    ("2025-10-23", "q251023"): B("10-Q: $40.0 million of insurance proceeds in nine months; no more in Q3", "10-Q：前九个月保险赔付 4,000 万美元；三季度无新增"),
}


def patch_sah(d):
    d["materiality"] = [
        {"from": "2024-06-21", "to": "2024-07-05", "text": B("Not yet determined (Item 8.01)", "尚未确定（Item 8.01）")},
        {"from": "2024-07-05", "to": "2024-08-05", "text": B("Reasonably likely material to Q2", "很可能对 Q2 重大"), "tone": "material"},
        {"from": "2024-08-05", "to": "2025-02-19", "text": B("Material to Q2; not beyond", "对 Q2 重大；此外不重大"), "tone": "material"},
    ]
    for g in d["rail"]:
        if g["h"]["en"] == "Incident":
            for row in g["rows"]:
                if isinstance(row[0], dict) and row[0]["en"] == "First 8-K":
                    row[0] = B("First Item 1.05 8-K", "首份 Item 1.05 8-K")
                if isinstance(row[0], dict) and row[0]["en"] == "Days to 8-K":
                    row[0] = B("Days to Item 1.05 8-K", "距 Item 1.05 8-K 天数")
            first = [B("First 8-K (Item 8.01)", "首份 8-K（Item 8.01）"), B("21 Jun 2024", "2024年6月21日")]
            if first not in g["rows"]:
                g["rows"].insert(1, first)
        if g["h"]["en"] == "Key figures":
            g["rows"] = [r for r in g["rows"] if not (isinstance(r[0], dict) and r[0]["en"].startswith("Cyber insurance proceeds"))]
            for row in ([B("Estimated effect on 2024 pre-tax income", "对 2024 年税前利润的估计影响"), [B("≈ $47.2 million", "约 4,720 万美元"), "k250219"]],
                        [B("Cyber insurance proceeds, Q4 2024", "网络保险赔付，2024 年 Q4"), [B("$10.0 million", "1,000 万美元"), "q250424"]],
                        [B("Cyber insurance proceeds, 2025", "网络保险赔付，2025 年"), [B("$40.0 million", "4,000 万美元"), "k260223"]]):
                if row not in g["rows"]:
                    g["rows"].append(row)
    o = b1.sec(d, "Outcome")
    o["h"] = B("An estimated $47.2 million hit to 2024 pre-tax income, then insurance proceeds", "估计使 2024 年税前利润减少 4,720 万美元，之后获保险赔付")
    for p in o["ps"]:
        if p["en"].startswith("The 10-Q filings for 2025 report cyber insurance proceeds"):
            p["en"] = ("The 10-Q filings estimate that the outage cut pre-tax income by about $30.0 million in the second quarter of 2024 and $17.2 million in the third; the 10-K puts 2024 at about $47.2 million. "
                       "Cyber insurance proceeds were then recognised as income: $10.0 million in the fourth quarter of 2024, $30.0 million in the first quarter of 2025 and $10.0 million in the second, $40.0 million for 2025. "
                       "<a data-src='q241024'></a> <a data-src='k250219'></a> <a data-src='q250424'></a> <a data-src='q250724'></a> <a data-src='k260223'></a>")
            p["zh"] = ("10-Q 估计停机使 2024 年二季度税前利润减少约 3,000 万美元，三季度减少 1,720 万美元；10-K 称 2024 年合计约 4,720 万美元。"
                       "之后网络保险赔付确认为收益：2024 年四季度 1,000 万美元，2025 年一季度 3,000 万美元、二季度 1,000 万美元，2025 年合计 4,000 万美元。"
                       "<a data-src='q241024'></a> <a data-src='k250219'></a> <a data-src='q250424'></a> <a data-src='q250724'></a> <a data-src='k260223'></a>")
    m = b1.sec(d, "Materiality wording")
    b1.add_quotes(m, [
        Q("x8_1", "While this incident has had, and is likely to continue to have, a negative impact on the Company’s business operations until the relevant systems are fully restored, the Company has not yet determined whether the incident is reasonably likely to have a material impact on the Company’s financial condition or results of operations.",
          "虽然事件已经并很可能继续对公司业务运营产生负面影响，直到相关系统完全恢复，但公司尚未确定事件是否合理可能对公司的财务状况或经营成果产生重大影响。", "8-K (Item 8.01) · 21 Jun 2024", "8-K（Item 8.01）· 2024年6月21日"),
        Q("k8_2", "Based on the information available to the Company on the date hereof, the Company has concluded that the Incident is not reasonably likely to have a material impact on the Company’s financial condition or its current or future business or results of operations, except as disclosed herein.",
          "根据提交日公司掌握的信息，公司认定，除本文所披露者外，事件不太可能对公司的财务状况或当前、未来的业务或经营成果产生重大影响。", "8-K/A · 5 Aug 2024", "8-K/A · 2024年8月5日"),
    ])


# ---------------------------------------------------------------- HAL
HL = b1.SEC + "45012/"
DEEP["HAL"] = dict(
    zoom=["2024-08-12", "2024-10-21"],
    src_add={"c_sec": HL + "000004501224000067/filename1.htm"},
    sources_add=[("c_sec", B("Halliburton reply to SEC staff comment (CORRESP) · 15 Nov 2024", "哈里伯顿回复 SEC 审阅意见（CORRESP）· 2024年11月15日"))],
    ex={
        "timeline": {
            "title": B("The 8-K said no material financial impact; the reply to the SEC and the next two 10-Ks call the incident material",
                       "8-K 称没有重大财务影响；给 SEC 的回复和之后两份 10-K 都称事件重大"),
            "src": B("Source: SEC EDGAR, Halliburton 8-K (Item 8.01) accepted after the close on 22 Aug 2024, 8-K (Item 1.05) of 3 Sep 2024, 10-Q filings for Q3 2024 and Q3 2025, 10-K filings for fiscal 2023–2025, and Halliburton’s reply of 15 Nov 2024 to an SEC staff comment. The left panel zooms into mid-Aug – late Oct 2024.",
                     "来源：SEC EDGAR，哈里伯顿 2024年8月22日 收盘后受理的 8-K（Item 8.01）、2024年9月3日 8-K（Item 1.05）、2024 年三季度和 2025 年三季度 10-Q、2023 至 2025 财年 10-K，以及哈里伯顿 2024年11月15日 对 SEC 审阅意见的回复。左侧面板放大显示 2024年8月中旬至10月下旬。"),
        },
        "matrix": {
            "title": B("Both Item 1C sections in the data call the intrusion material, yet the rule-coded “prior incident” row stays off",
                       "数据中的两份 Item 1C 都称这次入侵重大，但规则编码的“提及过往事件”一行始终为否"),
            "src": B("Source: Item 1C of the 10-K for fiscal 2024 and 2025. The fiscal 2023 Item 1C, filed before the incident, is not in this project’s data and was read by hand. Rows are rule-coded by this project’s pipeline; the incident sentences were read by hand (see the text).",
                     "来源：2024、2025 财年 10-K 的 Item 1C。事发前提交的 2023 财年 Item 1C 不在本项目数据中，为人工阅读。各行由本项目的规则编码得出；涉及事件的句子为人工阅读原文（见正文）。"),
        },
    },
    mat_first=Q("k8_1", "As of the date of this Current Report on Form 8-K, the Company believes that the incident has not had, and is not reasonably likely to have, a material impact on the Company’s financial condition or results of operations.",
                "截至本 8-K 报告日，公司认为事件没有、也不太可能对公司的财务状况或经营成果产生重大影响。", "8-K (Item 1.05) · 3 Sep 2024", "8-K（Item 1.05）· 2024年9月3日"),
    outcome_add=[
        B("The $35 million is a separate line, “Cybersecurity incident”, in impairments and other charges for the third quarter of 2024; the 10-Q gives no breakdown. The results release adds that lost or delayed revenue from the incident and Gulf of Mexico storms together cut adjusted earnings by $0.02 a share. In the third quarter of 2025, $10 million of the accrual was released. That is one charge and a partial reversal, not costs over several periods, so this page has no cost chart. <a data-src='q241107'></a> <a data-src='e_q3'></a> <a data-src='q251024'></a>",
          "3,500 万美元单独列为 2024 年三季度“减值及其他费用”中的“网络安全事件”一行；10-Q 没有给出明细。业绩新闻稿补充说，事件和墨西哥湾风暴造成的收入损失或延迟合计使调整后每股收益减少 0.02 美元。2025 年三季度，1,000 万美元的计提被转回。这是一笔费用及其部分转回，不是多个期间的成本，因此本页不画成本图。<a data-src='q241107'></a> <a data-src='e_q3'></a> <a data-src='q251024'></a>"),
    ],
    outcome_quotes=[
        Q("q251024", "Offsetting these charges d uring the three months ended September 30, 2025 , were a release of accruals related to a cybersecurity incident from the third quarter of 2024 for $ 10 million and a gain of $ 6 million related to an equity investment.",
          "抵消这些费用的是，截至 2025年9月30日 的三个月内，转回与 2024 年三季度网络安全事件相关的计提 1,000 万美元，以及一项股权投资收益 600 万美元。", "10-Q Q3 2025 · notes", "10-Q 2025 年 Q3 · 附注"),
    ],
    i1c_ps=[B(
        "The 10-K for 2023, filed on 6 February 2024, has an Item 1C, but this project’s data does not hold it, so the matrix starts in fiscal 2024. Read by hand, the fiscal 2023 version describes the same incident process and a CISO in the role since 2021. The fiscal 2024 Item 1C says the August 2024 intrusion, in which information was exfiltrated, was one “which we determined was a material event”; the fiscal 2025 version calls it “a material cybersecurity incident”. The rule-coded “prior incident” row is off in both years although the incident is named. The CISO is described differently each year: in fiscal 2024 as reporting to the Executive Vice President of Administration and Chief Human Resources Officer, in fiscal 2025 to the Executive Vice President and Chief Administrative Officer.",
        "2024年2月6日 提交的 2023 财年 10-K 有 Item 1C，但本项目数据中没有，所以矩阵从 2024 财年开始。人工阅读原文：2023 财年版本描述了同样的事件处理流程，CISO 自 2021 年起任职。2024 财年 Item 1C 称，2024 年 8 月的入侵（信息被窃取）是“我们认定为重大事件”的一起；2025 财年版本称之为“重大网络安全事件”。规则编码的“提及过往事件”一行两年都为否，但事件已被点名。各年对 CISO 的描述不同：2024 财年向行政执行副总裁兼首席人力资源官汇报，2025 财年向执行副总裁兼首席行政官汇报。")],
    i1c_quotes=[
        Q("k240206", "Our CISO has served in that role since 2021.",
          "我们的 CISO 自 2021 年起担任该职务。", "10-K FY2023 · Item 1C (before the incident)", "10-K 2023 财年 · Item 1C（事发前）"),
        Q("k260206", "We have experienced cybersecurity incidents and attempted breaches in the past, one of which resulted in an unauthorized third party gaining access to certain of our systems and exfiltrating information from those systems, which we determined was a material cybersecurity incident as previously disclosed in a Form 8-K we filed with the SEC on September 3, 2024.",
          "我们过去曾遭遇网络安全事件和未遂入侵，其中一起导致未经授权的第三方访问了我们的部分系统并窃取信息，我们认定这是一起重大网络安全事件，已在 2024年9月3日 向 SEC 提交的 8-K 中披露。", "10-K FY2025 · Item 1C", "10-K 2025 财年 · Item 1C"),
    ],
    obs=[
        OBS("Timing", "节奏",
            "Reuters reported the attack on the evening of 21 August, the day Halliburton became aware of it. The Item 8.01 8-K followed after the close the next day, and the Item 1.05 8-K 13 days after awareness, before the open on 3 September. No 8-K/A followed.",
            "路透社在哈里伯顿得知攻击的 8月21日 晚间报道了此事。Item 8.01 8-K 于次日收盘后提交，Item 1.05 8-K 在得知后 13 天、于 9月3日开盘前提交。此后没有 8-K/A。"),
        OBS("Wording", "措辞",
            "The filings do not contradict each other once the scopes are separated, but they read differently. The 8-K said no material impact on financial condition or results; in November Halliburton told the SEC the incident “had become material” on qualitative grounds (the outage of critical systems and the data taken); the 10-Ks call it “a material event” and “a material cybersecurity incident”. This page keeps the hand code “not material”, which covers the 8-K’s financial statement.",
            "区分范围后，这些申报并不互相矛盾，但读起来不同。8-K 称对财务状况或经营成果没有重大影响；11 月哈里伯顿对 SEC 说，基于定性因素（关键系统停机和被窃数据），事件“已变得重大”；10-K 称之为“重大事件”和“重大网络安全事件”。本页保留人工编码“不重大”，它针对的是 8-K 的财务表述。"),
        OBS("Cost channel", "成本渠道",
            "A single $35 million charge in the third quarter of 2024, $10 million of which was released a year later; the results release also cites lost or delayed revenue, combined with storms, of $0.02 a share.",
            "2024 年三季度一笔 3,500 万美元的费用，一年后转回 1,000 万美元；业绩新闻稿还提到事件与风暴合计造成的收入损失或延迟，影响每股 0.02 美元。"),
        OBS("Item 1C", "Item 1C",
            "From fiscal 2024 Item 1C names the intrusion and calls it material; the rule-coded “prior incident” row misses it, and the fiscal 2023 Item 1C is missing from the data.",
            "从 2024 财年起 Item 1C 点名入侵并称其重大；规则编码的“提及过往事件”一行漏掉了它，2023 财年 Item 1C 也不在数据中。"),
        OBS("Share price", "股价",
            "HAL rose 2.0% the day after the Item 8.01 8-K with the market and fell 4.0% on the Item 1.05 day, more than the energy ETF (−2.5%). Over the window it lost 12.2% while XLE gained 1.8%.",
            "Item 8.01 8-K 次日 HAL 随大盘上涨 2.0%，Item 1.05 申报当天下跌 4.0%，跌幅大于能源 ETF（−2.5%）。整个窗口 HAL 下跌 12.2%，XLE 上涨 1.8%。"),
    ],
)
TIMELINE_FIX["HAL"] = {
    ("2024-02-06", "k240206"): B("Last annual report before the incident; has an Item 1C that is not in this project’s data",
                                 "事发前最后一份年报；有 Item 1C，但不在本项目数据中"),
    ("2026-02-06", "k260206"): B("10-K: Item 1C calls it “a material cybersecurity incident”", "10-K：Item 1C 称之为“重大网络安全事件”"),
}


def patch_hal(d):
    s = b1.sec(d, "Background")
    for p in s["ps"]:
        p["en"] = p["en"].replace("This project’s data holds no Item 1C from an annual report filed before the incident.",
                                  "Its last annual report before the incident, the 10-K filed on 6 Feb 2024, has an Item 1C, but this project’s data does not hold it; it was read by hand. <a data-src='k240206'></a>")
        p["zh"] = p["zh"].replace("本项目数据中没有事发前年报的 Item 1C。",
                                  "事发前最后一份年报（2024年2月6日 提交的 10-K）有 Item 1C，但本项目数据中没有，为人工阅读。<a data-src='k240206'></a>")
    d["materiality"] = [
        {"from": "2024-08-22", "to": "2024-09-03", "text": B("Being assessed (Item 8.01)", "正在评估（Item 8.01）")},
        {"from": "2024-09-03", "to": "2025-02-12", "text": B("Not reasonably likely to be material (8-K)", "不太可能重大（8-K）")},
        {"from": "2025-02-12", "to": "2026-02-06", "text": B("10-K: “a material event”", "10-K：“重大事件”")},
    ]
    for g in d["rail"]:
        if g["h"]["en"] == "Incident":
            for row in g["rows"]:
                if isinstance(row[0], dict) and row[0]["en"] == "First 8-K":
                    row[0] = B("First Item 1.05 8-K", "首份 Item 1.05 8-K")
                if isinstance(row[0], dict) and row[0]["en"] == "Days to 8-K":
                    row[0] = B("Days to Item 1.05 8-K", "距 Item 1.05 8-K 天数")
            first = [B("First 8-K (Item 8.01)", "首份 8-K（Item 8.01）"), B("22 Aug 2024, after the close", "2024年8月22日 收盘后")]
            if first not in g["rows"]:
                g["rows"].insert(1, first)
    m = b1.sec(d, "Materiality wording")
    para = B("The SEC staff asked in a letter dated 17 October 2024, which Halliburton says it received on 7 November, why it had filed under Item 1.05 and whether the incident was material. Halliburton replied on 15 November that the incident had become material as further facts emerged after the Item 8.01 filing, citing the outage of critical business systems and the nature and scope of the information exfiltrated. SEC correspondence is made public only after a review ends, so investors could not see this exchange at the time. <a data-src='c_sec'></a>",
             "SEC 工作人员在 2024年10月17日 的信中（哈里伯顿称于 11月7日 收到）询问公司为何按 Item 1.05 申报、事件是否重大。哈里伯顿于 11月15日 回复称，Item 8.01 申报后又发现了更多事实，事件已变得重大，理由是关键业务系统停机以及被窃信息的性质和范围。SEC 往来函件要在审阅结束后才公开，所以投资者当时看不到这次往来。<a data-src='c_sec'></a>")
    if para not in m["ps"]:
        m["ps"].append(para)
    b1.add_quotes(m, [
        Q("x8_1", "The Company’s ongoing investigation and response include restoration of its systems and assessment of materiality.",
          "公司正在进行的调查和应对包括恢复系统和评估重大性。", "8-K (Item 8.01) · 22 Aug 2024", "8-K（Item 8.01）· 2024年8月22日"),
        Q("c_sec", "Response : The Company filed under Item 1.05 because it concluded that the cybersecurity incident had become material due to the discovery of additional facts after the Company initially disclosed preliminary details of the incident on Form 8-K under Item 8.01 on August 23, 2024.",
          "答复：公司按 Item 1.05 申报，是因为在 2024年8月23日 按 Item 8.01 初步披露事件后又发现了更多事实，公司认定该网络安全事件已变得重大。", "Halliburton reply to SEC staff (CORRESP) · 15 Nov 2024", "哈里伯顿回复 SEC 工作人员（CORRESP）· 2024年11月15日"),
    ])


PATCH = {"COR": patch_cor, "DBX": patch_dbx, "BDN": patch_bdn, "SAH": patch_sah, "HAL": patch_hal}


def fix_timeline(cid):
    fix = TIMELINE_FIX.get(cid)
    if not fix:
        return
    f = b1.CASES_DIR / f"{cid}.json"
    bk = b1.BACKUP / f"{cid}_20261208_pre_deep.json"
    if not bk.exists():
        b1.BACKUP.mkdir(exist_ok=True)
        bk.write_bytes(f.read_bytes())
    d = json.loads(f.read_text(encoding="utf-8"))
    for t in d["timeline"]:
        if (t["d"], t["src"]) in fix:
            t["desc"] = fix[(t["d"], t["src"])]
    f.write_text(json.dumps(d, ensure_ascii=False, indent=1), encoding="utf-8")


def build(cid):
    if cid not in DEEP:            # pointer pages (e.g. COR-2): only the shared timeline corrections
        fix_timeline(cid)
        return
    b1.DEEP[cid] = DEEP[cid]
    b1.build(cid)
    fix_timeline(cid)
    if cid in PATCH:
        f = b1.CASES_DIR / f"{cid}.json"
        d = json.loads(f.read_text(encoding="utf-8"))
        PATCH[cid](d)
        f.write_text(json.dumps(d, ensure_ascii=False, indent=1), encoding="utf-8")


if __name__ == "__main__":
    for cid in sys.argv[1:] or list(DEEP):
        build(cid)
