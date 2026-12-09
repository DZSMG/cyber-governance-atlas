"""python -I scripts/cases/build_deep_batch5.py [ID ...]

Deep modules for batch 5 (OSUR, NPK, ST, UFPT, IRTC, EGHT). Same template and builder as build_deep_batch4.py
(DESIGN.md §7B.9-10): this file only holds the per-case content. Run after scripts/cases/merge_price.py; idempotent.
Quotes are checked verbatim by scripts/cases/verify_quotes.py and tests/test_deep_batch2.py (its BATCH2 list covers
batch 5 too).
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


def rail_add_rows(d, rows):
    for g in d["rail"]:
        if g["h"]["en"] == "Incident":
            for r in rows:
                if r not in g["rows"]:
                    g["rows"].append(r)


def drop_quote(d, section, prefix):
    s = b1.sec(d, section)
    s["quotes"] = [q for q in s["quotes"] if not q["text"].startswith(prefix)]


# ---------------------------------------------------------------- OSUR
OS = "https://www.sec.gov/Archives/edgar/data/1116463/"
DEEP["OSUR"] = dict(
    zoom=["2024-03-11", "2024-06-21"],
    src_add={"c_sec1": OS + "000000000024006063/filename1.pdf",
             "c_reply1": OS + "000119312524158340/filename1.htm",
             "c_sec2": OS + "000000000024011676/filename1.pdf",
             "c_reply2": OS + "000119312524248650/filename1.htm",
             "c_end": OS + "000000000024013356/filename1.pdf"},
    sources_add=[("c_sec1", B("SEC staff comment letter on the Item 1.05 8-K (UPLOAD) · 24 May 2024", "SEC 工作人员就 Item 1.05 8-K 的意见函（UPLOAD）· 2024年5月24日")),
                 ("c_reply1", B("OraSure reply to SEC staff (CORRESP) · 10 Jun 2024", "OraSure 回复 SEC 工作人员（CORRESP）· 2024年6月10日")),
                 ("c_sec2", B("Second SEC staff comment letter (UPLOAD) · 17 Oct 2024", "SEC 工作人员第二封意见函（UPLOAD）· 2024年10月17日")),
                 ("c_reply2", B("OraSure second reply (CORRESP) · 31 Oct 2024", "OraSure 第二次回复（CORRESP）· 2024年10月31日")),
                 ("c_end", B("SEC staff letter closing the review (UPLOAD) · 4 Dec 2024", "SEC 工作人员结束审阅的函件（UPLOAD）· 2024年12月4日"))],
    ex={
        "timeline": {
            "title": B("The 8-K said the incident was not material; asked by the SEC staff why it used Item 1.05, OraSure answered that it had judged the incident material on qualitative grounds, and declined to amend",
                       "8-K 称事件不重大；SEC 工作人员问为何使用 Item 1.05 时，OraSure 答复称已基于定性因素认定事件重大，并拒绝修订申报"),
            "src": B("Source: SEC EDGAR, OraSure 8-K (Items 1.05 and 7.01) of 12 Apr 2024, SEC staff letters of 24 May, 17 Oct and 4 Dec 2024, OraSure replies of 10 Jun and 31 Oct 2024, 10-Q filings for 2024 and 10-K filings for 2023–2025. No 8-K/A was filed. The left panel zooms into mid-Mar – Jun 2024.",
                     "来源：SEC EDGAR，OraSure 2024年4月12日 8-K（Item 1.05 和 7.01）、SEC 工作人员 2024年5月24日、10月17日 和 12月4日 函件、OraSure 2024年6月10日 和 10月31日 回复、2024 年各季 10-Q、2023 至 2025 年 10-K。没有提交 8-K/A。左侧面板放大显示 2024年3月中旬至6月。"),
        },
        "matrix": {
            "title": B("After the incident Item 1C gained a sentence that no cyber risk, including previous incidents, has materially affected operations or finances",
                       "事件之后，Item 1C 新增一句：包括以往事件在内的网络风险都没有对运营或财务产生重大影响"),
            "src": B("Source: Item 1C of the 10-K for 2023 (filed on 11 Mar 2024, before the incident), 2024 and 2025. Rows are rule-coded by this project’s pipeline; the incident sentences were read by hand (see the text).",
                     "来源：2023 年（2024年3月11日 提交，早于事件）、2024 年、2025 年 10-K 的 Item 1C。各行由本项目的规则编码得出；涉及事件的句子为人工阅读原文（见正文）。"),
        },
    },
    outcome_ex="timeline",
    outcome_add=[B(
        "No filing gives a cost for the incident, and the 2024 10-Q filings do not mention it, so there is no cost chart. The SEC staff asked twice about the 8-K. In June OraSure replied that it had found no material financial impact but had judged the incident material on qualitative grounds (reputation, customer and vendor relationships, possible litigation). In October the staff asked whether it would amend the 8-K; OraSure said the investigation was substantially complete and nothing material had changed. The review closed on 4 December 2024.",
        "没有任何申报给出事件成本，2024 年的 10-Q 也没有提到事件，因此不做成本图。SEC 工作人员就 8-K 两次提问。6 月 OraSure 答复称，财务上未发现重大影响，但基于定性因素（声誉、客户和供应商关系、可能的诉讼）认定事件重大。10 月工作人员询问是否会修订 8-K；OraSure 表示调查已基本完成，没有出现重大新情况。审阅于 2024年12月4日 结束。")],
    mat_first=Q("k8_1", "As of the date hereof, the incident has not had a material impact on the Company’s operations, financial systems, or its financial condition.",
                "截至本报告日，该事件未对公司运营、财务系统或财务状况产生重大影响。", "8-K (Item 1.05) · 12 Apr 2024", "8-K（Item 1.05）· 2024年4月12日"),
    outcome_quotes=[
        Q("c_reply1", "…the Company determined that the Incident was material based on qualitative considerations.",
          "……公司基于定性因素认定该事件重大。", "OraSure reply to SEC staff (CORRESP) · 10 Jun 2024", "OraSure 回复 SEC 工作人员（CORRESP）· 2024年6月10日"),
        Q("c_reply2", "Upon review of Instruction 2 to Item 1.05 of Form 8-K, the Company does not intend to file an amended Form 8-K at this time.",
          "经审阅 8-K 表格 Item 1.05 的说明 2，公司目前不打算提交修订后的 8-K。", "OraSure second reply (CORRESP) · 31 Oct 2024", "OraSure 第二次回复（CORRESP）· 2024年10月31日"),
    ],
    i1c_ps=[B(
        "The 2023 Item 1C was filed on 11 March 2024, about two weeks before the incident, with a vice-president of IT leading security and annual updates to the Audit Committee. The 2024 version, filed in March 2025, adds that no cyber risk, including any previous incident, has materially affected operations, financial systems or financial condition. That is consistent with the 8-K, but it leaves out the qualitative materiality OraSure described to the SEC staff.",
        "2023 年 Item 1C 于 2024年3月11日、事件前约两周提交，由 IT 副总裁负责安全，每年向审计委员会汇报一次。2025 年 3 月提交的 2024 年版本新增一句：包括以往事件在内的网络风险都没有对运营、财务系统或财务状况产生重大影响。这与 8-K 一致，但没有提到 OraSure 向 SEC 工作人员说明的定性重大性。")],
    i1c_quotes=[
        Q("k250307", "We do not believe that risks from cybersecurity threats, including as a result of any previous cybersecurity incidents have materially affected our operations, financial systems, or financial condition.",
          "我们认为，网络安全威胁带来的风险（包括以往网络安全事件造成的风险）没有对我们的运营、财务系统或财务状况产生重大影响。", "10-K 2024 · Item 1C", "10-K 2024 年 · Item 1C"),
    ],
    obs=[
        OBS("Timing", "节奏",
            "Aware on 27 March 2024; the 8-K came 16 days later, after the close on 12 April, under Items 1.05 and 7.01. No amendment followed, although the SEC staff asked about one.",
            "2024年3月27日 发现；16 天后、4月12日 收盘后按 Item 1.05 和 7.01 提交 8-K。尽管 SEC 工作人员问及修订，之后也没有修订。"),
        OBS("Wording", "措辞",
            "The 8-K said the incident was not material and was not expected to be. Only the reply to the SEC staff, made public later, says the company had judged it material on qualitative grounds.",
            "8-K 称事件不重大，预计也不会重大。只有之后公开的、给 SEC 工作人员的回复才说明，公司已基于定性因素认定事件重大。"),
        OBS("SEC review", "SEC 审阅",
            "Two rounds of comments on the 8-K: why Item 1.05 (24 May 2024) and whether to amend (17 Oct). The review closed on 4 December without an amendment. Earlier 2024 letters concerned the 10-K and non-GAAP figures, not the incident.",
            "SEC 就 8-K 两轮提问：为何使用 Item 1.05（2024年5月24日），以及是否修订（10月17日）。12月4日 审阅结束，没有修订。2024 年较早的函件涉及 10-K 和非 GAAP 数字，与事件无关。"),
        OBS("Coding", "编码",
            "This project hand-codes the 8-K as “not material”, which matches the 8-K text; the qualitative determination appears only in the SEC correspondence. Both are shown here; the coding is left unchanged.",
            "本项目把 8-K 人工编码为“不重大”，与 8-K 原文一致；定性重大的认定只出现在与 SEC 的往来函件中。本页同时列出两者，编码未改。"),
        OBS("Share price", "股价",
            "OSUR fell 4.3% on the filing day, before the after-hours filing, and 2.0% the next day; over the window it lost 26%, mostly after later results.",
            "申报当天（盘后申报之前）OSUR 下跌 4.3%，次日再跌 2.0%；整个窗口下跌 26%，主要发生在之后的业绩期。"),
    ],
)


def patch_osur(d):
    rail_add_rows(d, [
        [B("SEC letters on the incident", "SEC 就事件来函"),
         B("Comments 24 May and 17 Oct 2024; replies 10 Jun and 31 Oct; review closed 4 Dec 2024", "2024年5月24日 和 10月17日 意见；6月10日 和 10月31日 答复；12月4日 结束审阅")],
        [B("Told the SEC staff", "对 SEC 工作人员的说法"),
         B("Material on qualitative grounds (10 Jun 2024)", "基于定性因素认定重大（2024年6月10日）")],
    ])
    d["materiality"] = [
        {"from": "2024-04-12", "to": "2024-06-10", "text": B("Not material; not expected to be (8-K)", "不重大，预计也不会（8-K）")},
        {"from": "2024-06-10", "to": "2024-12-04", "text": B("To the SEC staff: material on qualitative grounds; no amendment", "对 SEC 工作人员：基于定性因素重大；不修订")},
    ]
    m = b1.sec(d, "Materiality wording")
    b1.add_quotes(m, [
        Q("c_reply1", "Please advise us as to why you determined to file under Item 1.05 of Form 8-K given the statement that the incident has not had a material impact on your operations, financial systems or financial condition, and you do not anticipate that the incident will have a material impact on your financial condition and results of operations moving forward.",
          "鉴于贵公司称该事件未对运营、财务系统或财务状况产生重大影响，且预计今后也不会对财务状况和经营成果产生重大影响，请说明贵公司为何决定按 8-K 的 Item 1.05 申报。", "SEC staff comment of 24 May 2024, as set out in OraSure’s reply (CORRESP) · 10 Jun 2024", "SEC 工作人员 2024年5月24日 意见，引自 OraSure 回复（CORRESP）· 2024年6月10日"),
    ])


PATCH["OSUR"] = patch_osur
TIMELINE_FIX["OSUR"] = {}

# ---------------------------------------------------------------- NPK
DEEP["NPK"] = dict(
    zoom=["2025-02-17", "2025-05-23"],
    ex={
        "timeline": {
            "title": B("An 8-K five days after the outage said the incident could be material; no update followed until the next annual report, a year later, said no material impact was found",
                       "停机五天后的 8-K 称事件可能重大；此后没有更新，直到一年后的年报才说未发现重大影响"),
            "src": B("Source: SEC EDGAR, National Presto 8-K (Item 1.05) of 6 Mar 2025, 10-K filings for 2023, 2024 and 2025, and 10-Q filings for 2025. No 8-K/A was filed. The left panel zooms into mid-Feb – late May 2025.",
                     "来源：SEC EDGAR，National Presto 2025年3月6日 8-K（Item 1.05）、2023、2024、2025 年 10-K 及 2025 年 10-Q。没有提交 8-K/A。左侧面板放大显示 2025年2月中旬至5月下旬。"),
        },
        "matrix": {
            "title": B("A short Item 1C (340 words) that names no security lead; the 2025 version records the incident and its outcome",
                       "简短的 Item 1C（340 词），没有点名安全负责人；2025 年版本记录了事件及其结果"),
            "src": B("Source: Item 1C of the 10-K for 2023, 2024 (filed eight days after the 8-K) and 2025. Rows are rule-coded by this project’s pipeline; the incident sentences were read by hand (see the text).",
                     "来源：2023、2024（8-K 后八天提交）、2025 年 10-K 的 Item 1C。各行由本项目的规则编码得出；涉及事件的句子为人工阅读原文（见正文）。"),
        },
    },
    outcome_ex="timeline",
    outcome_add=[B(
        "No filing gives a cost for the incident, so there is no cost chart. The 2025 10-Q filings and results releases do not mention it. The 10-K for 2025, filed on 13 March 2026, says the forensic investigation found no material impact on financial condition or results. A ransomware group’s claim reported in the trade press appears in no filing and is not used.",
        "没有任何申报给出事件成本，因此不做成本图。2025 年的 10-Q 和业绩新闻稿都没有提到事件。2026年3月13日 提交的 2025 年 10-K 称，取证调查未发现对财务状况或经营成果的重大影响。行业媒体报道的勒索软件组织认领没有出现在任何申报中，不予采用。")],
    mat_first=Q("k8_1", "While the full scope of the impact is not yet known, the incident could have the potential to have a material impact on the Registrant’s financial condition and results of operations.",
                "虽然影响的全部范围尚不清楚，但该事件有可能对公司的财务状况和经营成果产生重大影响。", "8-K (Item 1.05) · 6 Mar 2025", "8-K（Item 1.05）· 2025年3月6日"),
    outcome_quotes=[
        Q("k8_1", "The incident has temporarily impacted the Registrant’s operations, including shipping and receiving, some manufacturing processes, and various other back office functions, much of which are in the process of being restored.",
          "该事件暂时影响了公司的运营，包括发货和收货、部分生产流程以及其他各类后台职能，其中大部分正在恢复中。", "8-K (Item 1.05) · 6 Mar 2025", "8-K（Item 1.05）· 2025年3月6日"),
        Q("k260313", "The Company conducted a forensic investigation and analysis to assess the potential impact and found that there were no material impacts on the Company's financial condition and results of operations.",
          "公司进行了取证调查和分析以评估潜在影响，发现对公司财务状况和经营成果没有重大影响。", "10-K 2025 · Item 1C", "10-K 2025 年 · Item 1C"),
    ],
    i1c_ps=[B(
        "The Item 1C in force before the incident is 340 words and names no security lead. The 2024 10-K, filed eight days after the 8-K, repeats the 8-K’s outage description and says the incident could be material. The 2025 version, filed a year later, says the Board oversees cyber risk, each business segment runs its own programme, the disruption was temporary and the investigation found no material impact.",
        "事件前生效的 Item 1C 只有 340 词，没有点名安全负责人。8-K 后八天提交的 2024 年 10-K 重复了 8-K 对停机的描述，并称事件可能重大。一年后提交的 2025 年版本称，董事会监督网络风险，各业务分部自行运行安全项目，中断是暂时的，调查未发现重大影响。")],
    i1c_quotes=[
        Q("k250314", "While the full scope of the impact is not yet known, the incident could have the potential to have a material impact on the Company’s financial condition and results of operations.",
          "虽然影响的全部范围尚不清楚，但该事件有可能对公司的财务状况和经营成果产生重大影响。", "10-K 2024 · 14 Mar 2025", "10-K 2024 年 · 2025年3月14日"),
    ],
    obs=[
        OBS("Timing", "节奏",
            "The outage began on Saturday 1 March 2025; the 8-K came five days later, after the close on 6 March. No amendment followed.",
            "停机始于 2025年3月1日（周六）；五天后、3月6日 收盘后提交 8-K。之后没有修订。"),
        OBS("Wording", "措辞",
            "“Could have the potential to have a material impact” is the loosest materiality wording in the sample. It was not updated until the 10-K for 2025, a year later, said no material impact was found.",
            "“有可能产生重大影响”是样本中最宽松的重大性措辞。直到一年后的 2025 年 10-K 才更新，称未发现重大影响。"),
        OBS("Silence", "沉默期",
            "None of the three 2025 10-Q filings or results releases mentions the incident, so for a year the last word in the filings was “could be material”.",
            "2025 年三份 10-Q 和各季业绩新闻稿都没有提到事件，因此整整一年里申报中的最后说法是“可能重大”。"),
        OBS("Flags", "标记",
            "Operations disrupted is the only flag, as in the 8-K. The trade press reported a ransomware group’s claim, but no filing uses the word, so the ransomware flag stays off.",
            "唯一的标记是运营中断，与 8-K 一致。行业媒体报道过勒索软件组织认领，但申报中没有这个词，因此勒索软件标记保持为否。"),
        OBS("Share price", "股价",
            "NPK lost 8.2% between the outage and the filing and 3.8% the day after it, while XLI rose; by late August it had caught up with the ETF.",
            "从停机到申报 NPK 下跌 8.2%，申报次日再跌 3.8%，同期 XLI 上涨；到 8 月下旬已追平 ETF。"),
    ],
)


def patch_npk(d):
    rail_add_rows(d, [NO_LETTERS])
    d["materiality"] = [
        {"from": "2025-03-06", "to": "2026-03-13", "text": B("Could be material; no update for a year", "可能重大；一年内没有更新")},
        {"from": "2026-03-13", "to": "2026-03-27", "text": B("Investigation found no material impact (10-K 2025)", "调查未发现重大影响（2025 年 10-K）")},
    ]


PATCH["NPK"] = patch_npk
TIMELINE_FIX["NPK"] = {}

# ---------------------------------------------------------------- ST
SN = "https://www.sec.gov/Archives/edgar/data/1477294/"
DEEP["ST"] = dict(
    zoom=["2025-03-28", "2025-08-08"],
    src_add={"q251103": SN + "000147729425000131/st-20250930.htm"},
    ex={
        "timeline": {
            "title": B("Ransomware on a Sunday, an 8-K three days later expecting no material impact on the quarter; the next 10-Q added that files were taken, and later filings said there was no material impact",
                       "周日遭勒索软件攻击，三天后的 8-K 预计对当季没有重大影响；下一份 10-Q 补充说文件被窃取，之后的申报称没有重大影响"),
            "src": B("Source: SEC EDGAR, Sensata 8-K (Item 1.05) of 9 Apr 2025, 10-Q filings for Q1–Q3 2025 and 10-K filings for 2023–2025. No 8-K/A was filed. The left panel zooms into late Mar – early Aug 2025.",
                     "来源：SEC EDGAR，Sensata 2025年4月9日 8-K（Item 1.05）、2025 年一至三季度 10-Q、2023 至 2025 年 10-K。没有提交 8-K/A。左侧面板放大显示 2025年3月下旬至8月上旬。"),
        },
        "matrix": {
            "title": B("The Item 1C sentence that past incidents have not materially affected the business was kept word for word after the ransomware attack",
                       "“以往事件未对业务产生重大影响”这句话在勒索软件攻击后一字未改"),
            "src": B("Source: Item 1C of the 10-K for 2023, 2024 (filed on 28 Feb 2025, before the incident) and 2025. Rows are rule-coded by this project’s pipeline; the incident sentences were read by hand (see the text).",
                     "来源：2023、2024（2025年2月28日 提交，早于事件）、2025 年 10-K 的 Item 1C。各行由本项目的规则编码得出；涉及事件的句子为人工阅读原文（见正文）。"),
        },
    },
    outcome_ex="timeline",
    outcome_add=[B(
        "No filing gives a cost for the incident, so there is no cost chart. The first-quarter 10-Q says operations were disrupted for about two weeks and that files were taken. The second- and third-quarter 10-Q filings and the 2025 10-K say the incident did not have a material impact on results.",
        "没有任何申报给出事件成本，因此不做成本图。一季度 10-Q 称运营中断约两周，文件被窃取。二、三季度 10-Q 和 2025 年 10-K 称事件没有对业绩产生重大影响。")],
    mat_first=Q("k8_1", "As of the date of this Form 8-K, Sensata does not expect this incident to have a material impact on the Company’s financial results and operations for the three months ended June 30, 2025; however, the full scope and impact of this incident is not yet known and could result in a future determination that the incident will be material to the Company's financial statements and results of operations.",
                "截至本 8-K 日期，Sensata 预计该事件不会对公司截至 2025年6月30日 的三个月财务业绩和运营产生重大影响；但事件的全部范围和影响尚不清楚，将来可能认定其对公司财务报表和经营成果重大。", "8-K (Item 1.05) · 9 Apr 2025", "8-K（Item 1.05）· 2025年4月9日"),
    outcome_quotes=[
        Q("q250508", "Our ongoing investigation has identified evidence that files were taken from our environment.",
          "我们正在进行的调查发现了文件从我们的环境中被取走的证据。", "10-Q Q1 2025 · Subsequent events", "10-Q 2025 年 Q1 · 期后事项"),
        Q("q250729", "The incident temporarily impacted our operations, but the incident did not have a material impact on the Company’s financial results and operations for the three and six months ended June 30, 2025.",
          "该事件暂时影响了我们的运营，但没有对公司截至 2025年6月30日 的三个月和六个月财务业绩和运营产生重大影响。", "10-Q Q2 2025 · Notes", "10-Q 2025 年 Q2 · 附注"),
    ],
    i1c_ps=[B(
        "The 2024 Item 1C was filed on 28 February 2025, five weeks before the attack: an incident response plan with a dedicated team, Audit Committee oversight and a security vice-president or director leading the programme. The 2025 version keeps the sentence that past incidents have not materially affected the business word for word, and points to a note in the financial statements for the April 2025 incident.",
        "2024 年 Item 1C 于 2025年2月28日、攻击前五周提交：有事件响应计划和专门团队，审计委员会监督，由安全副总裁或总监负责。2025 年版本一字未改地保留了“以往事件未对业务产生重大影响”这句话，并指向财务报表附注中对 2025 年 4 月事件的说明。")],
    i1c_quotes=[
        Q("k260227", "…we believe that risks from prior cybersecurity threats, including as a result of any previous cybersecurity incidents, have not materially affected our business to date.",
          "……我们认为，以往的网络安全威胁带来的风险（包括以往网络安全事件造成的风险）迄今为止没有对我们的业务产生重大影响。", "10-K 2025 · Item 1C", "10-K 2025 年 · Item 1C"),
    ],
    obs=[
        OBS("Timing", "节奏",
            "Ransomware on Sunday 6 April 2025; the 8-K came three days later, after the close on 9 April. No amendment followed; updates came in the 10-Q filings.",
            "2025年4月6日（周日）遭勒索软件攻击；三天后、4月9日 收盘后提交 8-K。之后没有修订；更新都在 10-Q 中。"),
        OBS("Wording", "措辞",
            "The 8-K ruled out material impact only for the second quarter and left the door open; the first-quarter 10-Q extended that to the full year, and later filings closed it.",
            "8-K 只排除了对二季度的重大影响，并留有余地；一季度 10-Q 把范围扩大到全年，之后的申报才最终确认。"),
        OBS("Flags", "标记",
            "Ransomware and operations disrupted match the 8-K. Data taken is off, but the first-quarter 10-Q says files were taken. The flag value is kept; see the note beside the flags.",
            "勒索软件和运营中断与 8-K 一致。数据被窃取为否，但一季度 10-Q 称文件被窃取。标记取值保留，见标记旁的附注。"),
        OBS("Share price", "股价",
            "The 8-K came on the day of the tariff-pause rally; ST fell 6.9% the next day. Tariff news drove much larger moves before and after.",
            "8-K 恰逢关税暂停引发的大涨日；次日 ST 下跌 6.9%。前后更大的波动都来自关税消息。"),
    ],
)


def patch_st(d):
    rail_add_rows(d, [NO_LETTERS])
    drop_quote(d, "Materiality wording", "…Sensata does not expect this incident")
    d["materiality"] = [
        {"from": "2025-04-09", "to": "2025-05-08", "text": B("Not expected to be material to Q2", "预计对二季度不重大")},
        {"from": "2025-05-08", "to": "2025-07-29", "text": B("Not expected to be material to Q2 or 2025; files taken", "预计对二季度和全年都不重大；文件被窃取")},
        {"from": "2025-07-29", "to": "2026-02-27", "text": B("Did not have a material impact", "没有产生重大影响")},
    ]


PATCH["ST"] = patch_st
TIMELINE_FIX["ST"] = {}

# ---------------------------------------------------------------- UFPT
UF = "https://www.sec.gov/Archives/edgar/data/914156/"
DEEP["UFPT"] = dict(
    zoom=["2026-02-02", "2026-05-15"],
    src_add={"q260806": UF + "000162828026054428/ufpt-20260630.htm",
             "q261106": UF + "000162828026071504/ufpt-20260930.htm"},
    ex={
        "timeline": {
            "title": B("The 8-K came a minute after the fourth-quarter results and called the incident not reasonably likely to be material; the 10-K’s risk factor calls it a “material” IT incident",
                       "8-K 比四季度业绩晚一分钟提交，称事件不太可能重大；10-K 的风险因素却称之为“重大”IT 事件"),
            "src": B("Source: SEC EDGAR, UFP Technologies 8-K (Item 1.05) and results 8-K of 24 Feb 2026, 10-K filings for 2023–2025 and 10-Q filings for Q1–Q3 2026. No 8-K/A was filed. The left panel zooms into Feb – mid-May 2026.",
                     "来源：SEC EDGAR，UFP Technologies 2026年2月24日 8-K（Item 1.05）和业绩 8-K、2023 至 2025 年 10-K、2026 年一至三季度 10-Q。没有提交 8-K/A。左侧面板放大显示 2026年2月至5月中旬。"),
        },
        "matrix": {
            "title": B("The 2025 Item 1C, filed three days after the 8-K, nearly doubled in length and describes the incident",
                       "8-K 后三天提交的 2025 年 Item 1C 篇幅几乎翻倍，并描述了事件"),
            "src": B("Source: Item 1C of the 10-K for 2023, 2024 and 2025 (filed on 27 Feb 2026). Rows are rule-coded by this project’s pipeline; the incident sentences were read by hand (see the text).",
                     "来源：2023、2024、2025 年（2026年2月27日 提交）10-K 的 Item 1C。各行由本项目的规则编码得出；涉及事件的句子为人工阅读原文（见正文）。"),
        },
    },
    outcome_ex="timeline",
    outcome_add=[B(
        "No filing gives a cost for the incident; the 8-K says a significant portion of the direct costs should be covered by insurance, so there is no cost chart. The 10-Q filings for the first two quarters repeat that the incident is not reasonably likely to be material; the third-quarter 10-Q says it has not materially affected results.",
        "没有任何申报给出事件成本；8-K 称大部分直接成本预计由保险赔付，因此不做成本图。前两个季度的 10-Q 重申事件不太可能重大；三季度 10-Q 称事件没有对业绩产生重大影响。")],
    mat_first=Q("k8_1", "As of the date hereof, the incident has not had a material impact on the Company’s financial systems, operations or financial condition.",
                "截至本报告日，该事件未对公司的财务系统、运营或财务状况产生重大影响。", "8-K (Item 1.05) · 24 Feb 2026", "8-K（Item 1.05）· 2026年2月24日"),
    outcome_quotes=[
        Q("k8_1", "The Company currently expects that a significant portion of its direct costs incurred relating to containing, investigating and remediating the cybersecurity incident will be reimbursed through insurance recoveries.",
          "公司目前预计，与遏制、调查和修复该网络安全事件相关的直接成本中，相当大一部分将通过保险赔付得到补偿。", "8-K (Item 1.05) · 24 Feb 2026", "8-K（Item 1.05）· 2026年2月24日"),
        Q("q261106", "…our IT systems are operational in all material respects and the incident has not materially impacted our financial systems, results of operations, or financial condition.",
          "……我们的 IT 系统在所有重大方面均正常运行，该事件没有对我们的财务系统、经营成果或财务状况产生重大影响。", "10-Q Q3 2026 · MD&amp;A", "10-Q 2026 年 Q3 · MD&amp;A"),
    ],
    i1c_ps=[B(
        "The 2024 Item 1C (512 words) put an IT vice-president or director in charge. The 2025 version, filed on 27 February 2026, three days after the 8-K, runs to 979 words and describes the incident. It says no cyber risk, the incident included, has materially affected the company, while a risk factor in the same report is headed “We experienced a material information technology (“IT”) systems incident”.",
        "2024 年 Item 1C（512 词）由 IT 副总裁或总监负责。2026年2月27日、8-K 后三天提交的 2025 年版本扩展到 979 词，并描述了事件。它称包括这次事件在内的网络风险都没有对公司产生重大影响，而同一份年报中一条风险因素的标题却是“我们经历了一起重大信息技术（IT）系统事件”。")],
    i1c_quotes=[
        Q("k260227", "The Company does not believe that any risks from cybersecurity threats such as the Cyber Incident have materially affected or are reasonably likely to affect our business strategy, results of operations, or financial condition.",
          "公司认为，网络安全威胁（如本次网络事件）带来的任何风险都没有对我们的业务战略、经营成果或财务状况产生重大影响，也不太可能产生影响。", "10-K 2025 · Item 1C", "10-K 2025 年 · Item 1C"),
    ],
    obs=[
        OBS("Timing", "节奏",
            "Detected on Saturday 14 February 2026; the 8-K came ten days later, after the close on 24 February, a minute after the fourth-quarter results, and the 10-K followed three days later.",
            "2026年2月14日（周六）发现；十天后、2月24日 收盘后提交 8-K，比四季度业绩晚一分钟，三天后提交 10-K。"),
        OBS("Wording", "措辞",
            "Every filing says the incident is not reasonably likely to be material, yet the 10-K risk factor, repeated in each 10-Q, calls it a “material” IT systems incident. The word appears to describe the event, not its financial effect.",
            "每份申报都称事件不太可能重大，但 10-K 的风险因素（每份 10-Q 都重复引用）称之为“重大”IT 系统事件。这里的“重大”似乎是在描述事件本身，而不是财务影响。"),
        OBS("Flags", "标记",
            "Data taken matches the 8-K (“stolen or destroyed”). Operations disrupted is off: billing and label printing were hit, but operations continued in all material respects. No dispute.",
            "数据被窃取与 8-K 一致（“被窃取或销毁”）。运营中断为否：开票和标签打印受影响，但运营在所有重大方面持续进行。没有争议。"),
        OBS("Share price", "股价",
            "UFPT was almost flat the day after the combined release; its −9.4% and −10.2% days in February came with no filing, and results later drove it 34% higher.",
            "合并发布后次日 UFPT 几乎没动；2 月份 −9.4% 和 −10.2% 的两天都没有申报，之后业绩推动其上涨 34%。"),
    ],
)


def patch_ufpt(d):
    rail_add_rows(d, [NO_LETTERS, [B("Filed with", "同时提交"), B("Q4 2025 results, one minute earlier", "2025 年四季度业绩（早一分钟）")]])
    d["materiality"] = [
        {"from": "2026-02-24", "to": "2026-11-06", "text": B("Not material; not reasonably likely to be", "不重大，也不太可能重大")},
        {"from": "2026-11-06", "to": "2026-12-08", "text": B("Has not materially affected results", "没有对业绩产生重大影响")},
    ]


PATCH["UFPT"] = patch_ufpt
TIMELINE_FIX["UFPT"] = {}

# ---------------------------------------------------------------- IRTC
DEEP["IRTC"] = dict(
    zoom=["2026-06-01", "2026-08-14"],
    ex={
        "timeline": {
            "title": B("Declared material on 10 June because of the volume of data, filed on 15 June; the financial impact was not expected to be material, and costs came to $0.8 million in two quarters",
                       "6月10日 因数据量认定重大，6月15日 申报；预计财务影响不重大，两个季度成本合计 80 万美元"),
            "src": B("Source: SEC EDGAR, iRhythm 8-K (Item 1.05) of 15 Jun 2026, 10-Q filings for Q2 and Q3 2026 and 10-K filings for 2023–2025. No 8-K/A was filed. The left panel zooms into Jun – mid-Aug 2026.",
                     "来源：SEC EDGAR，iRhythm 2026年6月15日 8-K（Item 1.05）、2026 年二、三季度 10-Q、2023 至 2025 年 10-K。没有提交 8-K/A。左侧面板放大显示 2026年6月至8月中旬。"),
        },
        "cost": {
            "title": B("Incident costs added back to adjusted EBITDA: $686,000 in the quarter of the attack and $142,000 in the next",
                       "计入调整后 EBITDA 加回项的事件成本：事发当季 68.6 万美元，下一季度 14.2 万美元"),
            "src": B("Source: iRhythm 10-Q filings for Q2 and Q3 2026, $ thousands; the basis differs by company, as each discloses it. One basis: the “Cybersecurity incident” line in the adjusted EBITDA reconciliation, costs net of expected insurance recoveries. The nine-month total is $828,000.",
                     "来源：iRhythm 2026 年二、三季度 10-Q，单位千美元；口径因公司披露而异。单一口径：调整后 EBITDA 调节表中的“网络安全事件”一行，为扣除预计保险赔付后的成本。前九个月合计 82.8 万美元。"),
        },
        "matrix": {
            "title": B("Every Item 1C so far predates the incident: a CISO and a Chief Risk Officer, overseen by the Audit Committee",
                       "目前所有 Item 1C 都早于事件：CISO 和首席风险官，由审计委员会监督"),
            "src": B("Source: Item 1C of the 10-K for 2023, 2024 and 2025 (the last filed on 19 Feb 2026, four months before the incident). Rows are rule-coded by this project’s pipeline. The first annual report after the incident is due in early 2027.",
                     "来源：2023、2024、2025 年 10-K 的 Item 1C（最后一份于 2026年2月19日 提交，比事件早四个月）。各行由本项目的规则编码得出。事件后的第一份年报预计在 2027 年初提交。"),
        },
    },
    cost={
        "label": B("Incident costs", "事件成本"),
        "series": [{"k": "cost", "label": B("Cybersecurity incident costs, net of expected insurance ($ thousands)", "网络安全事件成本，扣除预计保险（千美元）"), "color": "primary"}],
        "bars": [
            {"label": B("Q2 2026", "2026 年 Q2"), "src": "q260806", "vals": {"cost": 686}},
            {"label": B("Q3 2026", "2026 年 Q3"), "src": "q261105", "vals": {"cost": 142}},
        ],
        "note": B(
            "Other figures, not on the chart because the basis differs: the 10-Q text rounds the costs to $0.7 million and $0.1 million ($0.8 million for nine months). The litigation settlements in the same quarters ($14.0 million and $49.8 million) concern a separate securities class action, not the incident; the class actions over the incident were not yet quantified. <a data-src='q260806'>10-Q Q2 2026 ↗</a> <a data-src='q261105'>10-Q Q3 2026 ↗</a>",
            "未放入图中的其他数字（口径不同）：10-Q 正文把成本四舍五入为 70 万和 10 万美元（前九个月 80 万美元）。同期的诉讼和解费用（1,400 万和 4,980 万美元）涉及另一起证券集体诉讼，与事件无关；与事件有关的集体诉讼尚无金额。<a data-src='q260806'>2026 年 Q2 10-Q ↗</a> <a data-src='q261105'>2026 年 Q3 10-Q ↗</a>"),
    },
    outcome_ex="cost",
    outcome_quotes=[
        Q("q261105", "For the three and nine months ended September 30, 2026, we incurred $0.1 million and $0.8 million, respectively, related to the Cybersecurity Incident.",
          "截至 2026年9月30日 的三个月和九个月，我们分别发生与网络安全事件相关的费用 10 万美元和 80 万美元。", "10-Q Q3 2026 · MD&amp;A", "10-Q 2026 年 Q3 · MD&amp;A"),
        Q("q260806", "We maintain cybersecurity insurance coverage to limit our exposure to losses such as those related to the Cybersecurity Incident.",
          "我们投保了网络安全保险，以限制与本次网络安全事件相关的损失等风险敞口。", "10-Q Q2 2026 · MD&amp;A", "10-Q 2026 年 Q2 · MD&amp;A"),
    ],
    i1c_ps=[B(
        "The 2025 Item 1C, filed on 19 February 2026, splits the work between a CISO (security) and a Chief Risk Officer (privacy), both reporting to the Audit Committee, and says no cyber threat has materially affected the company. The first annual report after the incident is not yet filed.",
        "2026年2月19日 提交的 2025 年 Item 1C 把职责分给 CISO（安全）和首席风险官（隐私），两人都向审计委员会汇报，并称没有网络威胁对公司产生重大影响。事件后的第一份年报尚未提交。")],
    i1c_quotes=[
        Q("k260219", "Based on our board of directors’ and management’s review of risks associated with cybersecurity threats, we have concluded that, to date, there have been no cybersecurity threats which have materially affected or are reasonably likely to materially affect our company, including our business strategy, results of operations, or financial condition.",
          "根据董事会和管理层对网络安全威胁相关风险的审查，我们得出结论：迄今为止，没有网络安全威胁对公司（包括业务战略、经营成果或财务状况）产生重大影响或合理可能产生重大影响。", "10-K 2025 · Item 1C", "10-K 2025 年 · Item 1C"),
    ],
    obs=[
        OBS("Timing", "节奏",
            "Identified on 8 June 2026, an extortion message on 9 June, declared material on 10 June; the 8-K came five days after that decision, after the close on 15 June. No amendment followed.",
            "2026年6月8日 发现，6月9日 收到勒索信息，6月10日 认定重大；认定后五天、6月15日 收盘后提交 8-K。之后没有修订。"),
        OBS("Wording", "措辞",
            "Material because of the volume of patient and other data, while the financial impact was not expected to be material. The automatic code reads “not yet determined”, which misses the explicit determination.",
            "因患者及其他数据量而认定重大，同时预计财务影响不重大。自动编码为“尚未确定”，漏掉了明确的认定。"),
        OBS("Cost", "成本",
            "Costs are small and shrinking ($686,000, then $142,000, net of expected insurance), but three class actions were filed in the first quarter after the incident and six by the next 10-Q.",
            "成本很小且在减少（扣除预计保险后 68.6 万美元，之后 14.2 万美元），但事件后第一个季度就有三起集体诉讼，到下一份 10-Q 增至六起。"),
        OBS("Flags", "标记",
            "Data taken matches the 8-K. Third party is off, although the data came from third-party-hosted applications through social engineering. The flag value is kept; see the note beside the flags.",
            "数据被窃取与 8-K 一致。涉及第三方为否，但数据来自第三方托管的应用、经社会工程获取。标记取值保留，见标记旁的附注。"),
        OBS("Share price", "股价",
            "IRTC rose before the filing and fell 4.3% and 6.5% on the two days after it; the −30.7% after third-quarter results is not linked to the incident in any filing.",
            "申报前 IRTC 上涨，申报后两天分别下跌 4.3% 和 6.5%；三季度业绩后的 −30.7% 在任何申报中都没有与事件挂钩。"),
    ],
)


def patch_irtc(d):
    rail_add_rows(d, [NO_LETTERS])
    m = b1.sec(d, "Materiality wording")
    b1.add_quotes(m, [
        Q("k8_1", "The Company believes, as of the date of this Current Report on Form 8-K, that the incident is not reasonably likely to have a material impact on the Company’s financial condition or results of operations.",
          "截至本 8-K 报告日，公司认为该事件不太可能对公司的财务状况或经营成果产生重大影响。", "8-K (Item 1.05) · 15 Jun 2026", "8-K（Item 1.05）· 2026年6月15日"),
    ])


PATCH["IRTC"] = patch_irtc
TIMELINE_FIX["IRTC"] = {}

# ---------------------------------------------------------------- EGHT
DEEP["EGHT"] = dict(
    zoom=["2026-06-01", "2026-08-14"],
    ex={
        "timeline": {
            "title": B("Reportable “due to the nature of the information accessed”, not material to finances; neither later 10-Q mentions the incident",
                       "因“所访问信息的性质”而申报，对财务不重大；之后的两份 10-Q 都没有提到事件"),
            "src": B("Source: SEC EDGAR, 8x8 8-K (Item 1.05) of 23 Jun 2026, 10-Q filings for the quarters ended Jun and Sep 2026 and 10-K filings for fiscal 2024–2026 (years ending in March). No 8-K/A was filed. The left panel zooms into Jun – mid-Aug 2026. The price window is incomplete (about 117 trading days after the 8-K).",
                     "来源：SEC EDGAR，8x8 2026年6月23日 8-K（Item 1.05）、截至 2026年6月 和 9月 的季度 10-Q、2024 至 2026 财年 10-K（财年截至 3 月）。没有提交 8-K/A。左侧面板放大显示 2026年6月至8月中旬。股价窗口未满（8-K 后约 117 个交易日）。"),
        },
        "matrix": {
            "title": B("Every Item 1C so far predates the incident: a CISO reporting functionally to the Chief Legal Officer",
                       "目前所有 Item 1C 都早于事件：CISO 职能上向首席法务官汇报"),
            "src": B("Source: Item 1C of the 10-K for fiscal 2024, 2025 and 2026 (the last filed on 22 May 2026, a month before the incident). Rows are rule-coded by this project’s pipeline. The first annual report after the incident is due in May 2027.",
                     "来源：2024、2025、2026 财年 10-K 的 Item 1C（最后一份于 2026年5月22日 提交，比事件早一个月）。各行由本项目的规则编码得出。事件后的第一份年报预计在 2027 年 5 月提交。"),
        },
    },
    outcome_ex="timeline",
    outcome_add=[B(
        "No filing gives a cost for the incident, and neither 10-Q filed since mentions it, so there is no cost chart.",
        "没有任何申报给出事件成本，此后提交的两份 10-Q 也都没有提到事件，因此不做成本图。")],
    outcome_quotes=[
        Q("k8_1", "The threat actor gained unauthorized access and exfiltrated certain information from 8x8’s Salesforce system.",
          "攻击者未经授权进入并窃取了 8x8 Salesforce 系统中的部分信息。", "8-K (Item 1.05) · 23 Jun 2026", "8-K（Item 1.05）· 2026年6月23日"),
        Q("k8_1", "The Company’s ability to serve customers has not been impacted, and its information systems remain operational and undisrupted.",
          "公司服务客户的能力没有受到影响，其信息系统保持运行，未受干扰。", "8-K (Item 1.05) · 23 Jun 2026", "8-K（Item 1.05）· 2026年6月23日"),
    ],
    i1c_ps=[B(
        "8x8’s fiscal year ends in March, so the latest Item 1C, filed on 22 May 2026, predates the incident by a month. It puts a CISO in charge, reporting functionally to the Chief Legal Officer and periodically to the chief executive and the board, and says no cyber threat has materially affected the company. The first annual report after the incident is due in May 2027.",
        "8x8 财年截至 3 月，因此最新的 Item 1C 于 2026年5月22日 提交，比事件早一个月。它由 CISO 负责，职能上向首席法务官汇报，并定期向首席执行官和董事会汇报，称没有网络威胁对公司产生重大影响。事件后的第一份年报预计在 2027 年 5 月提交。")],
    i1c_quotes=[
        Q("k260522", "To date, no cybersecurity threats, including as a result of any previous cybersecurity incidents, have materially affected the Company, including our business strategy, results of operations or financial condition.",
          "迄今为止，没有网络安全威胁（包括以往网络安全事件造成的威胁）对公司（包括业务战略、经营成果或财务状况）产生重大影响。", "10-K FY2026 · Item 1C", "10-K 2026 财年 · Item 1C"),
    ],
    obs=[
        OBS("Timing", "节奏",
            "Told on Saturday 13 June 2026 of access on 11–12 June; the 8-K came ten days later, after the close on 23 June. No amendment followed.",
            "2026年6月13日（周六）获知 6月11日至12日 的入侵；十天后、6月23日 收盘后提交 8-K。之后没有修订。"),
        OBS("Wording", "措辞",
            "Filed under Item 1.05 “due to the nature of the information accessed” (customer contract and sales data), while saying the incident is not expected to be material to operations or finances.",
            "因“所访问信息的性质”（客户合同和销售数据）按 Item 1.05 申报，同时称事件预计不会对运营或财务产生重大影响。"),
        OBS("Flags", "标记",
            "Operations disrupted is on, but the 8-K says systems remain “operational and undisrupted”; third party is off, although the access came through the Klue integration. The flag values are kept; see the notes beside the flags.",
            "运营中断为是，但 8-K 称系统“保持运行，未受干扰”；涉及第三方为否，但入侵经由 Klue 集成。标记取值保留，见标记旁的附注。"),
        OBS("Share price", "股价",
            "EGHT lost 6.7% between notice and filing and rose 3.6% the day after; the window ends about 117 trading days after the 8-K, short of 120.",
            "从接到通知到申报 EGHT 下跌 6.7%，申报次日上涨 3.6%；窗口截至 8-K 后约 117 个交易日，不足 120 个。"),
    ],
)


def patch_eght(d):
    rail_add_rows(d, [NO_LETTERS])


PATCH["EGHT"] = patch_eght
TIMELINE_FIX["EGHT"] = {}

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
