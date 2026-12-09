"""python -I scripts/cases/build_deep_batch4.py [ID ...]

Deep modules for batch 4 (SYK, WST, STLN, NUTX, BSX, HPE). Same template and builder as build_deep_batch3.py /
build_deep_batch2.py / build_deep_batch1.py (DESIGN.md §7B.9-10): this file only holds the per-case content.
Run after scripts/cases/merge_price.py; idempotent; backs up each case once to web/_backup/<ID>_20261208_pre_deep.json
(file name kept from batch 1). Quotes are checked verbatim by scripts/cases/verify_quotes.py and
tests/test_deep_batch2.py (its BATCH2 list covers batch 4 too).
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import build_deep_batch1 as b1  # noqa: E402
import build_deep_batch2 as b2  # noqa: E402
import build_deep_batch3 as b3  # noqa: E402
import flag_notes  # noqa: E402

B, Q, OBS = b1.B, b1.Q, b1.OBS
NO_LETTERS = b3.NO_LETTERS
DEEP, TIMELINE_FIX, PATCH = {}, {}, {}


def first_801(d, when_en, when_zh, days):
    """Cases where an Item 8.01 8-K came first: relabel the rail's first-8-K rows to Item 1.05 and add the 8.01 row."""
    for g in d["rail"]:
        if g["h"]["en"] != "Incident":
            continue
        for row in g["rows"]:
            if isinstance(row[0], dict) and row[0]["en"] == "First 8-K":
                row[0] = B("First Item 1.05 8-K", "首份 Item 1.05 8-K")
            if isinstance(row[0], dict) and row[0]["en"] == "Days to 8-K":
                row[0] = B("Days to Item 1.05 8-K", "距 Item 1.05 8-K 天数")
                row[1] = str(days)
        for r in (NO_LETTERS, [B("First 8-K (Item 8.01)", "首份 8-K（Item 8.01）"), B(when_en, when_zh)]):
            if r not in g["rows"]:
                g["rows"].append(r)


# ---------------------------------------------------------------- SYK
DEEP["SYK"] = dict(
    zoom=["2026-03-02", "2026-05-15"],
    ex={
        "timeline": {
            "title": B("An Item 8.01 filing on the day of the attack said materiality was not yet known; 29 days later an amendment under Item 1.05 called the impact on operations and the quarter material",
                       "遭攻击当天的 Item 8.01 申报称重大性尚未确定；29 天后按 Item 1.05 提交的修订申报认定对运营和当季业绩的影响重大"),
            "src": B("Source: SEC EDGAR, Stryker 8-K (Item 8.01) of 11 Mar 2026, 8-K (Item 7.01) of 12 and 23 Mar 2026, 8-K/A (Items 1.05 and 7.01) of 9 Apr 2026, 10-Q filings for Q1–Q3 2026 and 10-K filings for 2023–2025. The original 8-K was filed under Item 8.01, so the amendment is the only Item 1.05 filing. The left panel zooms into Mar – mid-May 2026.",
                     "来源：SEC EDGAR，Stryker 2026年3月11日 8-K（Item 8.01）、3月12日和3月23日 8-K（Item 7.01）、2026年4月9日 8-K/A（Item 1.05 和 7.01）、2026 年一至三季度 10-Q、2023 至 2025 年 10-K。原 8-K 按 Item 8.01 提交，因此修订申报是唯一一份 Item 1.05 申报。左侧面板放大显示 2026年3月至5月中旬。"),
        },
        "matrix": {
            "title": B("Every Item 1C so far predates the incident: a CISO reporting to the Audit Committee at least three times a year",
                       "目前所有 Item 1C 都早于事件：CISO 每年至少三次向审计委员会汇报"),
            "src": B("Source: Item 1C of the 10-K for 2023, 2024 and 2025 (the last filed on 11 Feb 2026, a month before the incident). Rows are rule-coded by this project’s pipeline. The first annual report after the incident is due in early 2027.",
                     "来源：2023、2024、2025 年 10-K 的 Item 1C（最后一份于 2026年2月11日 提交，比事件早一个月）。各行由本项目的规则编码得出。事件后的第一份年报预计在 2027 年初提交。"),
        },
    },
    outcome_ex="timeline",
    mat_first=Q("k8_1", "…the Company has determined that the incident had a material impact on its operations, with resulting impact to the Company’s financial results for the first quarter of 2026.",
                "……公司认定，该事件对其运营产生了重大影响，并由此影响了公司 2026 年第一季度的财务业绩。", "8-K/A (Item 1.05) · 9 Apr 2026", "8-K/A（Item 1.05）· 2026年4月9日"),
    outcome_add=[B(
        "No filing gives a dollar cost for the incident. The effect appears only in margins: in the first quarter, manufacturing and supply chain costs, mainly idle production time, took 200 basis points off gross margin; the second- and third-quarter 10-Q filings cite the same cause only in year-to-date margins, mixed with tariff and inventory effects. There is no second period on the same basis, so there is no cost chart.",
        "没有任何申报给出事件的金额成本。影响只体现在利润率上：一季度主要来自停产时间的制造和供应链成本使毛利率下降 200 个基点；二、三季度 10-Q 只在年初至今利润率中提到同一原因，并与关税和存货因素混在一起。没有同口径的第二个期间，因此不做成本图。")],
    outcome_quotes=[
        Q("q260511", "Gross profit as a percentage of net sales in the three months 2026 decreased to 63.3% from 63.8% in 2025 driven by higher manufacturing and supply chain costs primarily due to idle production time related to the cybersecurity incident.",
          "2026 年前三个月毛利率从 2025 年的 63.8% 降至 63.3%，原因是制造和供应链成本上升，主要来自与网络安全事件相关的停产时间。", "10-Q Q1 2026 · MD&amp;A", "10-Q 2026 年 Q1 · MD&amp;A"),
    ],
    i1c_ps=[B(
        "The last Item 1C before the incident, in the 10-K filed on 11 February 2026, puts primary responsibility on a CISO with over 30 years of experience, who updates the Audit Committee at least three times a year, and says cyber risks have not materially affected the company to date. One month later the incident came. No annual report has been filed since, so the matrix shows only the years before it; the 10-Q for the first quarter already cites the incident as an example in its risk factors.",
        "事件前最后一份 Item 1C 在 2026年2月11日 提交的 10-K 中，由拥有 30 多年经验的 CISO 承担主要责任，每年至少三次向审计委员会汇报，并称网络风险迄今未对公司产生重大影响。一个月后事件发生。此后还没有提交年报，所以矩阵只显示事件前的年份；一季度 10-Q 的风险因素已把事件作为例子。")],
    i1c_quotes=[
        Q("k260211", "Although cybersecurity risks have not materially affected us, including our business strategy, results of operations or financial condition, to date, we face numerous and evolving cybersecurity threats in our business.",
          "尽管网络安全风险迄今未对我们（包括业务战略、经营成果或财务状况）产生重大影响，但我们的业务面临大量且不断演变的网络安全威胁。", "10-K FY2025 · Item 1C (filed 11 Feb 2026)", "10-K 2025 财年 · Item 1C（2026年2月11日 提交）"),
    ],
    rail_add=[[B("Gross margin: manufacturing and supply chain costs, Q1 2026", "毛利率：2026 年 Q1 制造与供应链成本影响"), [B("−200 bps", "−200 个基点"), "q260511"]]],
    obs=[
        OBS("Timing", "节奏",
            "The Item 8.01 8-K came after the close on the day of the attack, with materiality not yet determined. Two Item 7.01 updates followed; the Item 1.05 determination came 29 days later as an amendment, once operations were fully restored.",
            "Item 8.01 8-K 在遭攻击当天收盘后提交，重大性尚未确定。之后有两份 Item 7.01 更新；29 天后，在运营全面恢复后，才以修订申报的形式按 Item 1.05 作出认定。"),
        OBS("Wording", "措辞",
            "Material to operations and to one quarter’s results, explicitly not to full-year guidance. The amendment lists the factors weighed: scope and duration of the disruption, systems affected, and possible customer and regulatory effects.",
            "对运营和一个季度的业绩重大，明确对全年指引不重大。修订申报列出了考量因素：中断的范围和持续时间、受影响的系统，以及可能的客户和监管影响。"),
        OBS("Cost channel", "成本渠道",
            "No dollar cost is disclosed. The 10-Q gives the effect only in margins: manufacturing and supply chain costs, mainly idle production time, took 200 bps off gross margin and 220 bps off the MedSurg and Neurotechnology operating margin. Later 10-Qs cite the same cause only in year-to-date margins, so there is no second period on the same basis and no cost chart.",
            "没有披露金额。10-Q 只给出对利润率的影响：主要来自停产时间的制造和供应链成本使毛利率下降 200 个基点、MedSurg 与神经科技分部营业利润率下降 220 个基点。之后的 10-Q 只在年初至今利润率中提到同一原因，因此没有同口径的第二个期间，不做成本图。"),
        OBS("Share price", "股价",
            "The fall came when the outage became public: −3.6% on 11 March and −2.5% the next day. The Item 1.05 amendment left the shares flat; the larger falls came after results on 1 May and 31 July (−6.5% and −6.4%).",
            "跌幅出现在停运公开时：3月11日 −3.6%，次日 −2.5%。Item 1.05 修订申报后股价持平；更大的跌幅出现在 5月1日 和 7月31日 业绩之后（−6.5% 和 −6.4%）。"),
    ],
)


def patch_syk(d):
    first_801(d, "11 Mar 2026, after the close", "2026年3月11日 收盘后", 29)
    d["materiality"] = [
        {"from": "2026-03-11", "to": "2026-04-09", "text": B("Not yet determined (Item 8.01)", "尚未确定（Item 8.01）")},
        {"from": "2026-04-09", "to": "2026-05-11", "text": B("Material to operations and Q1 2026", "对运营和 2026 年 Q1 重大"), "tone": "material"},
        {"from": "2026-05-11", "to": "2026-10-30", "text": B("10-Q: determined to be material", "10-Q：已认定为重大"), "tone": "material"},
    ]
    m = b1.sec(d, "Materiality wording")
    b1.add_quotes(m, [
        Q("x8_3", "Accordingly, the Company has not yet determined whether the incident is reasonably likely to have a material impact on the Company.",
          "因此，公司尚未确定该事件是否很可能对公司产生重大影响。", "8-K (Item 8.01) · 11 Mar 2026", "8-K（Item 8.01）· 2026年3月11日"),
        Q("k8_1", "The Company believes that the incident has not had, and is not reasonably likely to have, a material impact on the Company’s 2026 full-year guidance.",
          "公司认为，该事件没有也不太可能对公司 2026 年全年指引产生重大影响。", "8-K/A (Item 1.05) · 9 Apr 2026", "8-K/A（Item 1.05）· 2026年4月9日"),
    ])


PATCH["SYK"] = patch_syk
TIMELINE_FIX["SYK"] = {}

# ---------------------------------------------------------------- WST
DEEP["WST"] = dict(
    zoom=["2026-04-20", "2026-08-07"],
    ex={
        "timeline": {
            "title": B("The 8-K called the attack material but left its financial impact undetermined; nine days later the amendment said guidance was not at risk",
                       "8-K 称攻击重大，但财务影响尚未确定；九天后的修订申报称指引不受影响"),
            "src": B("Source: SEC EDGAR, West 8-K (Items 1.05 and 7.01) of 11 May 2026, 8-K/A of 20 May 2026, 10-Q filings for Q2 and Q3 2026 and 10-K filings for 2023–2025. No Item 8.01 filing preceded the 8-K. The left panel zooms into late Apr – early Aug 2026.",
                     "来源：SEC EDGAR，West 2026年5月11日 8-K（Item 1.05 和 7.01）、2026年5月20日 8-K/A、2026 年二、三季度 10-Q、2023 至 2025 年 10-K。8-K 之前没有 Item 8.01 申报。左侧面板放大显示 2026年4月下旬至8月上旬。"),
        },
        "matrix": {
            "title": B("Every Item 1C so far predates the incident: a vice president of Digital &amp; Transformation leads the programme and updates the Audit Committee",
                       "目前所有 Item 1C 都早于事件：由数字与转型副总裁领导安全项目，并向审计委员会汇报"),
            "src": B("Source: Item 1C of the 10-K for 2023, 2024 and 2025 (the last filed on 17 Feb 2026). Rows are rule-coded by this project’s pipeline; the pipeline reads the security lead as “CDO”. The first annual report after the incident is due in early 2027.",
                     "来源：2023、2024、2025 年 10-K 的 Item 1C（最后一份于 2026年2月17日 提交）。各行由本项目的规则编码得出；流水线把安全负责人识别为“CDO”。事件后的第一份年报预计在 2027 年初提交。"),
        },
    },
    outcome_ex="timeline",
    outcome_add=[B(
        "The filings give no incident cost on one basis over two or more periods: the revenue effect (about $7 million) is given for the second quarter only, and the professional fees for the incident are reported together with other legal matters ($6.9 million in the second quarter, $1.8 million in the third), so there is no cost chart.",
        "申报没有给出两个及以上期间同一口径的事件成本：营收影响（约 700 万美元）只给了二季度，事件相关的专业费用与其他法律事项合并披露（二季度 690 万美元，三季度 180 万美元），因此不做成本图。")],
    outcome_quotes=[
        Q("q260723", "The increase was driven by sales price increases, partially offset by our revenue growth being negatively impacted by approximately $7 million from production downtime associated with the Company’s May 2026 cyber incident.",
          "增长来自销售价格上涨，部分被与公司 2026 年 5 月网络事件相关的停产所抵消，停产使营收增长减少约 700 万美元。", "10-Q Q2 2026 · MD&amp;A", "10-Q 2026 年 Q2 · MD&amp;A"),
        Q("q261029", "…expense of $1.8 million related to nonrecurring professional fees associated with various items including certain legal matters and our cybersecurity incident from May 2026…",
          "……与多项事项（包括某些法律事项和 2026 年 5 月网络安全事件）相关的非经常性专业费用 180 万美元……", "10-Q Q3 2026 · MD&amp;A", "10-Q 2026 年 Q3 · MD&amp;A"),
    ],
    i1c_ps=[B(
        "The last Item 1C before the incident, filed on 17 February 2026, puts the programme under a vice president of Digital &amp; Transformation, cybersecurity and infrastructure, who reports periodically to the Audit Committee and at least annually to the board, and follows the NIST framework. It says that in a material incident the Digital &amp; Transformation team, including the Chief Digital Officer, would handle escalation. No annual report has been filed since; the 10-Q risk factors now cite the May attack as an example.",
        "事件前最后一份 Item 1C（2026年2月17日 提交）由数字与转型、网络安全和基础设施副总裁领导安全项目，定期向审计委员会、至少每年向董事会汇报，并采用 NIST 框架。其中写明，发生重大事件时由包括首席数字官在内的数字与转型团队按既定程序升级处理。此后还没有提交年报；10-Q 的风险因素已把 5 月的攻击作为例子。")],
    i1c_quotes=[
        Q("k260217", "In a material cybersecurity incident, our D&T team, inclusive of our Chief Digital Officer and our VP of D&T, Cybersecurity and Infrastructure and Site Support, would address the threat via established escalation procedures, roles, responsibilities and communication.",
          "发生重大网络安全事件时，我们的数字与转型团队（包括首席数字官和数字与转型、网络安全与基础设施及站点支持副总裁）将按既定的升级程序、职责分工和沟通机制应对威胁。", "10-K FY2025 · Item 1C", "10-K 2025 财年 · Item 1C"),
    ],
    obs=[
        OBS("Timing", "节奏",
            "Detected on 4 May, determined material on 7 May, 8-K after the close on 11 May: four business days after the determination. The 8-K/A followed nine days later, once every site had restarted.",
            "5月4日 发现，5月7日 认定重大，5月11日 收盘后提交 8-K：认定后第四个工作日。九天后，在所有工厂恢复后提交 8-K/A。"),
        OBS("Wording", "措辞",
            "The 8-K calls the attack itself “material” while leaving the material impact on results “if any” undetermined; the amendment then rules out a material effect on guidance. The pipeline coded both filings “no statement”.",
            "8-K 称攻击本身“重大”，但对经营成果的重大影响（“如有”）尚未确定；修订申报随后排除了对指引的重大影响。流水线把两份申报都编码为“无表述”。"),
        OBS("Flags", "标记",
            "The filings say systems were encrypted, without the word “ransomware”, and that external cyber-forensic experts were engaged. The rule-coded ransomware and outside-expert flags are both off. The flag values are kept; see the note beside the flags.",
            "申报称系统被加密，但没有使用“勒索软件”一词，并称聘请了外部网络取证专家。规则编码的勒索软件和外部专家两个标记都为否。标记取值保留，见标记旁的附注。"),
        OBS("Share price", "股价",
            "WST rose 7.2% between detection and the 8-K, fell 3.2% the day after it and rose 3.5% after the amendment. The window’s largest fall, −7.7% on 24 July, followed results that raised guidance.",
            "从发现到 8-K，WST 上涨 7.2%；8-K 次日下跌 3.2%，修订后上涨 3.5%。窗口内最大跌幅是 7月24日 的 −7.7%，出现在上调指引的业绩之后。"),
    ],
)


def patch_wst(d):
    for g in d["rail"]:
        if g["h"]["en"] == "Incident" and NO_LETTERS not in g["rows"]:
            g["rows"].append(NO_LETTERS)
    m = b1.sec(d, "Materiality wording")
    b1.add_quotes(m, [
        Q("k8_1", "The incident’s material impact on the Company’s financial condition and results of operations, if any, has not been determined at the time of filing.",
          "截至申报时，该事件对公司财务状况和经营成果的重大影响（如有）尚未确定。", "8-K (Item 1.05) · 11 May 2026", "8-K（Item 1.05）· 2026年5月11日"),
    ])


PATCH["WST"] = patch_wst
TIMELINE_FIX["WST"] = {}

# ---------------------------------------------------------------- STLN
DEEP["STLN"] = dict(
    zoom=["2026-05-01", "2026-08-14"],
    ex={
        "timeline": {
            "title": B("A voluntary Item 7.01 filing in November 2025 expected only a brief collections delay; six months later the vendor’s administrator reported access to patient data and an Item 1.05 8-K followed in two days",
                       "2025 年 11 月的自愿 Item 7.01 申报只预计回款短暂延迟；六个月后供应商的管理方报告患者数据系统遭访问，两天后提交 Item 1.05 8-K"),
            "src": B("Source: SEC EDGAR, The Oncology Institute (renamed Starling Oncology on 3 Aug 2026) 8-K (Item 7.01) of 6 Nov 2025, 8-K (Item 1.05) of 22 May 2026, 10-K for 2025, 10-Q filings for Q2 and Q3 2026 and 10-K filings for 2023–2024. No 8-K/A was filed. The left panel zooms into May – mid-Aug 2026.",
                     "来源：SEC EDGAR，The Oncology Institute（2026年8月3日 更名为 Starling Oncology）2025年11月6日 8-K（Item 7.01）、2026年5月22日 8-K（Item 1.05）、2025 年 10-K、2026 年二、三季度 10-Q 及 2023 至 2024 年 10-K。没有提交 8-K/A。左侧面板放大显示 2026年5月至8月中旬。"),
        },
        "matrix": {
            "title": B("The 2025 Item 1C, filed before the patient-data finding, describes the vendor incident as a billing delay",
                       "2025 年 Item 1C 在发现患者数据受影响之前提交，把供应商事件描述为账单延迟"),
            "src": B("Source: Item 1C of the 10-K for 2023, 2024 and 2025 (the last filed on 12 Mar 2026). Rows are rule-coded by this project’s pipeline; the incident sentences were read by hand (see the text).",
                     "来源：2023、2024、2025 年 10-K 的 Item 1C（最后一份于 2026年3月12日 提交）。各行由本项目的规则编码得出；涉及事件的句子为人工阅读原文（见正文）。"),
        },
    },
    outcome_ex="timeline",
    outcome_add=[B(
        "No filing gives a cost for the incident: the 10-Q filings for the June and September 2026 quarters and both results releases do not mention it, so there is no cost chart.",
        "没有任何申报给出事件成本：2026 年 6 月和 9 月两个季度的 10-Q 以及两份业绩新闻稿都没有提到事件，因此不做成本图。")],
    mat_first=Q("k8_1", "…as of the date of this filing, the Company believes that the incident has not had a material impact on the Company’s operations, financial systems, or its quality of care to its patients, and the Company is currently evaluating any other material impact, if any, including on its financial condition or results of operations.",
                "……截至本申报日，公司认为该事件未对公司的运营、财务系统或对患者的诊疗质量产生重大影响，公司正在评估任何其他重大影响（如有），包括对财务状况或经营成果的影响。", "8-K (Item 1.05) · 22 May 2026", "8-K（Item 1.05）· 2026年5月22日"),
    outcome_quotes=[
        Q("k8_1", "However, on May 20, 2026, Kroll, who is the third-party administrator for the Vendor, notified the Company that the Vendor had detected unauthorized access by a third party to certain information systems of the Company, including systems affecting data of patients.",
          "然而，2026年5月20日，供应商的第三方管理方 Kroll 通知公司，供应商发现第三方未经授权访问了公司的某些信息系统，包括涉及患者数据的系统。", "8-K (Item 1.05) · 22 May 2026", "8-K（Item 1.05）· 2026年5月22日"),
    ],
    i1c_ps=[B(
        "The 2025 Item 1C, filed on 12 March 2026, already names the vendor incident, but only as a possible delay in fee-for-service collections, and says the provider had reported no evidence that patient information was compromised. The same 10-K says the company does not believe it has experienced any significant security breach to date. Two months later the vendor’s administrator reported access to systems holding patient data. No annual report has been filed since.",
        "2026年3月12日 提交的 2025 年 Item 1C 已经提到供应商事件，但只说可能延迟按服务收费的回款，并称供应商没有报告患者信息受损的证据。同一份 10-K 称公司认为迄今没有发生重大安全漏洞。两个月后，供应商的管理方报告存有患者数据的系统遭访问。此后还没有提交年报。")],
    i1c_quotes=[
        Q("k260312", "On November 3, 2025, we determined that a cybersecurity incident affecting an information technology software provider would potentially delay fee-for-service collections.",
          "2025年11月3日，我们确定一家信息技术软件供应商遭遇的网络安全事件可能会延迟按服务收费业务的回款。", "10-K FY2025 · Item 1C", "10-K 2025 财年 · Item 1C"),
    ],
    obs=[
        OBS("Timing", "节奏",
            "The first filing, under Item 7.01 in November 2025, was voluntary and expected an immaterial delay. The Item 1.05 8-K came two days after Kroll’s notice of 20 May 2026, after the close on the Friday before a holiday weekend.",
            "首份申报是 2025 年 11 月按 Item 7.01 自愿提交的，预计只有不重大的延迟。Item 1.05 8-K 在 Kroll 于 2026年5月20日 通知后两天、节假日长周末前的周五收盘后提交。"),
        OBS("Wording", "措辞",
            "Filed under the item for material incidents, yet the text says operations, financial systems and care were not materially affected and leaves the rest under evaluation. The pipeline coded it “not material”; the hand code is “not yet determined”.",
            "按重大事件条目提交，但正文称运营、财务系统和诊疗都未受重大影响，其余仍在评估。流水线编码为“不重大”；人工编码为“尚未确定”。"),
        OBS("Flags", "标记",
            "The filings say the intrusion came through a software vendor, yet the rule-coded “third party involved” flag is off; “data taken” is on, though the 8-K speaks of unauthorized access to systems affecting patient data, not of data removed. The flag values are kept; see the note beside the flags.",
            "申报称入侵来自软件供应商，但规则编码的“涉及第三方”为否；“数据被窃取”为是，但 8-K 说的是对涉及患者数据的系统的未授权访问，并没有说数据被取走。标记取值保留，见标记旁的附注。"),
        OBS("Share price", "股价",
            "Unchanged on the first session after the 8-K; the window’s large moves, +28.5% and −46.0%, came with results that do not mention the incident.",
            "8-K 后第一个交易日持平；窗口内的大幅波动（+28.5% 和 −46.0%）出现在未提及事件的业绩日。"),
    ],
)


def patch_stln(d):
    for g in d["rail"]:
        if g["h"]["en"] != "Incident":
            continue
        for row in g["rows"]:
            if isinstance(row[0], dict) and row[0]["en"] == "First 8-K":
                row[0] = B("First Item 1.05 8-K", "首份 Item 1.05 8-K")
            if isinstance(row[0], dict) and row[0]["en"] == "Days to 8-K":
                row[0] = B("Days from notice to Item 1.05 8-K", "接到通知至 Item 1.05 8-K 天数")
        for r in (NO_LETTERS, [B("First 8-K on the incident (Item 7.01)", "首份事件 8-K（Item 7.01）"), B("6 Nov 2025, voluntary", "2025年11月6日，自愿披露")]):
            if r not in g["rows"]:
                g["rows"].append(r)
    d["materiality"] = [
        {"from": "2025-11-06", "to": "2026-05-22", "text": B("Brief, immaterial collections delay expected (Item 7.01)", "预计回款短暂、不重大的延迟（Item 7.01）")},
        {"from": "2026-05-22", "to": "2026-11-06", "text": B("No material operational impact; other impact being evaluated", "运营未受重大影响；其他影响评估中")},
    ]


PATCH["STLN"] = patch_stln
TIMELINE_FIX["STLN"] = {}

# ---------------------------------------------------------------- NUTX
DEEP["NUTX"] = dict(
    zoom=["2026-08-03", "2026-09-30"],
    src_add={"x_upd": "https://www.sec.gov/Archives/edgar/data/1479681/000162828026061432/materiality_assessmentxupd.htm"},
    timeline_add=[{"d": "2026-09-10", "lane": 0, "src": "x_upd", "label": B("8-K (Item 8.01) update", "8-K（Item 8.01）更新"), "short": "8.01",
                   "desc": B("Press release: the intruder has published the data; materiality assessment unchanged", "新闻稿：入侵者已公开数据；重大性评估不变"), "mat": False}],
    ex={
        "timeline": {
            "title": B("An Item 8.01 filing said a material impact was not reasonably likely; a week later the Item 1.05 8-K said the impact could not yet be estimated",
                       "Item 8.01 申报称不太可能产生重大影响；一周后的 Item 1.05 8-K 称影响尚无法估计"),
            "src": B("Source: SEC EDGAR, Nutex 8-K (Item 8.01) of 24 Aug 2026, 8-K (Item 1.05) of 31 Aug 2026, 8-K (Item 8.01) with the update of 10 Sep 2026, 10-Q for Q3 2026 and 10-K filings for 2023–2025. No 8-K/A was filed. The left panel zooms into Aug – Sep 2026. The case window is incomplete (data to 8 Dec 2026).",
                     "来源：SEC EDGAR，Nutex 2026年8月24日 8-K（Item 8.01）、2026年8月31日 8-K（Item 1.05）、附 2026年9月10日 更新的 8-K（Item 8.01）、2026 年三季度 10-Q、2023 至 2025 年 10-K。没有提交 8-K/A。左侧面板放大显示 2026年8月至9月。案例窗口未满（数据截至 2026年12月8日）。"),
        },
        "matrix": {
            "title": B("Every Item 1C so far predates the incident: a director of IT and the chief operating officer run the programme, overseen by the Audit Committee",
                       "目前所有 Item 1C 都早于事件：由 IT 总监和首席运营官负责安全项目，审计委员会监督"),
            "src": B("Source: Item 1C of the 10-K for 2023, 2024 and 2025 (the last filed on 5 Mar 2026). Rows are rule-coded by this project’s pipeline. The first annual report after the incident is due in early 2027.",
                     "来源：2023、2024、2025 年 10-K 的 Item 1C（最后一份于 2026年3月5日 提交）。各行由本项目的规则编码得出。事件后的第一份年报预计在 2027 年初提交。"),
        },
    },
    outcome_ex="timeline",
    outcome_add=[B(
        "No filing gives a cost for the incident: the 10-Q for the third quarter says costs of investigation, remediation, notification and litigation may follow but gives no figure, so there is no cost chart.",
        "没有任何申报给出事件成本：三季度 10-Q 称之后可能产生调查、修复、通知和诉讼费用，但没有给出数字，因此不做成本图。")],
    mat_first=Q("k8_1", "At this stage, the Company is unable to predict the outcome of the litigation or estimate the potential impact of the incident on the Company’s business strategy, operations, financial condition, results of operations or the trading price of the Company’s common stock.",
                "目前，公司无法预测诉讼结果，也无法估计事件对公司业务战略、运营、财务状况、经营成果或普通股交易价格的潜在影响。", "8-K (Item 1.05) · 31 Aug 2026", "8-K（Item 1.05）· 2026年8月31日"),
    outcome_quotes=[
        Q("q261105", "We may incur additional costs and expenses in connection with the Cybersecurity Incident, including costs related to investigation, remediation, notification, litigation, and potential regulatory inquiries, which may not be fully covered by insurance.",
          "我们可能因网络安全事件产生额外的成本和费用，包括与调查、修复、通知、诉讼及可能的监管问询相关的费用，这些费用可能无法由保险全额覆盖。", "10-Q Q3 2026 · MD&amp;A", "10-Q 2026 年 Q3 · MD&amp;A"),
        Q("x_upd", "The Company is providing this update to inform stakeholders that it has learned that the unauthorized third party has published on its website the data that was allegedly obtained in connection with the previously disclosed cyber security event.",
          "公司发布此更新，告知相关方：公司获悉，未经授权的第三方已在其网站上公开了据称在此前披露的网络安全事件中获取的数据。", "8-K Ex. 99.1 · 10 Sep 2026", "8-K 附件 99.1 · 2026年9月10日"),
    ],
    i1c_ps=[B(
        "The last Item 1C before the incident, filed on 5 March 2026, gives the programme to the director of information technology and the chief operating officer, who report to the Audit Committee; incidents are escalated to the committee and to authorities as appropriate. No annual report has been filed since.",
        "事件前最后一份 Item 1C（2026年3月5日 提交）由 IT 总监和首席运营官负责安全项目，并向审计委员会汇报；事件视情况上报审计委员会和有关部门。此后还没有提交年报。")],
    i1c_quotes=[
        Q("k260305", "Our cybersecurity program is managed by our Director of Information Technology and Chief Operating Officer.",
          "我们的网络安全项目由 IT 总监和首席运营官管理。", "10-K FY2025 · Item 1C", "10-K 2025 财年 · Item 1C"),
    ],
    obs=[
        OBS("Timing", "节奏",
            "The company did not give a discovery date (“recently learned”). The Item 8.01 8-K came on 24 August and the Item 1.05 8-K seven days later, after a class action had been filed; a third filing on 10 September said the data had been published.",
            "公司没有给出发现日期（只说“最近获悉”）。Item 8.01 8-K 于 8月24日 提交，Item 1.05 8-K 在七天后、集体诉讼提起后提交；9月10日 的第三份申报称数据已被公开。"),
        OBS("Wording", "措辞",
            "The order is unusual: the Item 8.01 filing said a material impact was not reasonably likely; the Item 1.05 filing dropped that sentence and said the impact could not be estimated. The pipeline, reading only Item 1.05, coded it “not material”.",
            "顺序不寻常：Item 8.01 申报称不太可能产生重大影响；Item 1.05 申报删去了这句话，改称影响无法估计。只读取 Item 1.05 的流水线却编码为“不重大”。"),
        OBS("Flags", "标记",
            "The filings say the company engaged an independent cybersecurity response team and forensic experts; the rule-coded outside-expert flag is off. The word “ransomware” appears only in security-site reports, not in the filings, so the ransomware flag stays off. The flag values are kept; see the note beside the flags.",
            "申报称公司聘请了独立的网络安全响应团队和取证专家；规则编码的外部专家标记为否。“勒索软件”一词只出现在安全网站的报道中，不在申报中，因此勒索软件标记保持为否。标记取值保留，见标记旁的附注。"),
        OBS("Share price", "股价",
            "The day after each cyber filing NUTX moved less than 1%; the window’s large moves came around a court ruling on No Surprises Act rates (+21.9%, −15.7%) and third-quarter results (−6.8%). The window ends on 8 December 2026, short of 120 trading days.",
            "两份网络事件申报的次日 NUTX 波动都不到 1%；窗口内的大幅波动出现在《无意外账单法》费率裁决前后（+21.9%、−15.7%）和三季度业绩后（−6.8%）。窗口截至 2026年12月8日，不足 120 个交易日。"),
    ],
)


def patch_nutx(d):
    first_801(d, "24 Aug 2026, after the close", "2026年8月24日 收盘后", 7)
    for g in d["rail"]:
        if g["h"]["en"] == "Incident":
            for row in g["rows"]:
                if isinstance(row[0], dict) and row[0]["en"] == "Days to Item 1.05 8-K":
                    row[0] = B("Days from Item 8.01 to Item 1.05 8-K", "Item 8.01 至 Item 1.05 8-K 天数")
            g["rows"] = [r for r in g["rows"] if not (isinstance(r[0], dict) and r[0]["en"] == "Days to 8-K")]
            have = [r[0]["en"] for r in g["rows"] if isinstance(r[0], dict)]
            if "Days from Item 8.01 to Item 1.05 8-K" not in have:
                i = have.index("First Item 1.05 8-K") + 1
                g["rows"].insert(i, [B("Days from Item 8.01 to Item 1.05 8-K", "Item 8.01 至 Item 1.05 8-K 天数"), "7"])
    d["materiality"] = [
        {"from": "2026-08-24", "to": "2026-08-31", "text": B("Not reasonably likely material (Item 8.01)", "不太可能重大（Item 8.01）")},
        {"from": "2026-08-31", "to": "2026-12-08", "text": B("No material operational impact found; impact cannot be estimated", "未发现重大运营影响；影响无法估计")},
    ]
    m = b1.sec(d, "Materiality wording")
    b1.add_quotes(m, [
        Q("x8_1", "As of the date of this Current Report on Form 8-K, the Company does not believe that the unauthorized access has had, or is reasonably likely to have, a material impact on the Company’s business strategy, operations, financial condition or results of operations.",
          "截至本报告日，公司认为该未授权访问没有也不太可能对公司业务战略、运营、财务状况或经营成果产生重大影响。", "8-K (Item 8.01) · 24 Aug 2026", "8-K（Item 8.01）· 2026年8月24日"),
    ])


PATCH["NUTX"] = patch_nutx
TIMELINE_FIX["NUTX"] = {}

# ---------------------------------------------------------------- BSX
DEEP["BSX"] = dict(
    zoom=["2026-07-27", "2026-11-06"],
    ex={
        "timeline": {
            "title": B("An Item 8.01 filing the day after the incident left materiality open; 14 days later the Item 1.05 8-K said the quarter and the year would likely be hit materially and guidance missed",
                       "事件次日的 Item 8.01 申报未确定重大性；14 天后的 Item 1.05 8-K 称当季和全年很可能受到重大影响、无法达到指引"),
            "src": B("Source: SEC EDGAR, Boston Scientific 8-K (Item 8.01) of 26 Aug 2026, 8-K (Item 1.05) of 8 Sep 2026, 10-Q for Q3 2026 and 10-K filings for 2023–2025. No 8-K/A was filed. The left panel zooms into late Jul – early Nov 2026. The case window is incomplete (data to 8 Dec 2026).",
                     "来源：SEC EDGAR，Boston Scientific 2026年8月26日 8-K（Item 8.01）、2026年9月8日 8-K（Item 1.05）、2026 年三季度 10-Q、2023 至 2025 年 10-K。没有提交 8-K/A。左侧面板放大显示 2026年7月下旬至11月上旬。案例窗口未满（数据截至 2026年12月8日）。"),
        },
        "matrix": {
            "title": B("Every Item 1C so far predates the incident: a CISO under the chief information and digital officer",
                       "目前所有 Item 1C 都早于事件：CISO 隶属于首席信息与数字官"),
            "src": B("Source: Item 1C of the 10-K for 2023, 2024 and 2025 (the last filed on 17 Feb 2026). Rows are rule-coded by this project’s pipeline. The first annual report after the incident is due in early 2027.",
                     "来源：2023、2024、2025 年 10-K 的 Item 1C（最后一份于 2026年2月17日 提交）。各行由本项目的规则编码得出。事件后的第一份年报预计在 2027 年初提交。"),
        },
    },
    outcome_ex="timeline",
    outcome_add=[B(
        "No filing gives a dollar cost for the incident. The third-quarter 10-Q gives one figure, 1.7 points of gross margin from abnormal production variances, for the one quarter affected so far, and describes incremental expenses without an amount; with one period only, there is no cost chart.",
        "没有任何申报给出事件的金额成本。三季度 10-Q 给出一个数字：异常生产差异使当季毛利率下降 1.7 个百分点，这是目前唯一受影响的季度；增量费用只有描述没有金额。只有一个期间，因此不做成本图。")],
    mat_first=Q("k8_1", "…the Company has determined that the incident is likely to have a material impact on the Company’s results of operations for the third quarter and full year 2026.",
                "……公司认定，该事件很可能对公司 2026 年第三季度和全年的经营成果产生重大影响。", "8-K (Item 1.05) · 8 Sep 2026", "8-K（Item 1.05）· 2026年9月8日"),
    outcome_quotes=[
        Q("q261102", "The cybersecurity incident caused significant disruption to our business operations and materially impacted our third quarter financial results.",
          "网络安全事件严重扰乱了我们的业务运营，并对第三季度财务业绩造成重大影响。", "10-Q Q3 2026 · MD&amp;A", "10-Q 2026 年 Q3 · MD&amp;A"),
    ],
    i1c_ps=[B(
        "The last Item 1C before the incident, filed on 17 February 2026, places a CISO under the chief information and digital officer and says the company is not aware of cyber risks, including from previous incidents, that have materially affected it. Six months later the incident disrupted manufacturing and shipping worldwide. No annual report has been filed since; the 10-Q risk factors now say cyber incidents have adversely affected the business.",
        "事件前最后一份 Item 1C（2026年2月17日 提交）把 CISO 置于首席信息与数字官之下，并称公司不知道有任何网络风险（包括以往事件）对其产生重大影响。六个月后事件扰乱了全球生产和发货。此后还没有提交年报；10-Q 风险因素已改称网络事件对业务造成了不利影响。")],
    i1c_quotes=[
        Q("k260217", "Based on the information available as of the date of this Annual Report on Form 10-K, we are not aware of any risks from cybersecurity threats, including as a result of any previous cybersecurity incidents, that have materially affected or are reasonably likely to materially affect us, including our business strategy, results of operations, or financial condition.",
          "根据本 10-K 年报日可获得的信息，我们不知道有任何网络安全威胁风险（包括以往网络安全事件造成的风险）已经或很可能对我们（包括业务战略、经营成果或财务状况）产生重大影响。", "10-K FY2025 · Item 1C", "10-K 2025 财年 · Item 1C"),
    ],
    rail_add=[[B("Guidance after the incident (Q3 release)", "事件后指引（三季度新闻稿）"), [B("FY2026 organic growth ≈ 3.75%", "2026 年内生增长约 3.75%"), "e_q3"]]],
    obs=[
        OBS("Timing", "节奏",
            "Identified on 25 August; an Item 8.01 8-K before the open the next day, with materiality not yet determined; the Item 1.05 8-K came 14 days after identification, before the open after the Labor Day weekend, once distribution was largely restored.",
            "8月25日 发现；次日开盘前提交 Item 8.01 8-K，重大性尚未确定；发现后 14 天、劳动节长周末后开盘前、分销基本恢复时提交 Item 1.05 8-K。"),
        OBS("Wording", "措辞",
            "Material in plain terms: likely material to one quarter and the full year, with guidance unlikely to be met, but not to long-term financial condition. The pipeline coded the filing “no statement”; the hand code is “material”.",
            "措辞直接：很可能对一个季度和全年重大，指引很可能无法达到，但对长期财务状况不重大。流水线把申报编码为“无表述”；人工编码为“重大”。"),
        OBS("Flags", "标记",
            "Both filings say third-party cybersecurity experts were engaged, matching the outside-expert flag; neither mentions law enforcement, ransomware or data taken, and those flags are off. No dispute.",
            "两份申报都称聘请了第三方网络安全专家，与外部专家标记一致；都没有提到执法部门、勒索软件或数据被窃取，这些标记都为否。没有争议。"),
        OBS("Share price", "股价",
            "BSX fell 3.4% on the Item 8.01 filing and 5.9% on the Item 1.05 8-K, a day XLV fell 2.5% and Stryker 8.8%; it fell another 5.8% when results cut the outlook. The window ends on 8 December 2026, short of 120 trading days.",
            "Item 8.01 申报当天 BSX 下跌 3.4%，Item 1.05 8-K 当天下跌 5.9%，同日 XLV 下跌 2.5%、Stryker 下跌 8.8%；业绩下调展望时再跌 5.8%。窗口截至 2026年12月8日，不足 120 个交易日。"),
    ],
)


def patch_bsx(d):
    first_801(d, "26 Aug 2026, before the open", "2026年8月26日 开盘前", 14)
    d["materiality"] = [
        {"from": "2026-08-26", "to": "2026-09-08", "text": B("Not yet determined (Item 8.01)", "尚未确定（Item 8.01）")},
        {"from": "2026-09-08", "to": "2026-11-02", "text": B("Likely material to Q3 and FY2026 results", "很可能对 2026 年 Q3 和全年业绩重大"), "tone": "material"},
        {"from": "2026-11-02", "to": "2026-12-08", "text": B("10-Q: materially impacted Q3", "10-Q：对三季度造成重大影响"), "tone": "material"},
    ]
    m = b1.sec(d, "Materiality wording")
    b1.add_quotes(m, [
        Q("x8_1", "Accordingly, the Company has not yet determined whether the incident is reasonably likely to have a material impact on the Company.",
          "因此，公司尚未确定该事件是否很可能对公司产生重大影响。", "8-K (Item 8.01) · 26 Aug 2026", "8-K（Item 8.01）· 2026年8月26日"),
        Q("k8_1", "As of the date of this Current Report on Form 8-K, the Company does not expect the incident will have a material impact on its long-term financial condition.",
          "截至本报告日，公司预计该事件不会对其长期财务状况产生重大影响。", "8-K (Item 1.05) · 8 Sep 2026", "8-K（Item 1.05）· 2026年9月8日"),
    ])


PATCH["BSX"] = patch_bsx
TIMELINE_FIX["BSX"] = {}

# ---------------------------------------------------------------- HPE
HPE_C = "https://www.sec.gov/Archives/edgar/data/1645590/"
DEEP["HPE"] = dict(
    zoom=["2023-12-01", "2024-03-15"],
    src_add={"c_sec": HPE_C + "000000000024006387/filename1.pdf",
             "c_reply": HPE_C + "000164559024000111/filename1.htm",
             "c_end": HPE_C + "000000000024011726/filename1.pdf"},
    sources_add=[("c_sec", B("SEC staff comment letter on the Item 1.05 8-K (UPLOAD) · 4 Jun 2024", "SEC 工作人员就 Item 1.05 8-K 的意见函（UPLOAD）· 2024年6月4日")),
                 ("c_reply", B("HPE reply to SEC staff (CORRESP) · 18 Jun 2024", "HPE 回复 SEC 工作人员（CORRESP）· 2024年6月18日")),
                 ("c_end", B("SEC staff letter closing the review (UPLOAD) · 18 Oct 2024", "SEC 工作人员结束审阅的函件（UPLOAD）· 2024年10月18日"))],
    ex={
        "timeline": {
            "title": B("An Item 1.05 8-K that did not call the incident material; the SEC staff asked why Item 1.05 was used, and HPE answered that it had chosen the item voluntarily",
                       "一份没有认定事件重大的 Item 1.05 8-K；SEC 工作人员询问为何使用 Item 1.05，HPE 答复称是自愿选择该条目"),
            "src": B("Source: SEC EDGAR, HPE 8-K (Item 1.05) of 24 Jan 2024, SEC staff letters of 4 Jun and 18 Oct 2024, HPE reply of 18 Jun 2024, 10-Q for the quarter ended Jan 2024 and 10-K filings for fiscal 2023–2025. No 8-K/A was filed. The left panel zooms into Dec 2023 – mid-Mar 2024.",
                     "来源：SEC EDGAR，HPE 2024年1月24日 8-K（Item 1.05）、SEC 工作人员 2024年6月4日 和 10月18日 函件、HPE 2024年6月18日 回复、截至 2024年1月 的季度 10-Q、2023 至 2025 财年 10-K。没有提交 8-K/A。左侧面板放大显示 2023年12月至2024年3月中旬。"),
        },
        "matrix": {
            "title": B("Both Item 1C sections came after the incident and say no cyber risk, including previous incidents, has materially affected HPE",
                       "两份 Item 1C 都在事件之后，并称包括以往事件在内的网络风险都没有对 HPE 产生重大影响"),
            "src": B("Source: Item 1C of the 10-K for fiscal 2024 and 2025 (fiscal years end on 31 October; the fiscal 2023 10-K of 22 Dec 2023 predates the Item 1C requirement). Rows are rule-coded by this project’s pipeline; the incident sentences were read by hand (see the text).",
                     "来源：2024、2025 财年 10-K 的 Item 1C（财年截至 10月31日；2023年12月22日 提交的 2023 财年 10-K 早于 Item 1C 要求）。各行由本项目的规则编码得出；涉及事件的句子为人工阅读原文（见正文）。"),
        },
    },
    outcome_ex="timeline",
    outcome_add=[B(
        "No filing gives a cost for the incident, so there is no cost chart. The SEC staff letter of 4 June 2024 asked why HPE had filed under Item 1.05 when it had not found a material impact; HPE replied on 18 June that the trigger is a materiality determination about the incident, that it had not made one, and that it had filed under Item 1.05 voluntarily, noting Microsoft’s filing about the same actor. The staff closed the review on 18 October 2024.",
        "没有任何申报给出事件成本，因此不做成本图。SEC 工作人员 2024年6月4日 来函询问：既然 HPE 未发现重大影响，为何按 Item 1.05 申报；HPE 于 6月18日 答复称，触发条件是对事件本身的重大性认定，公司并未作出该认定，是自愿按 Item 1.05 申报，并提到微软就同一攻击者的申报。工作人员于 2024年10月18日 结束审阅。")],
    mat_first=Q("k8_1", "As of the date of this filing, the incident has not had a material impact on the Company’s operations, and the Company has not determined the incident is reasonably likely to materially impact the Company’s financial condition or results of operations.",
                "截至本申报日，该事件未对公司运营产生重大影响，公司也未认定该事件很可能对公司财务状况或经营成果产生重大影响。", "8-K (Item 1.05) · 24 Jan 2024", "8-K（Item 1.05）· 2024年1月24日"),
    outcome_quotes=[
        Q("c_reply", "While we did not determine that the incident was material to HPE at the time of filing, we believed in good faith that it was appropriate and reasonable to disclose the incident under Item 1.05.",
          "虽然我们在申报时并未认定该事件对 HPE 重大，但我们本着诚信认为，按 Item 1.05 披露该事件是适当且合理的。", "HPE reply to SEC staff (CORRESP) · 18 Jun 2024", "HPE 回复 SEC 工作人员（CORRESP）· 2024年6月18日"),
    ],
    i1c_ps=[B(
        "HPE’s fiscal year ends in October, so its first Item 1C came in the 10-K for fiscal 2024, filed in December 2024, after the incident. It puts the programme under a Global CISO and says no cyber risk, including from any previous incident, has materially affected the company; the risk factors in the same report name the email intrusion as an example. In fiscal 2025 the risk factor changed from impacts that “could include” remediation costs and lost revenue to impacts that “have included and could include” them.",
        "HPE 财年截至 10 月，因此首份 Item 1C 出现在 2024年12月 提交的 2024 财年 10-K 中，晚于事件。它由全球 CISO 领导安全项目，并称包括以往事件在内的网络风险都没有对公司产生重大影响；同一份年报的风险因素把邮箱入侵作为例子。2025 财年，风险因素的措辞从“可能包括”修复成本和收入损失，改为“已经包括并可能包括”。")],
    i1c_quotes=[
        Q("k241219", "To date, no risks from cybersecurity threats, including as a result of any previous cybersecurity incident, have materially affected us, including our business strategy, results of operations, or financial condition.",
          "迄今为止，网络安全威胁带来的风险（包括以往网络安全事件造成的风险）都没有对我们（包括业务战略、经营成果或财务状况）产生重大影响。", "10-K FY2024 · Item 1C", "10-K 2024 财年 · Item 1C"),
    ],
    obs=[
        OBS("Timing", "节奏",
            "Notified on 12 December 2023; the 8-K came 43 days later, after the close on 24 January 2024, three trading days after Microsoft’s Item 1.05 filing about the same actor. No amendment followed.",
            "2023年12月12日 接到通知；43 天后、2024年1月24日 收盘后提交 8-K，比微软就同一攻击者的 Item 1.05 申报晚三个交易日。之后没有修订。"),
        OBS("Wording", "措辞",
            "Filed under the item for material incidents without calling the incident material. HPE told the SEC staff it had filed under Item 1.05 voluntarily and that the item is triggered by a materiality determination, which it had not made.",
            "按重大事件条目提交，却没有认定事件重大。HPE 告诉 SEC 工作人员，它是自愿按 Item 1.05 申报，而该条目的触发条件是重大性认定，公司并未作出。"),
        OBS("SEC review", "SEC 审阅",
            "The only batch-4 case with SEC letters on the incident: one comment on 4 June 2024, a reply on 18 June and a closing letter on 18 October. HPE said it would take the staff’s May 2024 statement into account for future incidents.",
            "第 4 批中唯一有 SEC 就事件来函的案例：2024年6月4日 一条意见，6月18日 答复，10月18日 结束审阅。HPE 表示今后的事件会考虑工作人员 2024 年 5 月的声明。"),
        OBS("Share price", "股价",
            "HPE rose 1.0% the day after the 8-K. Its largest fall in the window, −8.9% on 9 January, came with the Juniper deal, before the filing.",
            "8-K 次日 HPE 上涨 1.0%。窗口内最大跌幅是 1月9日 的 −8.9%，来自申报前的 Juniper 收购消息。"),
    ],
)


def patch_hpe(d):
    row = [B("SEC letters on the incident", "SEC 就事件来函"),
           B("Comment 4 Jun 2024 (why Item 1.05?); reply 18 Jun; review closed 18 Oct 2024", "2024年6月4日 意见（为何用 Item 1.05）；6月18日 答复；10月18日 结束审阅")]
    for g in d["rail"]:
        if g["h"]["en"] == "Incident" and row not in g["rows"]:
            g["rows"].append(row)
    d["materiality"] = [
        {"from": "2024-01-24", "to": "2024-06-18", "text": B("Operations not material; financial impact not determined", "运营不重大；财务影响尚未确定")},
        {"from": "2024-06-18", "to": "2024-12-19", "text": B("Reply to SEC: not determined to be material; filed voluntarily", "回复 SEC：未认定重大；自愿申报")},
    ]
    m = b1.sec(d, "Materiality wording")
    # the full sentence (mat_first) replaces the shorter excerpt of it kept from the standard page
    m["quotes"] = [q for q in m["quotes"] if not q["text"].startswith("…the Company has not determined the incident")]
    b1.add_quotes(m, [
        Q("c_reply", "Please advise us as to why you determined to file under Item 1.05 of Form 8-K given the statement that the incident has not had a material impact on your operations, and you have not determined the incident is reasonably likely to materially impact your financial condition or results of operations.",
          "鉴于贵公司称该事件未对运营产生重大影响，且未认定其很可能对财务状况或经营成果产生重大影响，请说明贵公司为何决定按 8-K 的 Item 1.05 申报。", "SEC staff comment of 4 Jun 2024, as set out in HPE’s reply (CORRESP) · 18 Jun 2024", "SEC 工作人员 2024年6月4日 意见，引自 HPE 回复（CORRESP）· 2024年6月18日"),
    ])


PATCH["HPE"] = patch_hpe
TIMELINE_FIX["HPE"] = {}

# register with the batch-2 builder (its build() reads these dicts), so b2.build() works for batch-4 cases too
b2.DEEP.update(DEEP)
b2.TIMELINE_FIX.update(TIMELINE_FIX)

def _with_notes(cid, f):   # user decision 2026-12-09: disputed flags get a note; values unchanged (flag_notes.py)
    def g(d):
        f(d)
        flag_notes.apply(d, cid)
    return g


for _c in list(PATCH):
    if _c in flag_notes.NOTES:
        PATCH[_c] = _with_notes(_c, PATCH[_c])

b2.PATCH.update(PATCH)


if __name__ == "__main__":
    for cid in sys.argv[1:] or list(DEEP):
        b2.build(cid)
