"""python -I scripts/cases/build_deep_batch1.py [ID ...]

Deep modules for batch 1 (CNDT, T, VFC, FAF, MSFT, SSB), per web/DESIGN.md §7B.9 and the UNH template:
zoomed timeline, cost chart (only where the filings give per-period figures), primary-text quotes (first Item 1.05
materiality sentence, amendment, 10-Q/10-K, Item 1C before/after), an "Observations" section, and finding-style
exhibit titles with sources. Run after scripts/cases/merge_price.py; idempotent. Backs up each case once to
web/_backup/<ID>_20261208_pre_deep.json before the first write.

Every quote is checked against the cached EDGAR text by tests/test_deep_batch1.py (quotes must be verbatim; "…"
marks a cut). Figures are as disclosed; nothing is estimated or derived.
"""
import json
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
CASES_DIR = ROOT / "web/data/cases"
BACKUP = ROOT / "web/_backup"
SEC = "https://www.sec.gov/Archives/edgar/data/"


def B(en, zh):
    return {"en": en, "zh": zh}


def Q(src, text, zh, cite_en, cite_zh):
    return {"src": src, "text": text, "gl": B("", zh), "cite": B(cite_en, cite_zh)}


def OBS(label_en, label_zh, en, zh):
    return B(f"<strong>{label_en}.</strong> {en}", f"<strong>{label_zh}。</strong>{zh}")


NO_COST = B("No per-period cost was disclosed in the filings, so this page has no cost chart.",
            "申报文件未披露逐期成本，因此本页不画成本图。")

DEEP = {}

# ---------------------------------------------------------------- CNDT
DEEP["CNDT"] = dict(
    zoom=["2025-01-01", "2025-05-25"],
    ex={
        "timeline": {
            "title": B("One Item 1.05 filing, 91 days after the disruption; the cost figure came three weeks later in the 10-Q",
                       "中断 91 天后才有唯一一份 Item 1.05 申报；成本数字三周后随 10-Q 公布"),
            "src": B("Source: SEC EDGAR, Conduent 8-K (Item 1.05) of 14 Apr 2025, 10-Q filings for Q1 2025 – Q3 2026 and 10-K filings for fiscal 2024 and 2025. The left panel zooms into Jan–May 2025.",
                     "来源：SEC EDGAR，Conduent 2025年4月14日 8-K（Item 1.05）、2025 年 Q1 至 2026 年 Q3 的 10-Q、2024 与 2025 财年 10-K。左侧面板放大显示 2025年1–5月。"),
        },
        "cost": {
            "title": B("The cyber-event liability fell from $22 million to nil within a year; an $80 million settlement payable appeared in September 2026",
                       "网络事件负债一年内从 2,200 万美元降为零；2026 年 9 月出现 8,000 万美元应付和解款"),
            "src": B("Source: Conduent 10-Q and 10-K filings, other current liabilities at each quarter end (a balance, not an expense), $ millions; the basis differs by company, as each discloses it. The bars are balances at the date, not expense for the quarter. Mar and Jun 2026: the line is still listed in the 10-Q, with a dash (nil) against $8 million at 31 Dec 2025; it is not missing and was not moved to another line.",
                     "来源：Conduent 各期 10-Q 与 10-K 中“其他流动负债”附注，各季末余额（余额，不是费用），单位百万美元；口径因公司披露而异。柱子是时点余额，不是当季费用。2026 年 3 月和 6 月：10-Q 仍列出这一行，本期为“—”（零），上年末为 800 万美元；不是缺数，也没有转入其他行。"),
        },
        "matrix": {
            "title": B("Item 1C’s practices did not change; the fiscal 2025 version names the January 2025 event as the exception to its “no material effect” sentence",
                       "Item 1C 的各项做法没有变化；2025 财年版本把 2025 年 1 月事件列为“无重大影响”一句的例外"),
            "src": B("Source: Item 1C of the 10-K for fiscal 2023, 2024 and 2025. Rows are rule-coded by this project’s pipeline; the exception sentence was read by hand (see the text).",
                     "来源：2023、2024、2025 财年 10-K 的 Item 1C。各行由本项目的规则编码得出；例外句为人工阅读原文（见正文）。"),
        },
    },
    cost={
        "label": B("Reported balances", "报告余额"),
        "series": [
            {"k": "liab", "label": B("Direct response costs – cyber event liabilities", "直接应对成本——网络事件负债"), "color": "primary"},
            {"k": "settle", "label": B("Cyber settlement payable", "应付网络事件和解款"), "color": "cat-2"},
        ],
        "bars": [
            {"label": B("Mar 2025", "2025.3"), "src": "q250507", "vals": {"liab": 22}},
            {"label": B("Jun 2025", "2025.6"), "src": "q250806", "vals": {"liab": 22}},
            {"label": B("Sep 2025", "2025.9"), "src": "q251107", "vals": {"liab": 16}},
            {"label": B("Dec 2025", "2025.12"), "src": "k260219", "vals": {"liab": 8}},
            {"label": B("Mar 2026", "2026.3"), "src": "q260511", "vals": {"liab": 0}},
            {"label": B("Jun 2026", "2026.6"), "src": "q260810", "vals": {"liab": 0}},
            {"label": B("Sep 2026", "2026.9"), "src": "q261105", "vals": {"settle": 80}},
        ],
        "note": B(
            "Expense: the 10-Q for Q1 2025 recorded <strong>$25 million</strong> of direct response costs; the Q3 2026 10-Q shows the same $25 million for the first nine months of 2025. The 10-Qs do not say how the last $8 million was settled; the Q2 2026 10-Q mentions “higher January 2025 Cyber Event-related payments” in operating cash flow. At 30 Sep 2026 the $80 million settlement payable sits beside an <strong>$80 million cyber insurance recovery receivable</strong>, and the 10-Q says the insurers will fund the settlement. <a data-src=\"q250507\">10-Q Q1 2025 ↗</a> <a data-src=\"q260810\">10-Q Q2 2026 ↗</a> <a data-src=\"q261105\">10-Q Q3 2026 ↗</a>",
            "费用：2025 年 Q1 的 10-Q 计入 <strong>2,500 万美元</strong>直接应对成本；2026 年 Q3 的 10-Q 显示 2025 年前九个月同为 2,500 万美元。10-Q 没有说明最后 800 万美元如何了结；2026 年 Q2 的 10-Q 在经营现金流中提到“与 2025 年 1 月网络事件相关的付款增加”。2026年9月30日，8,000 万美元应付和解款旁边是 <strong>8,000 万美元应收网络保险赔款</strong>，10-Q 称和解款由保险公司出资。<a data-src=\"q250507\">10-Q 2025 年 Q1 ↗</a> <a data-src=\"q260810\">10-Q 2026 年 Q2 ↗</a> <a data-src=\"q261105\">10-Q 2026 年 Q3 ↗</a>"),
    },
    outcome_ex="cost",
    outcome_quotes=[
        Q("q250507", "…primarily driven by $25 million of direct response costs related to the cyber event.",
          "（一季度销售及管理费用上升）主要由于与网络事件相关的 2,500 万美元直接应对成本。", "10-Q Q1 2025 · MD&amp;A", "10-Q 2025 年 Q1 · MD&amp;A"),
        Q("q261105", "Conduent's insurers will fund the settlement of $80 million into a non-reversionary settlement fund…",
          "Conduent 的保险公司将把 8,000 万美元和解款注入一个不可返还的和解基金。", "10-Q Q3 2026", "10-Q 2026 年 Q3"),
    ],
    i1c_ps=[B(
        "Between the 10-K filed on 19 Feb 2025 and the one filed on 19 Feb 2026, Item 1C went from 1,310 to 1,381 words, and the rule-coded practices did not change. The rule coding finds no past-incident mention in either. Read by hand, the earlier Item 1C, filed 37 days after the disruption, does not mention it; the later one names the January 2025 Cyber Event as the one exception to its “no material effect” sentence.",
        "从 2025年2月19日 提交的 10-K 到 2026年2月19日 提交的 10-K，Item 1C 从 1,310 词变为 1,381 词，规则编码的各项做法没有变化，规则编码在两份中都没有找到过往事件。人工阅读原文：前一份 Item 1C 在中断发生 37 天后提交，没有提到这次中断；后一份把 2025 年 1 月网络事件列为“无重大影响”一句的唯一例外。")],
    i1c_quotes=[
        Q("k250219", "As of the date of this report, we do not believe that any risks from cybersecurity threats, including as a result of any known cybersecurity incidents, have materially affected, or are reasonably likely to materially affect, the Company.",
          "截至本报告日，我们认为任何网络安全威胁风险（包括任何已知网络安全事件造成的风险）均未对公司产生重大影响，也不太可能产生重大影响。", "10-K FY2024 · Item 1C", "10-K 2024 财年 · Item 1C"),
        Q("k260219", "…apart from the January 2025 Cyber Event (for which we maintain a liability on the Consolidated Balance Sheet for our expected remaining cash outlay), we do not believe that any risks from cybersecurity threats… have materially affected, or are reasonably likely to materially affect, the Company.",
          "除 2025 年 1 月网络事件（我们在合并资产负债表上为预计剩余现金支出保留了负债）外，我们认为任何网络安全威胁风险均未对公司产生重大影响，也不太可能产生重大影响。", "10-K FY2025 · Item 1C", "10-K 2025 财年 · Item 1C"),
    ],
    obs=[
        OBS("Timing", "节奏",
            "The only 8-K came 91 days after the disruption, once outside experts had confirmed that the stolen files held personal information. The 10-K filed in between (19 February) does not mention the disruption. No amendment followed.",
            "唯一一份 8-K 在中断后 91 天提交，此前外部专家确认被窃文件含有个人信息。其间提交的 10-K（2月19日）没有提到这次中断。此后没有修订。"),
        OBS("Wording", "措辞",
            "The 8-K separated the two questions: operations were not materially affected, but the notification expenses were material. The pipeline’s automatic code, “no statement”, does not capture that split.",
            "8-K 把两个问题分开：运营未受重大影响，但通知费用是重大的。流水线的自动编码“无表述”没有反映这种区分。"),
        OBS("Cost channel", "成本渠道",
            "The $25 million figure reached investors with the Q1 2025 results and 10-Q, 23 days after the 8-K. The related liability was down to nil by 31 March 2026. The $80 million class settlement appears in the Q3 2026 10-Q with an equal insurance receivable.",
            "2,500 万美元这一数字随 2025 年一季度业绩和 10-Q 公布，比 8-K 晚 23 天。相关负债到 2026年3月31日 降为零。8,000 万美元集体和解款出现在 2026 年 Q3 的 10-Q 中，同时列有等额的应收保险赔款。"),
        OBS("Item 1C", "Item 1C",
            "The fiscal 2025 Item 1C carves the January 2025 event out of its “no material effect” sentence; the fiscal 2024 version has no exception. The rule-coded practices are the same in all three years.",
            "2025 财年 Item 1C 把 2025 年 1 月事件从“无重大影响”一句中单独列出；2024 财年版本没有例外。三年规则编码的各项做法相同。"),
        OBS("Share price", "股价",
            "Most of the window’s fall came before the 8-K (−36.7% from 3 March to 14 April, during the tariff sell-off). On the first trading day after the 8-K CNDT fell 2.8%; the three largest later moves came on days with no company filing.",
            "窗口内的大部分跌幅出现在 8-K 之前（3月3日至4月14日 −36.7%，正值关税抛售）。8-K 后第一个交易日 CNDT 下跌 2.8%；之后最大的三次波动都出现在公司没有申报的日子。"),
    ],
    rail_add=[[B("Class settlement (insurer-funded)", "集体和解（保险公司出资）"), [B("$80 million", "8,000 万美元"), "q261105"]]],
)

# ---------------------------------------------------------------- T
DEEP["T"] = dict(
    zoom=["2024-04-05", "2024-08-10"],
    ex={
        "timeline": {
            "title": B("84 days from the threat actor’s claim to the 8-K, after two Justice Department delay findings; no amendment followed",
                       "从攻击者声称得手到 8-K 用了 84 天，其间司法部两次认定可推迟披露；此后没有修订"),
            "src": B("Source: SEC EDGAR, AT&amp;T 8-K (Item 1.05) of 12 Jul 2024, 10-Q for Q2 2024 and 10-K filings for fiscal 2023–2025. The left panel zooms into Apr–Aug 2024.",
                     "来源：SEC EDGAR，AT&amp;T 2024年7月12日 8-K（Item 1.05）、2024 年 Q2 的 10-Q、2023 至 2025 财年 10-K。左侧面板放大显示 2024年4–8月。"),
        },
        "matrix": {
            "title": B("Item 1C’s practices did not change; its “no material effect” sentence was reworded to cover previous incidents",
                       "Item 1C 的各项做法没有变化；“无重大影响”一句改写为涵盖以往事件"),
            "src": B("Source: Item 1C of the 10-K for fiscal 2023, 2024 and 2025. Rows are rule-coded by this project’s pipeline. The “no material effect” row turns off after fiscal 2023 because the rule did not match the reworded sentence, which is still there (see the text).",
                     "来源：2023、2024、2025 财年 10-K 的 Item 1C。各行由本项目的规则编码得出。“无重大影响”一行在 2023 财年之后变为未提及，是因为规则没有匹配到改写后的句子，原文中这句仍在（见正文）。"),
        },
    },
    mat_first=Q("k8_1", "As of the date of this filing, this incident has not had a material impact on AT&T’s operations, and AT&T does not believe that this incident is reasonably likely to materially impact AT&T’s financial condition or results of operations.",
                "截至申报日，该事件未对 AT&T 的运营产生重大影响，AT&T 也认为该事件不太可能对其财务状况或经营成果产生重大影响。", "8-K · 12 Jul 2024", "8-K · 2024年7月12日"),
    outcome_add=[NO_COST],
    outcome_quotes=[
        Q("q240725", "For example, in July 2024, the Company disclosed a cybersecurity incident on Item 1.05 of Form 8-K relating to the copying of mobile customer call data.",
          "例如，公司于 2024 年 7 月按 8-K 表格 Item 1.05 披露了一起与移动客户通话数据被复制有关的网络安全事件。", "10-Q Q2 2024 · Risk factors", "10-Q 2024 年 Q2 · 风险因素"),
    ],
    i1c_ps=[B(
        "Between the 10-K filed on 23 Feb 2024 and the one filed on 9 Feb 2026, Item 1C went from 958 to 1,005 words, and the rule-coded practices did not change. The “no material effect” row turns off after fiscal 2023, but read by hand the sentence is still there: from fiscal 2024 it speaks of “risks from cybersecurity threats, including as a result of any previous cybersecurity incidents”. Item 1C does not name the April 2024 incident; the risk factors do.",
        "从 2024年2月23日 提交的 10-K 到 2026年2月9日 提交的 10-K，Item 1C 从 958 词变为 1,005 词，规则编码的各项做法没有变化。“无重大影响”一行在 2023 财年之后变为未提及，但人工阅读原文，这句话仍在：从 2024 财年起改为“网络安全威胁风险，包括任何以往网络安全事件造成的风险”。Item 1C 没有点名 2024 年 4 月的事件，风险因素部分点名了。")],
    i1c_quotes=[
        Q("k240223", "In 2023, we did not identify and were not aware of any cybersecurity breaches that we believe have materially affected or are reasonably likely to materially affect our business strategy, results of operations, or financial condition.",
          "2023 年，我们没有发现、也不知道任何我们认为已经或合理可能对业务战略、经营成果或财务状况产生重大影响的网络安全入侵。", "10-K FY2023 · Item 1C", "10-K 2023 财年 · Item 1C"),
        Q("k250212", "In 2024, we did not identify and were not aware of any risks from cybersecurity threats, including as a result of any previous cybersecurity incidents, that we believe have materially affected or are reasonably likely to materially affect our business strategy, results of operations or financial condition.",
          "2024 年，我们没有发现、也不知道任何我们认为已经或合理可能对业务战略、经营成果或财务状况产生重大影响的网络安全威胁风险，包括任何以往网络安全事件造成的风险。", "10-K FY2024 · Item 1C", "10-K 2024 财年 · Item 1C"),
    ],
    obs=[
        OBS("Timing", "节奏",
            "The 8-K came 84 days after AT&amp;T learned of the claim. It says the Justice Department found on 9 May and again on 5 June that a delay was warranted under Item 1.05(c). It is the only 8-K for the incident.",
            "8-K 在 AT&amp;T 获悉攻击者声称后 84 天提交。8-K 称司法部在 5月9日 和 6月5日 两次认定可依 Item 1.05(c) 推迟披露。这是该事件唯一的 8-K。"),
        OBS("Wording", "措辞",
            "From the 8-K on, the stance is the same: no material impact on operations and not reasonably likely to be material to financial condition or results. The XBRL material-effect flag in the next two 10-Ks is false.",
            "从 8-K 起立场一直相同：对运营没有重大影响，对财务状况或经营成果也不太可能重大。之后两份 10-K 的 XBRL 重大影响标记均为 false。"),
        OBS("Cost channel", "成本渠道",
            "No filing gives a cost figure for the incident. The later 10-Q and 10-Ks mention it once each, as an example in a risk factor.",
            "没有任何申报给出该事件的成本数字。之后的 10-Q 和 10-K 各提到一次，作为风险因素中的例子。"),
        OBS("Item 1C", "Item 1C",
            "The “no material effect” sentence was reworded from “cybersecurity breaches” in fiscal 2023 to “risks from cybersecurity threats, including as a result of any previous cybersecurity incidents” from fiscal 2024. The rule coding reads that as the sentence disappearing.",
            "“无重大影响”一句从 2023 财年的“网络安全入侵”改为 2024 财年起的“网络安全威胁风险，包括任何以往网络安全事件造成的风险”。规则编码把这一改写读成了该句消失。"),
        OBS("Share price", "股价",
            "T closed down 0.3% on the 8-K day. The three largest up days in the window were AT&amp;T’s own results and investor day (+5.2%, +4.6%, +4.6%).",
            "8-K 当日 T 收跌 0.3%。窗口内最大的三个上涨日都是 AT&amp;T 自己的业绩发布和投资者日（+5.2%、+4.6%、+4.6%）。"),
    ],
)

# ---------------------------------------------------------------- VFC
DEEP["VFC"] = dict(
    zoom=["2023-12-01", "2024-02-20"],
    ex={
        "timeline": {
            "title": B("Material to operations in December, not material to results a month later",
                       "12 月称对运营重大，一个月后称对业绩不重大"),
            "src": B("Source: SEC EDGAR, VF Corporation 8-K (Item 1.05) of 18 Dec 2023, 8-K/A of 18 Jan 2024, 8-K of 26 Apr 2024, 10-Q for the quarter ended 30 Dec 2023 and 10-K filings for fiscal 2024–2026. The left panel zooms into Dec 2023 – Feb 2024.",
                     "来源：SEC EDGAR，VF 集团 2023年12月18日 8-K（Item 1.05）、2024年1月18日 8-K/A、2024年4月26日 8-K、截至 2023年12月30日 季度的 10-Q、2024 至 2026 财年 10-K。左侧面板放大显示 2023年12月至2024年2月。"),
        },
        "matrix": {
            "title": B("The first Item 1C after the incident called it not material; the next one no longer names it and is about 200 words shorter",
                       "事发后的第一份 Item 1C 称事件不重大；下一份不再点名事件，篇幅少了约 200 词"),
            "src": B("Source: Item 1C of the 10-K for fiscal 2024, 2025 and 2026, all filed after the incident. Rows are rule-coded by this project’s pipeline; the incident sentences were read by hand (see the text).",
                     "来源：2024、2025、2026 财年 10-K 的 Item 1C，均在事发后提交。各行由本项目的规则编码得出；涉及事件的句子为人工阅读原文（见正文）。"),
        },
    },
    outcome_add=[NO_COST],
    outcome_quotes=[
        Q("q240207", "VF will be seeking reimbursement of costs, expenses and losses stemming from the cyber incident by submitting claims to VF’s cybersecurity insurers. The timing and amount of any such reimbursements are not known at this time.",
          "VF 将向网络安全保险公司提出索赔，以弥补此次网络事件带来的成本、费用和损失。赔付的时间和金额目前尚不清楚。", "10-Q · 7 Feb 2024", "10-Q · 2024年2月7日"),
    ],
    i1c_ps=[B(
        "Only annual reports filed after the incident are in the data, so there is no before-and-after comparison of practices. The text itself changed: the fiscal 2024 Item 1C (973 words) named the December 2023 incident and said its impacts were not material; the fiscal 2025 version (778 words) no longer names it and says only that VF’s systems have been subject to incidents in the past. The rule-coded rows did not change.",
        "数据中只有事发后提交的年报，所以无法比较事发前后的做法。但文本本身有变化：2024 财年 Item 1C（973 词）点名 2023 年 12 月的事件并称其影响不重大；2025 财年版本（778 词）不再点名，只说 VF 的系统过去曾遭遇网络安全事件。规则编码的各行没有变化。")],
    i1c_quotes=[
        Q("k240523", "VF’s IT systems have been subject to cybersecurity incidents in the past, including the previously disclosed December 2023 cybersecurity incident (the “Cyber Incident”). We believe the impacts of the Cyber Incident were not material to VF’s financial condition or results of operations.",
          "VF 的 IT 系统过去曾遭遇网络安全事件，包括此前披露的 2023 年 12 月事件（“网络事件”）。我们认为网络事件的影响对 VF 的财务状况或经营成果并不重大。", "10-K FY2024 · Item 1C", "10-K 2024 财年 · Item 1C"),
        Q("k250522", "VF’s IT systems have been subject to cybersecurity incidents in the past and there is no guarantee that future cybersecurity incidents will not have a material impact in the future.",
          "VF 的 IT 系统过去曾遭遇网络安全事件，无法保证未来的网络安全事件不会产生重大影响。", "10-K FY2025 · Item 1C", "10-K 2025 财年 · Item 1C"),
    ],
    obs=[
        OBS("Timing", "节奏",
            "The 8-K came five days after detection, the amendment a month later, and an 8-K on 26 April 2024 said the investigation had concluded.",
            "8-K 在发现后 5 天提交，修订在一个月后，2024年4月26日 的 8-K 称调查已经结束。"),
        OBS("Wording", "措辞",
            "The first 8-K called the impact on operations material and left the financial effect undetermined. The amendment said the material impact was limited to operations, was no longer ongoing, and was not material to financial condition and results.",
            "首份 8-K 称对运营的影响重大，财务影响尚未确定。修订称重大影响仅限于运营、已不再持续，对财务状况和经营成果并不重大。"),
        OBS("Cost channel", "成本渠道",
            "No filing gives a cost figure. The 10-Q says VF would claim reimbursement from its cyber insurers and that the timing and amount were not known. The only figure on this page, about 4–5 cents a share, comes from Reuters’ report on the results.",
            "没有任何申报给出成本数字。10-Q 称 VF 将向网络保险公司索赔，时间和金额尚不清楚。本页唯一的数字（每股约 4–5 美分）来自路透社对业绩的报道。"),
        OBS("Item 1C", "Item 1C",
            "The fiscal 2024 Item 1C named the incident and called it not material; from fiscal 2025 both statements are gone. The rule-coded practices are the same in all three years.",
            "2024 财年 Item 1C 点名事件并称其不重大；从 2025 财年起这两句都不见了。三年规则编码的各项做法相同。"),
        OBS("Share price", "股价",
            "VFC fell 7.8% on the 8-K day while both ETFs rose 0.6%. The window also holds a results miss, a CFO departure, a portfolio review and an activist campaign.",
            "8-K 当日 VFC 下跌 7.8%，两只 ETF 均上涨 0.6%。窗口内还有业绩不及预期、财务总监离任、业务组合评估和维权投资者行动。"),
    ],
    source_fix={"x8_2": B("8-K (Items 1.01, 2.03, 7.01) · 26 Apr 2024", "8-K（Item 1.01、2.03、7.01）· 2024年4月26日")},
)

# ---------------------------------------------------------------- FAF
DEEP["FAF"] = dict(
    zoom=["2023-11-28", "2024-03-01"],
    src_add={"x8_4": SEC + "1472787/000095017024065359/faf-20240521.htm"},
    sources_add=[("x8_4", B("8-K (Item 7.01) · 28 May 2024", "8-K（Item 7.01）· 2024年5月28日"))],
    timeline_add=[{"d": "2024-05-28", "lane": 0, "src": "x8_4", "label": "8-K", "short": "8-K 7.01",
                   "desc": B("Item 7.01 8-K: investigation concluded; personal information of about 44,000 individuals may have been accessed",
                             "Item 7.01 8-K：调查结束；约 4.4 万人的个人信息可能被访问"), "mat": None}],
    ex={
        "timeline": {
            "title": B("Three Item 1.05 filings in three weeks: “cannot be determined” twice, then material to one quarter",
                       "三周内三份 Item 1.05 申报：两次“无法确定”，随后认定对一个季度重大"),
            "src": B("Source: SEC EDGAR, First American 8-K (Item 1.05) of 22 Dec 2023, 8-K/A of 29 Dec 2023 and 12 Jan 2024, 8-K (Item 7.01) of 28 May 2024, 10-Q for Q1 2024 and 10-K filings for fiscal 2023–2025. The left panel zooms into Dec 2023 – Feb 2024.",
                     "来源：SEC EDGAR，First American 2023年12月22日 8-K（Item 1.05）、2023年12月29日 与 2024年1月12日 8-K/A、2024年5月28日 8-K（Item 7.01）、2024 年 Q1 的 10-Q、2023 至 2025 财年 10-K。左侧面板放大显示 2023年12月至2024年2月。"),
        },
        "matrix": {
            "title": B("Every Item 1C since the incident names it as the one exception to “not materially affected”",
                       "事发后的每份 Item 1C 都把这次事件列为“未受重大影响”的唯一例外"),
            "src": B("Source: Item 1C of the 10-K for fiscal 2023, 2024 and 2025, all filed after the incident. Rows are rule-coded by this project’s pipeline. The “prior incident” row turns off after fiscal 2023, but read by hand all three name the incident (see the text).",
                     "来源：2023、2024、2025 财年 10-K 的 Item 1C，均在事发后提交。各行由本项目的规则编码得出。“提及过往事件”一行在 2023 财年之后变为未提及，但人工阅读原文，三份都点名了这次事件（见正文）。"),
        },
    },
    mat_first=Q("k8_1", "The Company is also assessing the impact of the incident and whether it may have a material impact on its financial condition and results of operations, which at this point cannot be determined.",
                "公司也在评估事件的影响，以及它是否可能对财务状况和经营成果产生重大影响，目前尚无法确定。", "8-K · 22 Dec 2023", "8-K · 2023年12月22日"),
    outcome_add=[
        B("An Item 7.01 8-K of 28 May 2024 said the investigation had concluded and that personal information of about 44,000 individuals may have been accessed. The 10-K for 2024 reports a class action complaint received on 21 June 2024. <a data-src='x8_4'></a> <a data-src='k250221'></a>",
          "2024年5月28日 的 Item 7.01 8-K 称调查已经结束，约 4.4 万人的个人信息可能被未经授权访问。2024 财年 10-K 披露公司于 2024年6月21日 收到一份集体诉讼起诉书。<a data-src='x8_4'></a> <a data-src='k250221'></a>"),
        B("The filings give one figure for one quarter ($11 million in the fourth quarter of 2023) and no per-period series, so this page has no cost chart.",
          "申报只给出一个季度的一个数字（2023 年第四季度 1,100 万美元），没有逐期序列，因此本页不画成本图。"),
    ],
    outcome_quotes=[
        Q("k240221", "Included in this 36 cent shortfall was $11 million of direct expenses related to the incident in our corporate segment including our $5 million insurance retention.",
          "这 36 美分的缺口中，包括公司分部与事件相关的 1,100 万美元直接费用，其中含 500 万美元保险自留额。", "10-K FY2023 · MD&amp;A", "10-K 2023 财年 · MD&amp;A"),
        Q("x8_4", "Based upon our investigation and findings, the Company has determined that personal information pertaining to approximately 44,000 individuals may have been accessed without authorization as a result of the incident.",
          "根据调查结果，公司认定约 4.4 万人的个人信息可能因事件而遭未经授权访问。", "8-K · 28 May 2024", "8-K · 2024年5月28日"),
    ],
    i1c_ps=[B(
        "Only annual reports filed after the incident are in the data, so there is no before-and-after comparison of practices. Read by hand, all three Item 1C sections (fiscal 2023–2025) keep the same sentence: threats have not materially affected the company, with the exception of the fourth-quarter 2023 incident. The rule-coded “prior incident” row turns off after fiscal 2023 although the sentence is still there.",
        "数据中只有事发后提交的年报，所以无法比较事发前后的做法。人工阅读原文，2023 至 2025 财年的三份 Item 1C 都保留同一句话：网络安全威胁未对公司产生重大影响，2023 年第四季度的事件除外。规则编码的“提及过往事件”一行在 2023 财年之后变为未提及，但这句话仍在。")],
    i1c_quotes=[
        Q("k240221", "While the Company has experienced cybersecurity threats to its data and systems, such threats have not materially affected the Company, including our business strategy, results of operations or financial condition, with the exception of an incident in the fourth quarter of 2023…",
          "虽然公司的数据和系统遭遇过网络安全威胁，但这些威胁未对公司（包括业务战略、经营成果或财务状况）产生重大影响，2023 年第四季度的一起事件除外。", "10-K FY2023 · Item 1C", "10-K 2023 财年 · Item 1C"),
        Q("k260218", "…with the exception of an incident in the fourth quarter of 2023, as disclosed in Current Reports on Form 8-K filed by the Company in late 2023 and early 2024.",
          "……2023 年第四季度的一起事件除外，该事件已在公司 2023 年底和 2024 年初提交的 8-K 中披露。", "10-K FY2025 · Item 1C", "10-K 2025 财年 · Item 1C"),
    ],
    obs=[
        OBS("Timing", "节奏",
            "Three Item 1.05 filings came within 21 days (22 December – 12 January). An Item 7.01 8-K in May 2024 gave the number of people affected.",
            "21 天内（12月22日至1月12日）三份 Item 1.05 申报。2024 年 5 月的 Item 7.01 8-K 给出了受影响人数。"),
        OBS("Wording", "措辞",
            "The stance moved from “cannot be determined” (twice) to material to fourth-quarter 2023 results but not to overall financial condition or ongoing results. The pipeline coded all three filings as “no statement”.",
            "立场从“无法确定”（两次）变为对 2023 年第四季度业绩重大、但对整体财务状况和持续经营成果不重大。流水线把三份申报都编码为“无表述”。"),
        OBS("Cost channel", "成本渠道",
            "The only cost figure is in the 10-K for 2023: $11 million of direct expenses, including the $5 million insurance retention, within a 36-cent shortfall against the company’s own forecast. The fourth-quarter results had said results were “materially impacted”.",
            "唯一的成本数字在 2023 财年 10-K 中：1,100 万美元直接费用（含 500 万美元保险自留额），属于相对公司自身预测 36 美分缺口的一部分。四季度业绩发布称业绩受到“重大影响”。"),
        OBS("Item 1C", "Item 1C",
            "Each Item 1C since the incident keeps the same exception sentence; the fiscal 2024 version also lists the May 2024 8-K. The rule-coded practices are otherwise the same in all three years.",
            "事发后的每份 Item 1C 都保留同一个例外句；2024 财年版本还列入了 2024 年 5 月的 8-K。除此之外，三年规则编码的各项做法相同。"),
        OBS("Share price", "股价",
            "Each filing day drew a small move (−0.6%, +1.6%, −3.0%). The two largest falls in the window came on an inflation reading and the day after first-quarter results.",
            "每个申报日的波动都不大（−0.6%、+1.6%、−3.0%）。窗口内最大的两次下跌分别出现在通胀数据公布日和一季度业绩发布次日。"),
    ],
)

# ---------------------------------------------------------------- MSFT
DEEP["MSFT"] = dict(
    zoom=["2024-01-05", "2024-03-20"],
    ex={
        "timeline": {
            "title": B("Both Item 1.05 filings said “not yet determined”; no amendment gave a conclusion",
                       "两份 Item 1.05 申报都称“尚未确定”；没有修订给出结论"),
            "src": B("Source: SEC EDGAR, Microsoft 8-K (Item 1.05) of 19 Jan 2024 and 8-K/A of 8 Mar 2024, 10-Q filings to Q3 fiscal 2025 and 10-K filings for fiscal 2023–2026. The left panel zooms into Jan–Mar 2024.",
                     "来源：SEC EDGAR，微软 2024年1月19日 8-K（Item 1.05）与 2024年3月8日 8-K/A、至 2025 财年第三季度的 10-Q、2023 至 2026 财年 10-K。左侧面板放大显示 2024年1–3月。"),
        },
        "matrix": {
            "title": B("Item 1C runs to about 2,000 words; from fiscal 2024 it says no cybersecurity risk has materially affected Microsoft",
                       "Item 1C 约 2,000 词；从 2024 财年起称没有网络安全风险对微软产生重大影响"),
            "src": B("Source: Item 1C of the 10-K for fiscal 2024, 2025 and 2026, all filed after the incident. Rows are rule-coded by this project’s pipeline. The pipeline captured only 4 words from the fiscal 2024 Item 1C, so that column is empty, not negative; the quote in the text is from the filing itself.",
                     "来源：2024、2025、2026 财年 10-K 的 Item 1C，均在事发后提交。各行由本项目的规则编码得出。流水线只从 2024 财年 Item 1C 中抓到 4 个词，所以该列是空白而不是否定；正文引文直接取自申报原文。"),
        },
    },
    mat_first=Q("k8_1", "The Company has not yet determined whether the incident is reasonably likely to materially impact the Company’s financial condition or results of operations.",
                "公司尚未确定该事件是否合理可能对公司的财务状况或经营成果产生重大影响。", "8-K · 19 Jan 2024", "8-K · 2024年1月19日"),
    outcome_add=[NO_COST],
    outcome_quotes=[
        Q("q240130", "…beginning in late November 2023, a nation-state associated threat actor used a password spray attack to compromise a legacy test account and, in turn, gain access to Microsoft email accounts.",
          "从 2023 年 11 月下旬起，一个与国家有关的威胁行为者用密码喷洒攻击攻破一个旧测试账户，进而进入微软的电子邮件账户。", "10-Q · 30 Jan 2024 · Risk factors", "10-Q · 2024年1月30日 · 风险因素"),
    ],
    i1c_ps_append=[B(
        "Read by hand, the fiscal 2024 Item 1C (10-K filed 30 Jul 2024) refers to the risk factors for “previous cybersecurity incidents” and says that no risks from cybersecurity threats have materially affected or are reasonably likely to materially affect the company. The fiscal 2025 Item 1C repeats the sentence. Both 10-Ks describe the incident in the risk factors, by its two 8-K filings.",
        "人工阅读原文：2024 财年 Item 1C（2024年7月30日 提交的 10-K）请读者参阅风险因素中的“以往网络安全事件”，并称没有网络安全威胁风险已经或合理可能对公司产生重大影响。2025 财年 Item 1C 重复了这句话。两份 10-K 都在风险因素中按两份 8-K 描述了这次事件。")],
    i1c_quotes=[
        Q("k240730", "We describe the risks from cybersecurity threats, including previous cybersecurity incidents, in section “Risk Factors” (Part I, Item 1A of this Form 10-K). As of the date of this Form 10-K, we do not believe any risks from cybersecurity threats have materially affected or are reasonably likely to materially affect us, including our results of operations or financial condition.",
          "我们在“风险因素”（本 10-K 第一部分 Item 1A）中描述网络安全威胁风险，包括以往的网络安全事件。截至本 10-K 日期，我们认为没有任何网络安全威胁风险已经或合理可能对我们（包括经营成果或财务状况）产生重大影响。", "10-K FY2024 · Item 1C", "10-K 2024 财年 · Item 1C"),
    ],
    obs=[
        OBS("Timing", "节奏",
            "The 8-K came seven days after detection; the amendment, seven weeks later, added the attempts on source-code repositories. No further amendment followed.",
            "8-K 在发现后 7 天提交；7 周后的修订补充了对源代码库的入侵尝试。此后没有再修订。"),
        OBS("Wording", "措辞",
            "Both filings said operations were not materially affected and the financial effect was not yet determined. The pipeline coded both as “not material”.",
            "两份申报都称运营未受重大影响、财务影响尚未确定。流水线把两份都编码为“不重大”。"),
        OBS("Cost channel", "成本渠道",
            "No filing gives a cost figure for the incident, and the two earnings releases in the window do not discuss it beyond general cyber-risk wording.",
            "没有任何申报给出该事件的成本数字，窗口内的两份业绩发布除一般性网络风险措辞外也没有讨论它。"),
        OBS("Item 1C", "Item 1C",
            "The 8-K’s “not yet determined” was never updated by amendment. The first Item 1C, filed in July 2024, carries a general statement that no cybersecurity risk has materially affected or is reasonably likely to materially affect the company.",
            "8-K 的“尚未确定”从未通过修订更新。2024 年 7 月提交的第一份 Item 1C 有一句概括性表述：没有网络安全风险已经或合理可能对公司产生重大影响。"),
        OBS("Share price", "股价",
            "MSFT moved −0.5% and −0.7% on the two disclosure days, close to the market. Over the window it rose 14.2%, against 16.8% for SPY.",
            "两个披露日 MSFT 分别变动 −0.5% 和 −0.7%，与大盘接近。整个窗口上涨 14.2%，SPY 为 16.8%。"),
    ],
)

# ---------------------------------------------------------------- SSB
DEEP["SSB"] = dict(
    zoom=["2024-01-28", "2024-05-12"],
    ex={
        "timeline": {
            "title": B("From “not determined” to “not reasonably likely” in seven weeks; the costs then came quarter by quarter",
                       "七周内从“尚未确定”改为“不太可能重大”；成本随后逐季披露"),
            "src": B("Source: SEC EDGAR, SouthState 8-K (Item 1.05) of 9 Feb 2024 and 8-K/A of 29 Mar 2024, 10-Q filings for Q1 2024 – Q1 2026 and 10-K filings for fiscal 2023–2025. The left panel zooms into Feb–May 2024.",
                     "来源：SEC EDGAR，SouthState 2024年2月9日 8-K（Item 1.05）与 2024年3月29日 8-K/A、2024 年 Q1 至 2026 年 Q1 的 10-Q、2023 至 2025 财年 10-K。左侧面板放大显示 2024年2–5月。"),
        },
        "cost": {
            "title": B("About $4.4 million in the first quarter and $3.5 million in the second; the 10-K put the 2024 increase at about $8.3 million",
                       "一季度约 440 万美元，二季度约 350 万美元；10-K 称 2024 年因此增加约 830 万美元"),
            "src": B("Source: SouthState 10-Q for Q1 and Q2 2024, three-month expense as disclosed (“approximately”), $ millions; the basis differs by company, as each discloses it. Later filings give only cumulative figures, so no third or fourth quarter is shown.",
                     "来源：SouthState 2024 年 Q1、Q2 的 10-Q 中披露的单季费用（“约”），单位百万美元；口径因公司披露而异。之后的申报只给累计数，因此不显示第三、第四季度。"),
        },
        "matrix": {
            "title": B("Item 1C’s practices did not change, and none of the three versions names the February 2024 incident",
                       "Item 1C 的各项做法没有变化，三个版本都没有点名 2024 年 2 月的事件"),
            "src": B("Source: Item 1C of the 10-K for fiscal 2023, 2024 and 2025, all filed after the incident. Rows are rule-coded by this project’s pipeline; the incident mentions were checked by hand.",
                     "来源：2023、2024、2025 财年 10-K 的 Item 1C，均在事发后提交。各行由本项目的规则编码得出；是否提及事件为人工核对。"),
        },
    },
    cost={
        "series": [{"k": "onetime", "label": B("One-time costs tied to the incident", "与事件相关的一次性成本"), "color": "primary"}],
        "bars": [
            {"label": B("Q1 2024", "2024 年 Q1"), "src": "q240503", "vals": {"onetime": 4.4}},
            {"label": B("Q2 2024", "2024 年 Q2"), "src": "q240802", "vals": {"onetime": 3.5}},
        ],
        "note": B(
            "Cumulative, as reported: about $7.9 million for the first half (10-Q Q2 2024), an increase of about $8.0 million for nine months (10-Q Q3 2024) and about $8.3 million for the year (10-K 2024). The 10-Q for Q2 2025 reports an insurance reimbursement of about <strong>$3.6 million</strong> for costs incurred in the February 2024 incident. <a data-src=\"q241101\">10-Q Q3 2024 ↗</a> <a data-src=\"k250221\">10-K 2024 ↗</a> <a data-src=\"q250801\">10-Q Q2 2025 ↗</a>",
            "累计数（按原文）：上半年约 790 万美元（2024 年 Q2 的 10-Q），前九个月增加约 800 万美元（2024 年 Q3 的 10-Q），全年约 830 万美元（2024 财年 10-K）。2025 年 Q2 的 10-Q 披露，就 2024 年 2 月事件的已发生成本收到保险赔付约 <strong>360 万美元</strong>。<a data-src=\"q241101\">10-Q 2024 年 Q3 ↗</a> <a data-src=\"k250221\">10-K 2024 ↗</a> <a data-src=\"q250801\">10-Q 2025 年 Q2 ↗</a>"),
    },
    outcome_ex="cost",
    outcome_replace=("A reimbursement of earlier costs was reported in the second quarter of 2025.",
                     "An insurance reimbursement of about $3.6 million for those costs was reported in the second quarter of 2025.",
                     "2025 年第二季度披露收到对此前成本的补偿。",
                     "2025 年第二季度披露收到约 360 万美元保险赔付，用于补偿此前成本。"),
    outcome_quotes=[
        Q("q240503", "Of the $4.5 million in 2024, approximately $4.4 million pertains to one-time costs associated with the cybersecurity incident…",
          "2024 年（一季度）的 450 万美元中，约 440 万美元是与网络安全事件相关的一次性成本。", "10-Q Q1 2024 · MD&amp;A", "10-Q 2024 年 Q1 · MD&amp;A"),
        Q("q250801", "The expense was partially offset by an insurance reimbursement of approximately $3.6 million received in the same period. The reimbursement pertains to costs previously incurred in connection with the cybersecurity incident in February 2024.",
          "该费用被同期收到的约 360 万美元保险赔付部分抵消。这笔赔付对应的是此前因 2024 年 2 月网络安全事件发生的成本。", "10-Q Q2 2025 · MD&amp;A", "10-Q 2025 年 Q2 · MD&amp;A"),
    ],
    mat_first=Q("k8_1", "…the incident has not had a material impact on the Company's operations, and the Company has not determined the incident is reasonably likely to materially impact the Company's financial conditions or results of operations.",
                "事件未对公司运营产生重大影响，公司尚未认定该事件合理可能对其财务状况或经营成果产生重大影响。", "8-K · 9 Feb 2024", "8-K · 2024年2月9日"),
    i1c_ps=[B(
        "Only annual reports filed after the incident are in the data, so there is no before-and-after comparison of practices. Read by hand, none of the three Item 1C sections names the February 2024 incident; the 10-K for 2023, filed on 4 March 2024, 27 days after detection, does not mention it. The 10-K filings for 2024 and 2025 describe it in the risk factors, which say no material losses had been experienced.",
        "数据中只有事发后提交的年报，所以无法比较事发前后的做法。人工阅读原文，三份 Item 1C 都没有点名 2024 年 2 月的事件；2024年3月4日 提交的 2023 财年 10-K（发现事件后 27 天）没有提到它。2024 和 2025 财年 10-K 在风险因素中描述了它，并称尚未因此遭受重大损失。")],
    i1c_quotes=[
        Q("k250221", "We experienced a cybersecurity incident in February 2024 involving unauthorized activity in the Company’s systems, which was investigated using a cybersecurity firm and as a result of which we mailed notices to individuals that may have been impacted.",
          "我们在 2024 年 2 月发生了一起网络安全事件，涉及公司系统中的未经授权活动；我们请网络安全公司进行了调查，并据此向可能受影响的个人寄送了通知。", "10-K FY2024 · Risk factors", "10-K 2024 财年 · 风险因素"),
        Q("k250221", "…we have not experienced any material losses related to this event…",
          "我们尚未因该事件遭受任何重大损失。", "10-K FY2024 · Risk factors", "10-K 2024 财年 · 风险因素"),
    ],
    obs=[
        OBS("Timing", "节奏",
            "The 8-K came three days after detection and the amendment seven weeks later. The 10-K filed in between (4 March) does not mention the incident. The costs then appeared in each 10-Q of 2024.",
            "8-K 在发现后 3 天提交，修订在 7 周后。其间提交的 10-K（3月4日）没有提到这次事件。此后成本出现在 2024 年的每一份 10-Q 中。"),
        OBS("Wording", "措辞",
            "The amendment said the incident had a significant impact on certain business processes but was not reasonably likely to be material. In the 10-Ks for 2024 and 2025 the XBRL flag that cybersecurity risks have materially affected, or are reasonably likely to materially affect, the company is true.",
            "修订称事件对部分业务流程影响显著，但不太可能重大。2024 和 2025 财年 10-K 中，“网络安全风险已经或合理可能对公司产生重大影响”的 XBRL 标记为 true。"),
        OBS("Cost channel", "成本渠道",
            "Costs were disclosed as approximate three-month figures in the first two 10-Qs (about $4.4 million and $3.5 million) and as cumulative figures afterwards (about $8.3 million for 2024). About $3.6 million was reimbursed by insurance in the second quarter of 2025.",
            "成本在前两份 10-Q 中以约数的单季数字披露（约 440 万和 350 万美元），之后改为累计数（2024 年约 830 万美元）。2025 年第二季度收到保险赔付约 360 万美元。"),
        OBS("Item 1C", "Item 1C",
            "No Item 1C names the incident; the risk factors do, and say no material losses had been experienced. The rule-coded practices are the same in all three years.",
            "没有一份 Item 1C 点名这次事件；风险因素部分点名了，并称尚未遭受重大损失。三年规则编码的各项做法相同。"),
        OBS("Share price", "股价",
            "SSB rose 1.4% on the first trading day after the 8-K and fell 5.5% the next day, when an inflation reading hit regional lenders.",
            "8-K 后第一个交易日 SSB 上涨 1.4%，次日在通胀数据冲击地区银行时下跌 5.5%。"),
    ],
)


def sec(d, k_en):
    for s in d["story"]:
        if s["k"]["en"] == k_en:
            return s
    raise KeyError(k_en)


def add_quotes(s, quotes, first=False):
    have = {q["text"] for q in s.get("quotes", [])}
    new = [q for q in quotes if q["text"] not in have]
    s["quotes"] = (new + s.get("quotes", [])) if first else (s.get("quotes", []) + new)


def build(cid):
    f = CASES_DIR / f"{cid}.json"
    bk = BACKUP / f"{cid}_20261208_pre_deep.json"
    if not bk.exists():
        BACKUP.mkdir(exist_ok=True)
        shutil.copyfile(f, bk)
    d = json.loads(f.read_text(encoding="utf-8"))
    c = DEEP[cid]
    assert d.get("price"), f"{cid}: run merge_price.py first"
    d["zoom"] = c["zoom"]
    for k, v in c.get("src_add", {}).items():
        d["src"][k] = v
    have_src = {s["src"] for s in d["sources"]}
    for k, lab in c.get("sources_add", []):
        if k not in have_src:
            d["sources"].append({"src": k, "label": lab})
    for k, lab in c.get("source_fix", {}).items():
        for s in d["sources"]:
            if s["src"] == k:
                s["label"] = lab
    have_tl = {(t["d"], t["src"]) for t in d["timeline"]}
    for t in c.get("timeline_add", []):
        if (t["d"], t["src"]) not in have_tl:
            d["timeline"].append(t)
    d["timeline"].sort(key=lambda t: t["d"])
    for k, v in c["ex"].items():
        d["ex"].setdefault(k, {}).update(v)
    if "cost" in c:
        d["cost"] = c["cost"]
    else:
        d.pop("cost", None)
        d["ex"].pop("cost", None)
    # Materiality wording: the first Item 1.05 materiality sentence goes first.
    if "mat_first" in c:
        add_quotes(sec(d, "Materiality wording"), [c["mat_first"]], first=True)
    # Outcome
    o = sec(d, "Outcome")
    if c.get("outcome_ex"):
        o["ex"] = c["outcome_ex"]
    if "outcome_replace" in c:
        a, b, za, zb = c["outcome_replace"]
        for p in o["ps"]:
            p["en"] = p["en"].replace(a, b)
            p["zh"] = p["zh"].replace(za, zb)
    for p in c.get("outcome_add", []):
        if p not in o["ps"]:
            o["ps"].append(p)
    add_quotes(o, c.get("outcome_quotes", []))
    # Item 1C before and after
    s = sec(d, "Item 1C before and after")
    if "i1c_ps" in c:
        s["ps"] = c["i1c_ps"]
    for p in c.get("i1c_ps_append", []):
        if p not in s["ps"]:
            s["ps"].append(p)
    add_quotes(s, c.get("i1c_quotes", []))
    # Observations: always last, rebuilt each run.
    d["story"] = [x for x in d["story"] if x["k"]["en"] != "Observations"]
    d["story"].append({"ex": "timeline", "focus": "mat", "k": B("Observations", "观察"),
                       "h": B("What the filings show, without a verdict", "申报文件呈现了什么（不作评判）"),
                       "list": c["obs"]})
    # Rail key figures
    for g in d["rail"]:
        if g["h"]["en"] == "Key figures":
            for row in c.get("rail_add", []):
                if row not in g["rows"]:
                    g["rows"].append(row)
    # Price story: exhibit number follows the cost chart.
    ex_no = "C3" if "cost" in d else "C2"
    for p in sec(d, "Share price").get("after_ps", []) + sec(d, "Share price").get("ps", []):
        for lang, w in (("en", "Exhibit "), ("zh", "图表 ")):
            for n in ("C2", "C3"):
                p[lang] = p[lang].replace(w + n, w + ex_no)
    d["deep"] = True
    f.write_text(json.dumps(d, ensure_ascii=False, indent=1), encoding="utf-8")
    nq = sum(len(x.get("quotes", [])) for x in d["story"])
    print(cid, "quotes", nq, "cost" if "cost" in d else "no-cost", "zoom", d["zoom"])


if __name__ == "__main__":
    for cid in sys.argv[1:] or list(DEEP):
        build(cid)
