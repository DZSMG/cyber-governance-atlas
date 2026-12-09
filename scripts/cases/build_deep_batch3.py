"""python -I scripts/cases/build_deep_batch3.py [ID ...]

Deep modules for batch 3, one case per round (DNUT first; NUE, COIN, UNFI, FFIV, CPNG after approval). Same template
and builder as build_deep_batch2.py / build_deep_batch1.py (DESIGN.md §7B.9-10): this file only holds the per-case
content. Run after scripts/cases/merge_price.py; idempotent; backs up each case once to
web/_backup/<ID>_20261208_pre_deep.json (file name kept from batch 1). Quotes are checked verbatim by
scripts/cases/verify_quotes.py and tests/test_deep_batch2.py (BATCH2 list covers batch 3 too).
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import build_deep_batch1 as b1  # noqa: E402
import build_deep_batch2 as b2  # noqa: E402

B, Q, OBS = b1.B, b1.Q, b1.OBS
DEEP, TIMELINE_FIX, PATCH = {}, {}, {}

# ---------------------------------------------------------------- DNUT
KK = b1.SEC + "1857154/"
DEEP["DNUT"] = dict(
    zoom=["2024-11-20", "2025-03-05"],
    src_add={"c_sec": KK + "000000000025011483/filename1.pdf", "c_end": KK + "000000000026002878/filename1.pdf",
             "c_prev": KK + "000000000024013936/filename1.pdf",
             "n_dnut": "https://oag.ca.gov/system/files/Krispy%20Kreme%20-%20Sample%20Individual%20Notice%20-%20Confidential.pdf"},
    sources_add=[("c_sec", B("SEC staff comment letter on the fiscal 2024 10-K (UPLOAD) · 11 Dec 2025", "SEC 工作人员对 2024 财年 10-K 的意见函（UPLOAD）· 2025年12月11日")),
                 ("c_end", B("SEC staff letter closing the review (UPLOAD) · 23 Mar 2026", "SEC 工作人员结束审阅的函件（UPLOAD）· 2026年3月23日")),
                 ("n_dnut", B("Krispy Kreme notice of data breach, sample letter filed with the California Attorney General · 16 Jun 2025",
                              "Krispy Kreme 数据泄露通知（向加州总检察长提交的样本信）· 2025年6月16日")),
                 ("c_prev", B("SEC staff letter closing the fiscal 2023 10-K review (UPLOAD) · 18 Dec 2024", "SEC 工作人员结束 2023 财年 10-K 审阅的函件（UPLOAD）· 2024年12月18日"))],
    ex={
        "timeline": {
            "title": B("Material from the first filing, and firmer later: the fiscal 2025 10-K says the incident materially affected results",
                       "首份申报即称重大，此后措辞更确定：2025 财年 10-K 称事件已对经营成果产生重大影响"),
            "src": B("Source: SEC EDGAR, Krispy Kreme 8-K (Item 1.05) of 11 Dec 2024, 10-Q filings for Q1–Q3 2025 and 10-K filings for fiscal 2023–2025. No 8-K/A was filed. The left panel zooms into late Nov 2024 – early Mar 2025.",
                     "来源：SEC EDGAR，Krispy Kreme 2024年12月11日 8-K（Item 1.05）、2025 年一至三季度 10-Q、2023 至 2025 财年 10-K。没有提交 8-K/A。左侧面板放大显示 2024年11月下旬至 2025年3月上旬。"),
        },
        "cost": {
            "title": B("Remediation costs of $3.1, $4.4, $0.9 and $1.5 million in four quarters; insurance later paid $16.5 million for fiscal 2025",
                       "四个季度的修复成本分别为 310 万、440 万、90 万和 150 万美元；2025 财年保险赔付 1,650 万美元"),
            "src": B("Source: Krispy Kreme 10-K for fiscal 2024 and 10-Q filings for fiscal 2025, $ millions; the basis differs by company, as each discloses it. One basis: remediation costs of the incident, including fees for cybersecurity experts and other advisors, as itemised in the non-GAAP adjustments. The fiscal 2024 figure is for the year; the incident began in its fourth quarter. Q4 fiscal 2025 is not shown because the 10-K gives only a full-year figure, net of insurance.",
                     "来源：Krispy Kreme 2024 财年 10-K 及 2025 财年各季度 10-Q，单位百万美元；口径因公司披露而异。单一口径：非 GAAP 调整项中列出的事件修复成本，含网络安全专家和其他顾问费用。2024 财年数字为全年数，事件发生在该年第四季度。2025 财年第四季度不单列，因为 10-K 只披露扣除保险后的全年数字。"),
        },
        "matrix": {
            "title": B("Item 1C moves the lead from the CIO to a CISO and names the incident, yet the rule-coded “prior incident” row stays off",
                       "Item 1C 把负责人从 CIO 改为 CISO，并点名事件，但规则编码的“提及过往事件”一行始终为否"),
            "src": B("Source: Item 1C of the 10-K for fiscal 2023 (filed before the incident), 2024 and 2025. Rows are rule-coded by this project’s pipeline; the incident sentences were read by hand (see the text).",
                     "来源：2023 财年（事发前提交）、2024、2025 财年 10-K 的 Item 1C。各行由本项目的规则编码得出；涉及事件的句子为人工阅读原文（见正文）。"),
        },
    },
    cost={
        "label": B("Remediation costs", "修复成本"),
        "series": [{"k": "rem", "label": B("Remediation costs (experts and advisers)", "修复成本（专家和顾问费用）"), "color": "primary"}],
        "bars": [
            {"label": B("FY24 (Q4)", "2024 财年（Q4）"), "src": "k250227", "vals": {"rem": 3.1}},
            {"label": B("Q1 FY25", "2025 财年 Q1"), "src": "q250508", "vals": {"rem": 4.4}},
            {"label": B("Q2 FY25", "2025 财年 Q2"), "src": "q250808", "vals": {"rem": 0.9}},
            {"label": B("Q3 FY25", "2025 财年 Q3"), "src": "q251106", "vals": {"rem": 1.5}},
        ],
        "note": B(
            "Other figures, not on the chart because the basis differs: lost US revenue of about <strong>$11 million</strong> and an adjusted EBITDA hit of about $10 million in Q4 fiscal 2024; about $5 million of US inefficiencies early in Q1 fiscal 2025. Fiscal 2025 in the 10-K: remediation $7.4 million net of $2.4 million of insurance; cyber insurance proceeds of <strong>$16.5 million</strong>, including $14.1 million of business interruption recoveries ($9.3 million of them in Q3). <a data-src='k250227'>10-K FY2024 ↗</a> <a data-src='q250508'>10-Q Q1 2025 ↗</a> <a data-src='k260306'>10-K FY2025 ↗</a>",
            "未放入图中的其他数字（口径不同）：2024 财年第四季度美国收入损失约 <strong>1,100 万美元</strong>，调整后 EBITDA 影响约 1,000 万美元；2025 财年第一季度初美国业务效率损失约 500 万美元。2025 财年（据 10-K）：扣除 240 万美元保险后修复成本 740 万美元；网络安全保险赔付 <strong>1,650 万美元</strong>，其中营业中断赔款 1,410 万美元（三季度 930 万美元）。<a data-src='k250227'>2024 财年 10-K ↗</a> <a data-src='q250508'>2025 年 Q1 10-Q ↗</a> <a data-src='k260306'>2025 财年 10-K ↗</a>"),
    },
    outcome_ex="cost",
    mat_first=Q("k8_1", "…the incident has had and is reasonably likely to have a material impact on the Company’s business operations until recovery efforts are completed.",
                "……事件已经并很可能在恢复工作完成前对公司业务运营产生重大影响。", "8-K (Item 1.05) · 11 Dec 2024", "8-K（Item 1.05）· 2024年12月11日"),
    outcome_quotes=[
        Q("k250227", "U.S. organic revenue was also impacted adversely by an estimated $11 million in lost revenues related to the 2024 Cybersecurity Incident in the fourth quarter of fiscal 2024.",
          "美国有机收入还受到 2024 年网络安全事件的不利影响，估计 2024 财年第四季度收入损失约 1,100 万美元。", "10-K FY2024 · MD&amp;A", "10-K 2024 财年 · MD&amp;A"),
        Q("q250508", "Such costs included approximately $4.4 million of remediation expenses and, in addition, we estimate that the 2024 Cybersecurity Incident had an impact on Adjusted EBITDA within our U.S. segment in an amount of $5 million early in the first quarter, primarily related to operational inefficiencies.",
          "这些成本包括约 440 万美元的修复费用；此外，我们估计 2024 年网络安全事件在第一季度初对美国分部调整后 EBITDA 造成约 500 万美元的影响，主要与运营效率下降有关。", "10-Q Q1 2025 · MD&amp;A", "10-Q 2025 年 Q1 · MD&amp;A"),
        Q("k260306", "Other income, net of $24.1 million in fiscal 2025 was primarily related to $16.5 million of cyber insurance proceeds related to the 2024 Cybersecurity Incident, which includes $14.1 million of business interruption insurance recoveries.",
          "2025 财年其他收益净额 2,410 万美元，主要来自与 2024 年网络安全事件相关的 1,650 万美元网络保险赔付，其中包括 1,410 万美元营业中断保险赔款。", "10-K FY2025 · MD&amp;A", "10-K 2025 财年 · MD&amp;A"),
    ],
    i1c_ps=[B(
        "The fiscal 2023 Item 1C was filed in February 2024, before the incident, so here there is a before-and-after comparison. Read by hand, the fiscal 2023 version has the CIO lead the security organisation and says cyber risks, including past incidents, had not materially affected the business. From fiscal 2024 Item 1C names a CISO, who reports to the CIO in fiscal 2024 and to the CTO in fiscal 2025, and describes the incident: it “materially affected” operations and, in fiscal 2025, results of operations. Both later versions keep a sentence that, “except as set forth herein”, no cyber risk has materially affected the company. The rule-coded “prior incident” row is off in both later years although the incident is named.",
        "2023 财年 Item 1C 于 2024 年 2 月、事发前提交，所以本案可以做事发前后对比。人工阅读原文：2023 财年版本由 CIO 领导安全部门，并称包括过往事件在内的网络风险没有对业务产生重大影响。从 2024 财年起 Item 1C 指明一名 CISO（2024 财年向 CIO 汇报，2025 财年向 CTO 汇报），并描述了这次事件：它对运营产生了重大影响，2025 财年版本还加上了经营成果。之后两版都保留一句：“除本文所述外”，没有网络风险对公司产生重大影响。规则编码的“提及过往事件”一行在之后两年都为否，但事件已被点名。")],
    i1c_quotes=[
        Q("k240227", "Risk from cybersecurity threats, including relating to past incidents, have not materially affected our systems or business.",
          "网络安全威胁带来的风险（包括与过往事件相关的风险）没有对我们的系统或业务产生重大影响。", "10-K FY2023 · Item 1C (before the incident)", "10-K 2023 财年 · Item 1C（事发前）"),
        Q("k260306", "The incident materially affected the Company’s business operations and results of operations.",
          "该事件对公司的业务运营和经营成果产生了重大影响。", "10-K FY2025 · Item 1C", "10-K 2025 财年 · Item 1C"),
    ],
    rail_add=[
        [B("Remediation, FY2025 (net of $2.4M insurance)", "修复成本，2025 财年（扣除 240 万美元保险）"), [B("$7.4 million", "740 万美元"), "k260306"]],
    ],
    obs=[
        OBS("Timing", "节奏",
            "Notified on 29 November, the day after Thanksgiving; the Item 1.05 8-K came 12 days later, before the open on 11 December. No 8-K/A followed; later facts, including the June 2025 data breach notice, came in the 10-Q and 10-K filings.",
            "11月29日（感恩节次日）接到通知；12 天后、12月11日开盘前提交 Item 1.05 8-K。此后没有 8-K/A；后来的信息（包括 2025 年 6 月的数据泄露通知）都写在 10-Q 和 10-K 中。"),
        OBS("Wording", "措辞",
            "Material at once, on both counts: material to operations until recovery, and costs reasonably likely to be material to results. The 10-K for 2024 says operations were materially affected and results reasonably likely to be; the 10-K for 2025 says both were materially affected. The SEC’s later review of the 2024 10-K asked only about non-GAAP measures and segments, not the incident.",
            "一开始就称重大，而且两方面都是：在恢复前对运营重大，成本很可能对经营成果重大。2024 财年 10-K 称运营已受重大影响、经营成果很可能受重大影响；2025 财年 10-K 称两者都已受重大影响。SEC 后来审阅 2024 财年 10-K 时只问了非 GAAP 指标和分部数据，没有问事件。"),
        OBS("Cost channel", "成本渠道",
            "Two channels on different bases: remediation of $3.1, $4.4, $0.9 and $1.5 million in four reports, and lost sales and inefficiency estimated at about $10 million of fourth-quarter adjusted EBITDA plus $5 million early in 2025. Insurance then paid $16.5 million in fiscal 2025, mostly for business interruption.",
            "两条渠道，口径不同：四份报告中的修复成本 310 万、440 万、90 万和 150 万美元；以及销售损失和效率下降，估计四季度调整后 EBITDA 减少约 1,000 万美元、2025 年初再减少 500 万美元。之后保险在 2025 财年赔付 1,650 万美元，大部分是营业中断赔款。"),
        OBS("Item 1C", "Item 1C",
            "After the incident the lead moves from the CIO to a CISO, and the “have not materially affected” sentence gains an “except as set forth herein” before it; the rule-coded “prior incident” row misses the named incident.",
            "事件后负责人从 CIO 改为 CISO，“未产生重大影响”一句前面加上了“除本文所述外”；规则编码的“提及过往事件”一行漏掉了被点名的事件。"),
        OBS("Share price", "股价",
            "DNUT fell 8.0% between notification and the 8-K, before anything was public, and 0.8% on the filing day. Its largest falls, −21.9% and −24.7%, came on results days that also carried guidance, outlook and dividend news.",
            "从接到通知到提交 8-K（事件尚未公开），DNUT 下跌 8.0%；申报当天下跌 0.8%。最大跌幅 −21.9% 和 −24.7% 都出现在业绩日，当天同时发布了指引、展望和派息消息。"),
    ],
)
TIMELINE_FIX["DNUT"] = {
    ("2024-12-11", "k8_1"): B("8-K: material to operations until recovery; costs reasonably likely material to results", "8-K：恢复前对运营重大；成本很可能对经营成果重大"),
    ("2025-02-27", "k250227"): B("10-K: operations materially affected; $3.1 million remediation; about $11 million of lost US revenue", "10-K：运营受重大影响；修复成本 310 万美元；美国收入损失约 1,100 万美元"),
    ("2026-03-06", "k260306"): B("10-K: operations and results materially affected; $16.5 million of cyber insurance proceeds", "10-K：运营和经营成果均受重大影响；网络保险赔付 1,650 万美元"),
}


def patch_dnut(d):
    d["materiality"] = [
        {"from": "2024-12-11", "to": "2025-02-27", "text": B("Material to operations; costs likely material", "对运营重大；成本很可能重大"), "tone": "material"},
        {"from": "2025-02-27", "to": "2026-03-06", "text": B("10-K: operations materially affected", "10-K：运营受重大影响"), "tone": "material"},
    ]
    for g in d["rail"]:
        if g["h"]["en"] == "Incident":
            row = [B("SEC letters on the incident", "SEC 就事件来函"), B("None; the FY2024 10-K review asked about non-GAAP only", "无；对 2024 财年 10-K 的审阅只涉及非 GAAP")]
            # User decision 2026-12-09: keep "data taken" = no (SEC filings), with a note on the June 2025 breach notice
            # (data/cases/flags_manual_v3.csv, basis sec_filings_only).
            exf = [B("Data taken", "数据被窃取"), B("No*", "否*")]
            note = [B("* Note", "* 注"), [B("The flag follows the SEC filings, which do not say data was taken. The company’s breach notice of 16 June 2025, which later 10-Q and 10-K filings mention, says personal information of certain individuals was “impacted”.",
                                           "标记依据 SEC 申报原文，申报没有说数据被窃取。公司 2025年6月16日 的数据泄露通知（之后的 10-Q 和 10-K 提到过）称部分个人的个人信息“受到影响”。"), "n_dnut"]]
            for r in (row, exf, note):
                if r not in g["rows"]:
                    g["rows"].append(r)
    m = b1.sec(d, "Materiality wording")
    for p in m["ps"]:   # "few" overstated it: 12 of the 35 first Item 1.05 filings are hand-coded material (2026-12-09)
        p["en"] = p["en"].replace("Krispy Kreme is one of the few companies in this set to say material at once.",
                                  "Krispy Kreme said material at once, as 12 of the 35 incidents in this set do in their first Item 1.05 filing.")
        p["zh"] = p["zh"].replace("Krispy Kreme 是本数据集中少数一开始就认定重大的公司之一。",
                                  "Krispy Kreme 一开始就认定重大；本数据集 35 起事件中，有 12 起在首份 Item 1.05 申报中这样认定。")
    para = B("The SEC staff reviewed the 10-K for fiscal 2024: its letter of 11 December 2025 asked about non-GAAP adjustments and segment measures, not about the incident or its materiality, and the review closed on 23 March 2026. An earlier review of the fiscal 2023 10-K closed on 18 December 2024, a week after the 8-K, also without a comment on the incident. <a data-src='c_sec'></a> <a data-src='c_end'></a> <a data-src='c_prev'></a>",
             "SEC 工作人员审阅了 2024 财年 10-K：2025年12月11日 的意见函询问的是非 GAAP 调整项和分部指标，没有涉及事件及其重大性，审阅于 2026年3月23日 结束。此前对 2023 财年 10-K 的审阅于 2024年12月18日（8-K 后一周）结束，也没有就事件提出意见。<a data-src='c_sec'></a> <a data-src='c_end'></a> <a data-src='c_prev'></a>")
    if para not in m["ps"]:
        m["ps"].append(para)
    b1.add_quotes(m, [
        Q("k8_1", "The expected costs related to the incident, including the loss of revenues from digital sales during the recovery period, fees for our cybersecurity experts and other advisors, and costs to restore any impacted systems, are reasonably likely to have a material impact on the Company’s results of operations and financial condition.",
          "与事件相关的预期成本（包括恢复期间数字渠道销售收入的损失、网络安全专家和其他顾问的费用，以及恢复受影响系统的成本）很可能对公司的经营成果和财务状况产生重大影响。", "8-K (Item 1.05) · 11 Dec 2024", "8-K（Item 1.05）· 2024年12月11日"),
        Q("k8_1", "The Company does not expect this will have a long-term material impact on its results of operations and financial condition.",
          "公司预计这不会对其经营成果和财务状况产生长期重大影响。", "8-K (Item 1.05) · 11 Dec 2024", "8-K（Item 1.05）· 2024年12月11日"),
        Q("k250227", "The incident materially affected the Company’s business operations and is reasonably likely to materially impact the Company’s results of operations and financial condition.",
          "该事件对公司业务运营产生了重大影响，并很可能对公司的经营成果和财务状况产生重大影响。", "10-K FY2024 · Item 1C", "10-K 2024 财年 · Item 1C"),
    ])


PATCH["DNUT"] = patch_dnut

NO_LETTERS = [B("SEC letters on the incident", "SEC 就事件来函"), B("None public on EDGAR (checked 9 Dec 2026)", "EDGAR 上没有公开函件（2026年12月9日 查询）")]


def rail_rows(d, rows, first_label=None):
    for g in d["rail"]:
        if g["h"]["en"] == "Incident":
            for r in rows:
                if r not in g["rows"]:
                    g["rows"].append(r)


# ---------------------------------------------------------------- NUE
DEEP["NUE"] = dict(
    zoom=["2025-05-01", "2025-07-08"],
    ex={
        "timeline": {
            "title": B("“Monitoring” materiality in May; five weeks later the 8-K/A said limited data was taken and the incident was not material",
                       "5 月称“持续关注”重大性；五周后 8-K/A 称有限数据被窃取，事件不重大"),
            "src": B("Source: SEC EDGAR, Nucor 8-K (Item 1.05) of 14 May 2025 and 8-K/A of 20 Jun 2025, 10-Q filings for Q1–Q3 2025 and 10-K filings for fiscal 2024–2025. The left panel zooms into May – early Jul 2025.",
                     "来源：SEC EDGAR，纽柯 2025年5月14日 8-K（Item 1.05）和 2025年6月20日 8-K/A、2025 年一至三季度 10-Q、2024 至 2025 财年 10-K。左侧面板放大显示 2025年5月至7月上旬。"),
        },
        "matrix": {
            "title": B("Item 1C barely changes after the incident; a Cybersecurity Director leads in both years, though the rule coding finds no lead",
                       "事件后 Item 1C 几乎没变；两年都由网络安全总监负责，但规则编码没有识别出负责人"),
            "src": B("Source: Item 1C of the 10-K for fiscal 2024 (filed before the incident) and 2025. Rows are rule-coded by this project’s pipeline; the lead and incident sentences were read by hand (see the text).",
                     "来源：2024 财年（事发前提交）和 2025 财年 10-K 的 Item 1C。各行由本项目的规则编码得出；负责人和事件相关句子为人工阅读原文（见正文）。"),
        },
    },
    mat_first=Q("k8_1", "As the investigation of the incident is ongoing, the Company will continue to monitor the timing and materiality of the incident.",
                "由于事件调查仍在进行，公司将继续关注事件的时间和重大性。", "8-K (Item 1.05) · 14 May 2025", "8-K（Item 1.05）· 2025年5月14日"),
    outcome_add=[B(
        "No filing gives a cost for the incident: the 10-Q filings for 2025 and the results releases do not mention it, so there is no cost chart.",
        "没有任何申报给出事件成本：2025 年的 10-Q 和业绩新闻稿都没有提到事件，因此本页没有成本图。")],
    outcome_quotes=[
        Q("k8_2", "The Company’s investigation also determined that the threat actor exfiltrated limited data from the Company’s information technology systems.",
          "公司的调查还确定，攻击者从公司的信息技术系统中窃取了有限的数据。", "8-K/A (Item 1.05) · 20 Jun 2025", "8-K/A（Item 1.05）· 2025年6月20日"),
    ],
    i1c_ps=[B(
        "The fiscal 2024 Item 1C was filed in February 2025, before the incident, so the two versions are a before-and-after pair. Read by hand, both name a Cybersecurity Director who oversees monitoring and incident response and reports incidents to a management Risk Committee; the rule coding records no lead. The fiscal 2025 version does not name the May 2025 incident. It repeats, almost word for word, the sentence that no cyber risks, “including as a result of cybersecurity incidents we have experienced in the past”, have materially affected the company. The rule-coded “prior incident” row is off in both years.",
        "2024 财年 Item 1C 于 2025 年 2 月、事发前提交，所以两版正好是事发前后对比。人工阅读原文：两版都指明一名网络安全总监，负责监控和事件响应，并向管理层风险委员会报告事件；规则编码没有识别出负责人。2025 财年版本没有点名 2025 年 5 月的事件，只是几乎逐字重复一句：没有网络风险（“包括我们过去经历的网络安全事件”）对公司产生重大影响。规则编码的“提及过往事件”一行两年都为否。")],
    i1c_quotes=[
        Q("k250227", "The current Cybersecurity Director has more than twenty years of experience in the cybersecurity field and has broad expertise in cybersecurity threat assessments and detection, mitigation technologies, cybersecurity training, and incident response.",
          "现任网络安全总监在网络安全领域有二十多年经验，在威胁评估和检测、缓解技术、网络安全培训和事件响应方面有广泛专长。", "10-K FY2024 · Item 1C (before the incident)", "10-K 2024 财年 · Item 1C（事发前）"),
    ],
    obs=[
        OBS("Timing", "节奏",
            "The 8-K came before the open on 14 May and says only that Nucor “recently identified” the access, so the gap from discovery is not known. The 8-K/A followed 37 days later, also before the open.",
            "8-K 于 5月14日开盘前提交，只说纽柯“最近发现”了入侵，所以无法得知从发现到申报相隔多久。37 天后 8-K/A 同样在开盘前提交。"),
        OBS("Wording", "措辞",
            "Undetermined at first (“continue to monitor the timing and materiality”), then not material on every count in the 8-K/A: operations, financial condition and results. The 8-K/A is a true Item 1.05 amendment, and it is the only filing that says data was taken.",
            "起初未确定（“继续关注时间和重大性”），之后 8-K/A 称各方面都不重大：运营、财务状况和经营成果。8-K/A 是真正的 Item 1.05 修订，也是唯一说数据被窃取的申报。"),
        OBS("Cost channel", "成本渠道",
            "None disclosed: no cost, insurance or revenue figure in any later filing, and no SEC comment letter on the incident is public.",
            "没有披露：之后的申报都没有成本、保险或收入数字，EDGAR 上也没有就事件公开的 SEC 意见函。"),
        OBS("Item 1C", "Item 1C",
            "Almost unchanged after the incident; the generic “past incidents” sentence stays, and the Cybersecurity Director the text names is missed by the rule coding.",
            "事件后几乎没变；笼统的“过往事件”一句保留，正文指明的网络安全总监被规则编码漏掉。"),
        OBS("Share price", "股价",
            "NUE fell 1.6% and 1.4% on the two days from the 8-K while the materials ETF was flat; the 10.1% jump on 2 June came with the steel-tariff increase, not the incident.",
            "8-K 后两天 NUE 分别下跌 1.6% 和 1.4%，原材料 ETF 基本持平；6月2日 上涨 10.1% 与钢铁关税上调同时发生，与事件无关。"),
    ],
)
TIMELINE_FIX["NUE"] = {
    ("2025-02-27", "k250227"): B("Last annual report before the incident; Item 1C names a Cybersecurity Director", "事发前最后一份年报；Item 1C 指明网络安全总监"),
    ("2026-02-25", "k260225"): B("10-K: Item 1C does not name the incident; no material effect from past incidents", "10-K：Item 1C 未点名事件；称过往事件无重大影响"),
}


def patch_nue(d):
    rail_rows(d, [NO_LETTERS])
    for g in d["rail"]:
        if g["h"]["en"] == "Item 1C before the incident":
            for row in g["rows"]:
                if isinstance(row[0], dict) and row[0]["en"] == "Security lead" and isinstance(row[1], dict) and row[1]["en"] == "not stated":
                    row[1] = B("not stated by the rule coding (text: Cybersecurity Director)", "规则编码未识别（原文：网络安全总监）")
    for s in d["story"]:
        for p in s.get("ps", []):
            p["en"] = p["en"].replace("; the security lead it named was not stated.", "; by the rule coding it named no security lead, though the text names a Cybersecurity Director.")
            p["zh"] = p["zh"].replace("，指明的安全负责人为未说明。", "，按规则编码未指明安全负责人，但原文指明了网络安全总监。")
    m = b1.sec(d, "Materiality wording")
    b1.add_quotes(m, [
        Q("k8_2", "The cybersecurity incident has not had a material impact, and is not reasonably likely to have a material impact, on the Company’s business operations, and has not had a material impact, and is not reasonably likely to have a material impact, on the Company’s financial condition or results of operations.",
          "该网络安全事件没有、也不太可能对公司业务运营产生重大影响，没有、也不太可能对公司财务状况或经营成果产生重大影响。", "8-K/A (Item 1.05) · 20 Jun 2025", "8-K/A（Item 1.05）· 2025年6月20日"),
    ])


PATCH["NUE"] = patch_nue

# ---------------------------------------------------------------- COIN
CBX = b1.SEC + "1679788/"
DEEP["COIN"] = dict(
    zoom=["2025-05-01", "2025-08-08"],
    ex={
        "timeline": {
            "title": B("A cost range in the first filing, no materiality conclusion in any filing; the fiscal 2025 Item 1C names the incident",
                       "首份申报就给出成本区间，但没有任何申报给出重大性结论；2025 财年 Item 1C 点名了事件"),
            "src": B("Source: SEC EDGAR, Coinbase 8-K (Item 1.05) of 15 May 2025, 10-Q filings for Q2 2025 – Q3 2026 and 10-K filings for fiscal 2024–2025. No 8-K/A was filed. The left panel zooms into May – early Aug 2025.",
                     "来源：SEC EDGAR，Coinbase 2025年5月15日 8-K（Item 1.05）、2025 年二季度至 2026 年三季度 10-Q、2024 至 2025 财年 10-K。没有提交 8-K/A。左侧面板放大显示 2025年5月至8月上旬。"),
        },
        "cost": {
            "title": B("Incident losses of $306.7 million in the second quarter of 2025, then $48.0 million and $8.6 million; the full year 2025 came to $345.2 million, inside the 8-K range",
                       "事件损失 2025 年二季度 3.067 亿美元，此后 4,800 万和 860 万美元；2025 全年 3.452 亿美元，落在 8-K 的估计区间内"),
            "src": B("Source: Coinbase 10-Q filings for Q2 2025, Q3 2025 and Q1 2026, $ millions; the basis differs by company, as each discloses it. One basis: “Data Theft Incident losses”, the line Coinbase adds back in its Adjusted EBITDA reconciliation (voluntary customer reimbursements and direct legal costs; “net” of recoveries from Q1 2026). Q4 2025 is not shown because the 10-K gives only the full-year figure.",
                     "来源：Coinbase 2025 年二季度、三季度和 2026 年一季度 10-Q，单位百万美元；口径因公司披露而异。单一口径：Coinbase 在调整后 EBITDA 调节表中加回的“数据窃取事件损失”（自愿补偿客户和直接法律费用；2026 年一季度起为扣除追回款后的“净额”）。2025 年四季度不单列，因为 10-K 只给出全年数字。"),
        },
        "matrix": {
            "title": B("The fiscal 2025 Item 1C names the incident and the $311.2 million paid, yet the rule-coded “prior incident” row stays off",
                       "2025 财年 Item 1C 点名事件和已付的 3.112 亿美元，但规则编码的“提及过往事件”一行仍为否"),
            "src": B("Source: Item 1C of the 10-K for fiscal 2024 (filed before the incident) and 2025. Rows are rule-coded by this project’s pipeline; the incident sentences were read by hand (see the text).",
                     "来源：2024 财年（事发前提交）和 2025 财年 10-K 的 Item 1C。各行由本项目的规则编码得出；涉及事件的句子为人工阅读原文（见正文）。"),
        },
    },
    cost={
        "label": B("Incident losses", "事件损失"),
        "series": [{"k": "loss", "label": B("Data Theft Incident losses (Adjusted EBITDA add-back)", "数据窃取事件损失（调整后 EBITDA 加回项）"), "color": "primary"}],
        "bars": [
            {"label": B("Q2 2025", "2025 年 Q2"), "src": "q250731", "vals": {"loss": 306.7}},
            {"label": B("Q3 2025", "2025 年 Q3"), "src": "q251030", "vals": {"loss": 48.0}},
            {"label": B("Q1 2026", "2026 年 Q1"), "src": "q260507", "vals": {"loss": 8.6}},
        ],
        "note": B(
            "Other figures, not on the chart: the 8-K estimated about <strong>$180–400 million</strong>; the 10-K gives <strong>$345.2 million</strong> net for 2025, and cash paid of $253.4 million in the first half and $311.2 million for the year. In Q2 2026 the same line was a net recovery of $33.9 million; the Q3 2026 10-Q no longer shows it. <a data-src='k8_1'>8-K ↗</a> <a data-src='k260212'>10-K FY2025 ↗</a> <a data-src='q260730'>10-Q Q2 2026 ↗</a>",
            "未放入图中的其他数字：8-K 估计约 <strong>1.8 亿至 4 亿美元</strong>；10-K 披露 2025 全年净额 <strong>3.452 亿美元</strong>，上半年已付现金 2.534 亿美元，全年 3.112 亿美元。2026 年二季度同一行为净追回 3,390 万美元；2026 年三季度 10-Q 不再列示。<a data-src='k8_1'>8-K ↗</a> <a data-src='k260212'>2025 财年 10-K ↗</a> <a data-src='q260730'>2026 年 Q2 10-Q ↗</a>"),
    },
    outcome_ex="cost",
    mat_first=Q("k8_1", "While Coinbase has not experienced material operational impacts from these events as of the date hereof, the full financial impact of the Incident on the Company is still in the process of being assessed.",
                "虽然截至本报告日 Coinbase 没有因这些事件遭受重大运营影响，但事件对公司的全部财务影响仍在评估中。", "8-K (Item 1.05) · 15 May 2025", "8-K（Item 1.05）· 2025年5月15日"),
    outcome_quotes=[
        Q("k260212", "During the year ended December 31, 2025, we paid $311.2 million of cash related to the Data Theft Incident, comprising voluntary customer reimbursements and direct legal costs.",
          "截至 2025年12月31日 的年度内，我们支付了与数据窃取事件相关的现金 3.112 亿美元，包括自愿补偿客户和直接法律费用。", "10-K FY2025 · Item 1C", "10-K 2025 财年 · Item 1C"),
    ],
    i1c_ps=[B(
        "The fiscal 2024 Item 1C was filed in February 2025, before the incident. Read by hand, it has a Chief Security Officer who, with the CISO, leads a cybersecurity group of the enterprise risk working group. The fiscal 2025 version describes the incident, says no passwords or private keys were compromised and gives the $311.2 million paid in 2025, then states that, “except as set forth herein”, no cyber risk has materially impacted the company. The rule-coded “prior incident” row is off although the incident is named.",
        "2024 财年 Item 1C 于 2025 年 2 月、事发前提交。人工阅读原文：首席安全官（CSO）与 CISO 一起领导企业风险工作组下的网络安全小组。2025 财年版本描述了事件，称没有密码或私钥泄露，并给出 2025 年已付的 3.112 亿美元，然后称“除本文所述外”，没有网络风险对公司产生重大影响。规则编码的“提及过往事件”一行为否，但事件已被点名。")],
    i1c_quotes=[
        Q("k260212", "Over the past fiscal year, except as set forth herein, we have not identified any cybersecurity-related risks that have materially impacted our operations, business strategy, operating results, or financial condition.",
          "过去一个财年，除本文所述外，我们没有发现任何对我们的运营、业务战略、经营成果或财务状况产生重大影响的网络安全相关风险。", "10-K FY2025 · Item 1C", "10-K 2025 财年 · Item 1C"),
    ],
    obs=[
        OBS("Timing", "节奏",
            "The extortion email came on Sunday 11 May and the 8-K before the open four days later; Coinbase says it had detected the improper access in earlier months and fired those involved. No 8-K/A followed; the figures came in 10-Q and 10-K filings.",
            "勒索邮件于 5月11日（周日）到达，四天后开盘前提交 8-K；公司称此前几个月已发现不当访问并解雇了相关人员。此后没有 8-K/A；数字都在 10-Q 和 10-K 中披露。"),
        OBS("Wording", "措辞",
            "No materiality conclusion in any filing: no material operational impact “as of the date hereof”, financial impact “still in the process of being assessed”, yet a cost range of about $180–400 million. This page keeps the hand code “not yet determined”; the range is a number, not a conclusion.",
            "没有任何申报给出重大性结论：截至报告日运营未受重大影响，财务影响“仍在评估中”，但同时给出约 1.8 亿至 4 亿美元的成本区间。本页保留人工编码“尚未确定”；区间是数字，不是结论。"),
        OBS("Cost channel", "成本渠道",
            "Mostly voluntary reimbursement of customers who were tricked into sending funds, plus legal costs: $306.7 million in the first quarter after the 8-K, $345.2 million net for 2025, within the 8-K range; recoveries outweighed new losses in Q2 2026.",
            "主要是自愿补偿被骗转出资金的客户，以及法律费用：8-K 后第一个季度 3.067 亿美元，2025 全年净额 3.452 亿美元，落在 8-K 区间内；2026 年二季度追回款超过新增损失。"),
        OBS("Item 1C", "Item 1C",
            "The fiscal 2025 Item 1C names the incident and the cash paid; the rule-coded “prior incident” row misses it.",
            "2025 财年 Item 1C 点名事件和已付现金；规则编码的“提及过往事件”一行漏判。"),
        OBS("Share price", "股价",
            "The −7.2% on the 8-K day shares the day with a reported SEC inquiry into user figures, and follows a 24% jump on the S&amp;P 500 news; it is not attributed to the incident alone.",
            "8-K 当天的 −7.2% 同时伴随 SEC 调查用户数字的报道，且紧接在因纳入标普 500 而上涨 24% 之后；不把它只归因于事件。"),
    ],
)
TIMELINE_FIX["COIN"] = {
    ("2025-10-30", "q251030"): B("10-Q: $48.0 million of incident losses in the quarter", "10-Q：本季度事件损失 4,800 万美元"),
    ("2026-02-12", "k260212"): B("10-K: Item 1C names the incident; $311.2 million paid in 2025", "10-K：Item 1C 点名事件；2025 年已付 3.112 亿美元"),
    ("2026-05-07", "q260507"): B("10-Q: $8.6 million of incident losses, net", "10-Q：事件损失净额 860 万美元"),
    ("2026-07-30", "q260730"): B("10-Q: net recovery of $33.9 million", "10-Q：净追回 3,390 万美元"),
}


def patch_coin(d):
    rail_rows(d, [[B("SEC letters on the incident", "SEC 就事件来函"),
                   B("None public on EDGAR (checked 9 Dec 2026); the last exchange of letters ended in March 2025, before the incident",
                     "EDGAR 上没有公开函件（2026年12月9日 查询）；最近一轮函件往来于 2025 年 3 月、事发前结束")]])
    for g in d["rail"]:
        if g["h"]["en"] == "Item 1C before the incident":
            for row in g["rows"]:
                if row[0] == "Security lead" or (isinstance(row[0], dict) and row[0].get("en") == "Security lead"):
                    if row[1] == "CISO":
                        row[1] = B("CISO (with a Chief Security Officer)", "CISO（另有首席安全官）")
    d["materiality"] = [
        {"from": "2025-05-15", "to": "2026-02-12", "text": B("No material operational impact so far; financial impact being assessed; cost range given", "截至当时运营未受重大影响；财务影响在评估；给出成本区间")},
        {"from": "2026-02-12", "to": "2026-10-29", "text": B("10-K: no other risk material, “except as set forth herein”", "10-K：“除本文所述外”无其他重大风险")},
    ]
    m = b1.sec(d, "Materiality wording")
    b1.add_quotes(m, [
        Q("k8_1", "Since receipt of the email, the Company has assessed the email to be credible, and has concluded that these prior instances of improper data access were part of a single campaign (the “Incident”) that succeeded in taking data from internal systems.",
          "收到邮件后，公司评估认为邮件可信，并认定此前几次不当数据访问属于同一场攻击（“事件”），该攻击成功从内部系统中获取了数据。", "8-K (Item 1.05) · 15 May 2025", "8-K（Item 1.05）· 2025年5月15日"),
    ])


PATCH["COIN"] = patch_coin

# ---------------------------------------------------------------- UNFI
DEEP["UNFI"] = dict(
    zoom=["2025-06-01", "2025-08-05"],
    ex={
        "timeline": {
            "title": B("An Item 8.01 filing first, then an Item 1.05 8-K 21 days after awareness that called the quarter’s hit material; insurance later paid $45 million",
                       "先提交 Item 8.01，发现后 21 天才提交 Item 1.05 8-K，称对当季影响重大；之后保险赔付 4,500 万美元"),
            "src": B("Source: SEC EDGAR, UNFI 8-K (Item 8.01) of 9 Jun 2025, 8-K (Item 1.05) of 26 Jun 2025, 8-K (Item 7.01) of 16 Jul 2025, 10-Q filings for Q1–Q3 fiscal 2026 and 10-K filings for fiscal 2024–2026. No 8-K/A was filed. The left panel zooms into Jun – early Aug 2025.",
                     "来源：SEC EDGAR，UNFI 2025年6月9日 8-K（Item 8.01）、2025年6月26日 8-K（Item 1.05）、2025年7月16日 8-K（Item 7.01）、2026 财年一至三季度 10-Q、2024 至 2026 财年 10-K。没有提交 8-K/A。左侧面板放大显示 2025年6月至8月上旬。"),
        },
        "cost": {
            "title": B("Incremental incident costs and charges of $26 million in the quarter of the attack, then $14, $7 and $1 million; insurance paid $10, $10 and $20 million over the same three quarters",
                       "事件增量成本和费用：发生当季 2,600 万美元，之后 1,400 万、700 万和 100 万美元；同期三个季度保险分别赔付 1,000 万、1,000 万和 2,000 万美元"),
            "src": B("Source: UNFI 10-K for fiscal 2025 and 10-Q filings for Q1–Q3 fiscal 2026, $ millions; the basis differs by company, as each discloses it. One basis: “incremental costs and charges related to the Cybersecurity Incident”, mostly shrink in gross profit plus outside experts in operating expenses. Q4 fiscal 2026 is not shown because the fiscal 2026 10-K gives only the full-year figure ($24 million). Insurance proceeds are a separate line and are not netted.",
                     "来源：UNFI 2025 财年 10-K 及 2026 财年一至三季度 10-Q，单位百万美元；口径因公司披露而异。单一口径：“与网络安全事件相关的增量成本和费用”，主要是计入毛利的损耗，加上计入营业费用的外部专家费用。2026 财年四季度不单列，因为 2026 财年 10-K 只给出全年数字（2,400 万美元）。保险赔付是另一行，不相抵。"),
        },
        "matrix": {
            "title": B("Item 1C names the incident in fiscal 2025 and 2026, yet the rule-coded “prior incident” row stays off",
                       "2025 和 2026 财年的 Item 1C 都点名了事件，但规则编码的“提及过往事件”一行始终为否"),
            "src": B("Source: Item 1C of the 10-K for fiscal 2024 (filed before the incident), 2025 and 2026. Rows are rule-coded by this project’s pipeline; the incident sentences were read by hand (see the text).",
                     "来源：2024 财年（事发前提交）、2025、2026 财年 10-K 的 Item 1C。各行由本项目的规则编码得出；涉及事件的句子为人工阅读原文（见正文）。"),
        },
    },
    cost={
        "label": B("Incremental costs", "增量成本"),
        "series": [{"k": "cost", "label": B("Incremental costs and charges", "增量成本和费用"), "color": "primary"}],
        "bars": [
            {"label": B("Q4 FY25", "2025 财年 Q4"), "src": "k251001", "vals": {"cost": 26}},
            {"label": B("Q1 FY26", "2026 财年 Q1"), "src": "q251202", "vals": {"cost": 14}},
            {"label": B("Q2 FY26", "2026 财年 Q2"), "src": "q260310", "vals": {"cost": 7}},
            {"label": B("Q3 FY26", "2026 财年 Q3"), "src": "q260609", "vals": {"cost": 1}},
        ],
        "note": B(
            "Other figures, not on the chart because the basis differs: lost sales of about <strong>$400 million</strong> and about $50 million less adjusted EBITDA in fiscal 2025 (estimates); insurance proceeds of $10, $10 and $20 million in Q1–Q3 fiscal 2026 and <strong>$45 million</strong> for the year, against $24 million of costs. <a data-src='k251001'>10-K FY2025 ↗</a> <a data-src='q260609'>10-Q Q3 FY26 ↗</a> <a data-src='k260914'>10-K FY2026 ↗</a>",
            "未放入图中的其他数字（口径不同）：2025 财年销售损失约 <strong>4 亿美元</strong>、调整后 EBITDA 减少约 5,000 万美元（均为估计）；2026 财年一至三季度保险赔付 1,000 万、1,000 万和 2,000 万美元，全年 <strong>4,500 万美元</strong>，同年成本 2,400 万美元。<a data-src='k251001'>2025 财年 10-K ↗</a> <a data-src='q260609'>2026 财年 Q3 10-Q ↗</a> <a data-src='k260914'>2026 财年 10-K ↗</a>"),
    },
    outcome_ex="cost",
    mat_first=Q("k8_1", "…management believes that the incident is reasonably likely to have a material impact on the Company’s net income/(loss) and adjusted EBITDA for the fourth fiscal quarter of 2025 compared to its internal projections prior to the incident.",
                "……管理层认为，与事件发生前的内部预测相比，该事件很可能对公司 2025 财年第四季度的净利润/（亏损）和调整后 EBITDA 产生重大影响。", "8-K (Item 1.05) · 26 Jun 2025", "8-K（Item 1.05）· 2025年6月26日"),
    outcome_quotes=[
        Q("k251001", "Net sales were adversely impacted by an estimated $400 million in lost sales related to the Cybersecurity Incident in fiscal 2025.",
          "2025 财年净销售额受到网络安全事件的不利影响，估计损失销售额约 4 亿美元。", "10-K FY2025 · MD&amp;A", "10-K 2025 财年 · MD&amp;A"),
        Q("q260609", "The Company received insurance proceeds of $ 20 million in the third quarter of fiscal 2026 and $ 40 million in fiscal 2026 year-to-date, related to the Cybersecurity Incident the Company experienced in the fourth quarter of fiscal 2025, which were recognized as a reduction to Operating expenses in the Condensed Consolidated Statements of Operations.",
          "公司在 2026 财年第三季度收到与 2025 财年第四季度网络安全事件相关的保险赔付 2,000 万美元，本财年累计 4,000 万美元，计入营业费用的减项。", "10-Q Q3 FY2026 · notes", "10-Q 2026 财年 Q3 · 附注"),
    ],
    i1c_ps=[B(
        "The fiscal 2024 Item 1C was filed in October 2024, before the incident, with a CISO leading a dedicated security team. The fiscal 2025 Item 1C describes the incident, the systems taken offline and the effect on fourth-quarter results, and says that, other than this incident, none has materially impacted the company; the fiscal 2026 version keeps a shorter account. The rule-coded “prior incident” row is off in both later years although the incident is named.",
        "2024 财年 Item 1C 于 2024 年 10 月、事发前提交，由 CISO 领导专门的安全团队。2025 财年 Item 1C 描述了事件、系统下线和对四季度业绩的影响，并称除这次事件外，没有其他事件对公司产生重大影响；2026 财年版本保留了较短的描述。规则编码的“提及过往事件”一行在之后两年都为否，但事件已被点名。")],
    i1c_quotes=[
        Q("k251001", "Other than the Cybersecurity Incident, we have not experienced any cybersecurity incidents that have materially impacted or are likely to materially impact our business strategy, results of operations or financial condition.",
          "除这次网络安全事件外，我们没有遭遇过对业务战略、经营成果或财务状况产生或可能产生重大影响的网络安全事件。", "10-K FY2025 · Item 1C", "10-K 2025 财年 · Item 1C"),
    ],
    obs=[
        OBS("Timing", "节奏",
            "Aware on 5 June; an Item 8.01 8-K four days later, before the open; the Item 1.05 8-K came 21 days after awareness, after the close and after systems were restored. No 8-K/A followed; the estimate came in an Item 7.01 update on 16 July.",
            "6月5日 发现；四天后开盘前提交 Item 8.01 8-K；发现后 21 天、系统恢复后才在收盘后提交 Item 1.05 8-K。此后没有 8-K/A；估计数字在 7月16日 的 Item 7.01 更新中给出。"),
        OBS("Wording", "措辞",
            "Material in a narrow sense: reasonably likely material to one quarter’s net income and adjusted EBITDA “compared to its internal projections”, not to financial condition or longer-term objectives. The 8.01 filing said nothing about materiality.",
            "范围很窄的重大：与内部预测相比，很可能对一个季度的净利润和调整后 EBITDA 重大，但对财务状况和长期目标不重大。8.01 申报没有任何重大性表述。"),
        OBS("Cost channel", "成本渠道",
            "Lost sales (about $400 million) dwarf the booked costs ($26 million in the quarter, $24 million in the next year); insurance then paid $45 million, more than the second year’s costs.",
            "销售损失（约 4 亿美元）远大于入账成本（当季 2,600 万美元，次年 2,400 万美元）；之后保险赔付 4,500 万美元，超过次年成本。"),
        OBS("Item 1C", "Item 1C",
            "Both later Item 1C sections name the incident; the rule-coded “prior incident” row misses it. The law-enforcement and outside-expert flags were missed too, because they appear only in the Item 8.01 filing (corrected in flags_manual_v2).",
            "之后两份 Item 1C 都点名了事件；规则编码的“提及过往事件”一行漏判。执法部门和外部专家两个标记也曾漏判，因为它们只出现在 Item 8.01 申报中（已在 flags_manual_v2 中更正）。"),
        OBS("Share price", "股价",
            "The fall came during the outage: −6.9% on the 8.01 filing and −22.9% over the three weeks to the Item 1.05 8-K. After it, each update was followed by a rise: +6.0%, +12.3% and +18.5%.",
            "跌幅出现在停运期间：8.01 申报当天 −6.9%，到 Item 1.05 8-K 前三周累计 −22.9%。此后每次更新后都上涨：+6.0%、+12.3% 和 +18.5%。"),
    ],
)


def patch_unfi(d):
    rail_rows(d, [NO_LETTERS, [B("First 8-K (Item 8.01)", "首份 8-K（Item 8.01）"), B("9 Jun 2025, before the open", "2025年6月9日 开盘前")]])
    for g in d["rail"]:
        if g["h"]["en"] == "Incident":
            for row in g["rows"]:
                if isinstance(row[0], dict) and row[0]["en"] == "First 8-K":
                    row[0] = B("First Item 1.05 8-K", "首份 Item 1.05 8-K")
                if isinstance(row[0], dict) and row[0]["en"] == "Days to 8-K":
                    row[0] = B("Days to Item 1.05 8-K", "距 Item 1.05 8-K 天数")
    d["materiality"] = [
        {"from": "2025-06-09", "to": "2025-06-26", "text": B("No statement (Item 8.01)", "无表述（Item 8.01）")},
        {"from": "2025-06-26", "to": "2025-10-01", "text": B("Reasonably likely material to fiscal Q4 2025", "很可能对 2025 财年 Q4 重大"), "tone": "material"},
        {"from": "2025-10-01", "to": "2026-09-14", "text": B("10-K: Q4 results negatively impacted", "10-K：四季度业绩受负面影响"), "tone": "material"},
    ]
    m = b1.sec(d, "Materiality wording")
    b1.add_quotes(m, [
        Q("k8_1", "As of the date hereof, the Company does not expect that the incident described above in Item 1.05 will have a material impact on its financial condition or its ability to achieve its previously disclosed longer-term strategic and financial objectives.",
          "截至本报告日，公司预计上述 Item 1.05 所述事件不会对其财务状况或实现此前披露的长期战略和财务目标的能力产生重大影响。", "8-K (Item 1.05) · 26 Jun 2025", "8-K（Item 1.05）· 2025年6月26日"),
    ])


PATCH["UNFI"] = patch_unfi
TIMELINE_FIX["UNFI"] = {}

# ---------------------------------------------------------------- FFIV
DEEP["FFIV"] = dict(
    zoom=["2025-08-01", "2025-11-30"],
    ex={
        "timeline": {
            "title": B("Learned of the access in August, disclosed in October after a DOJ delay; the 10-K six weeks later already made the incident the exception to “no material effect”",
                       "8 月得知入侵，经司法部批准延迟后 10 月披露；六周后的 10-K 已把事件列为“无重大影响”的例外"),
            "src": B("Source: SEC EDGAR, F5 8-K (Item 1.05) of 15 Oct 2025, 10-Q filings for Q1–Q3 fiscal 2026 and 10-K filings for fiscal 2024–2026. No 8-K/A was filed. The left panel zooms into Aug – Nov 2025.",
                     "来源：SEC EDGAR，F5 2025年10月15日 8-K（Item 1.05）、2026 财年一至三季度 10-Q、2024 至 2026 财年 10-K。没有提交 8-K/A。左侧面板放大显示 2025年8月至11月。"),
        },
        "cost": {
            "title": B("Costs of responding to the incident: $17.5, $6.0 and $3.0 million in the first three quarters of fiscal 2026",
                       "事件应对成本：2026 财年前三个季度分别为 1,750 万、600 万和 300 万美元"),
            "src": B("Source: F5 10-Q filings for the quarters ended December 2025, March 2026 and June 2026, $ millions; the basis differs by company, as each discloses it. One basis: “costs in response to the Cyber Incident”, three-month figures as disclosed. The fourth quarter is not shown because the 10-K reports only the full-year total ($28.0 million).",
                     "来源：F5 截至 2025 年 12 月、2026 年 3 月和 6 月季度的 10-Q，单位百万美元；口径因公司披露而异。单一口径：“应对网络事件的成本”，按披露的单季数字。第四季度不单列，因为 10-K 只披露全年合计（2,800 万美元）。"),
        },
        "matrix": {
            "title": B("From fiscal 2025 Item 1C carves the incident out of its “no material effect” statement, yet the rule-coded “prior incident” row stays off",
                       "从 2025 财年起 Item 1C 把事件排除在“无重大影响”表述之外，但规则编码的“提及过往事件”一行仍为否"),
            "src": B("Source: Item 1C of the 10-K for fiscal 2024 (filed before the incident), 2025 and 2026. Rows are rule-coded by this project’s pipeline; the incident sentences were read by hand (see the text).",
                     "来源：2024 财年（事发前提交）、2025、2026 财年 10-K 的 Item 1C。各行由本项目的规则编码得出；涉及事件的句子为人工阅读原文（见正文）。"),
        },
    },
    cost={
        "label": B("Response costs", "应对成本"),
        "series": [{"k": "resp", "label": B("Response costs", "应对成本"), "color": "primary"}],
        "bars": [
            {"label": B("Q1 FY26", "2026 财年 Q1"), "src": "q260205", "vals": {"resp": 17.5}},
            {"label": B("Q2 FY26", "2026 财年 Q2"), "src": "q260505", "vals": {"resp": 6.0}},
            {"label": B("Q3 FY26", "2026 财年 Q3"), "src": "q260806", "vals": {"resp": 3.0}},
        ],
        "note": B("Fiscal 2026, per the 10-K: response costs <strong>$28.0 million</strong>; insurance recoveries <strong>$10.0 million</strong> ($5.3 million of them in Q3). The larger effect F5 itself named was on demand: fiscal 2026 revenue growth guided to 0–4%. <a data-src='k261117'>10-K FY2026 ↗</a> <a data-src='e_q4'>Q4 FY25 release ↗</a>",
                  "2026 财年（据 10-K）：应对成本 <strong>2,800 万美元</strong>；保险赔款 <strong>1,000 万美元</strong>（三季度 530 万美元）。F5 自己提到的更大影响在需求上：2026 财年营收增长指引为 0–4%。<a data-src='k261117'>2026 财年 10-K ↗</a> <a data-src='e_q4'>2025 财年四季度新闻稿 ↗</a>"),
    },
    outcome_ex="cost",
    mat_first=Q("k8_1", "As of the date of this disclosure, this incident has not had a material impact on the Company’s operations, and the Company is evaluating the impact this incident may reasonably have on its financial condition or results of operations.",
                "截至本披露日，该事件未对公司运营产生重大影响，公司正在评估该事件可能对其财务状况或经营成果产生的影响。", "8-K (Item 1.05) · 15 Oct 2025", "8-K（Item 1.05）· 2025年10月15日"),
    outcome_quotes=[
        Q("q260205", "The Company incurred $ 17.5 million of costs in response to the Cyber Incident for the three months ended December 31, 2025.",
          "截至 2025年12月31日 的三个月内，公司因应对网络事件发生成本 1,750 万美元。", "10-Q Q1 FY2026 · notes", "10-Q 2026 财年 Q1 · 附注"),
        Q("k261117", "The Company received $ 10.0 million in insurance recoveries for claims related to the Cyber Incident for the year ended September 30, 2026.",
          "截至 2026年9月30日 的年度，公司就网络事件相关索赔获得保险赔款 1,000 万美元。", "10-K FY2026 · notes", "10-K 2026 财年 · 附注"),
    ],
    i1c_ps=[B(
        "The fiscal 2024 Item 1C was filed in November 2024, before the incident, with a CISO leading security. Read by hand, the fiscal 2025 Item 1C, filed on 25 November 2025, already says that “other than with respect to the Cyber Incident” no cyber risk has materially affected F5, and points to the MD&amp;A for details; the fiscal 2026 version keeps that carve-out. The rule-coded “prior incident” row is off in both later years although the incident is named.",
        "2024 财年 Item 1C 于 2024 年 11 月、事发前提交，由 CISO 负责安全。人工阅读原文：2025年11月25日 提交的 2025 财年 Item 1C 已经写明“除网络事件外”没有网络风险对 F5 产生重大影响，并指向 MD&amp;A 中的详情；2026 财年版本保留了这一例外。规则编码的“提及过往事件”一行在之后两年都为否，但事件已被点名。")],
    i1c_quotes=[
        Q("k251125", "As of the date of this report, other than with respect to the Cyber Incident, we do not believe that any risks from cybersecurity threats, including as a result of any previous cybersecurity incidents, have materially affected or are reasonably likely to materially affect our Company, including our business strategy, results of operations or financial condition.",
          "截至本报告日，除网络事件外，我们认为网络安全威胁带来的风险（包括以往网络安全事件造成的风险）没有、也不太可能对公司（包括业务战略、经营成果或财务状况）产生重大影响。", "10-K FY2025 · Item 1C", "10-K 2025 财年 · Item 1C"),
    ],
    obs=[
        OBS("Timing", "节奏",
            "67 days from learning of the access to the 8-K, the longest gap in this batch, because the Justice Department approved a delay under Item 1.05(c) on 12 September. CISA’s emergency directive came out the same morning as the 8-K. No 8-K/A followed.",
            "从得知入侵到 8-K 相隔 67 天，是本批最长的，因为司法部于 9月12日 依据 Item 1.05(c) 批准了延迟。CISA 的紧急指令与 8-K 同一天上午发布。此后没有 8-K/A。"),
        OBS("Wording", "措辞",
            "Operations not materially affected; the financial question left open in the 8-K and never closed in another 8-K. The 10-K six weeks later carved the incident out of its “no material effect” statement, which implies more than “not material” without using the word.",
            "运营未受重大影响；财务问题在 8-K 中悬而未决，也没有在后续 8-K 中给出结论。六周后的 10-K 把事件排除在“无重大影响”表述之外，意思比“不重大”更重，但没有直接用“重大”一词。"),
        OBS("Cost channel", "成本渠道",
            "Booked costs were modest ($28.0 million for fiscal 2026, $10.0 million back from insurance); the larger channel was demand, which F5 itself cited when it guided fiscal 2026 growth to 0–4%.",
            "入账成本不大（2026 财年 2,800 万美元，保险赔回 1,000 万美元）；更大的渠道是需求，F5 在把 2026 财年增长指引定为 0–4% 时自己提到了这一点。"),
        OBS("Item 1C", "Item 1C",
            "The carve-out appears in the fiscal 2025 Item 1C, not only in fiscal 2026 as an earlier version of this page said; the rule-coded “prior incident” row misses it in both years.",
            "例外表述在 2025 财年 Item 1C 中就已出现，而不是本页旧版所说的 2026 财年才出现；规则编码的“提及过往事件”一行两年都漏判。"),
        OBS("Share price", "股价",
            "−3.6% on the filing day and −10.7% the next, while the technology ETF rose; then −7.9% after a guidance cut the company tied to the incident. This is the one case in the batch where the company’s own words link a later fall to the incident.",
            "申报当天 −3.6%，次日 −10.7%，同期科技 ETF 上涨；之后公司把指引下调与事件挂钩，股价再跌 7.9%。这是本批中唯一由公司自己的表述把后续跌幅与事件联系起来的案例。"),
    ],
)
TIMELINE_FIX["FFIV"] = {
    ("2025-11-25", "k251125"): B("10-K: Item 1C makes the incident the exception to “no material effect”", "10-K：Item 1C 把事件列为“无重大影响”的例外"),
    ("2026-02-05", "q260205"): B("10-Q (Q1 FY2026): $17.5 million of response costs", "10-Q（2026 财年 Q1）：应对成本 1,750 万美元"),
    ("2026-05-05", "q260505"): B("10-Q (Q2 FY2026): $6.0 million of response costs", "10-Q（2026 财年 Q2）：应对成本 600 万美元"),
    ("2026-08-06", "q260806"): B("10-Q (Q3 FY2026): $3.0 million of costs; $5.3 million of insurance recoveries", "10-Q（2026 财年 Q3）：成本 300 万美元；保险赔款 530 万美元"),
}


def patch_ffiv(d):
    rail_rows(d, [NO_LETTERS])
    for s in d["story"]:
        if s["k"]["en"] == "Materiality wording":
            for p in s["ps"]:
                p["en"] = p["en"].replace("A year later, the Item 1C of the 10-K for fiscal 2026 made the incident the one exception",
                                          "Six weeks later, the Item 1C of the 10-K for fiscal 2025 already made the incident the one exception")
                p["zh"] = p["zh"].replace("一年后，2026 财年 10-K 的 Item 1C 在", "六周后，2025 财年 10-K 的 Item 1C 就已在")
    d["materiality"] = [
        {"from": "2025-10-15", "to": "2025-11-25", "text": B("Operations not materially affected; financial impact under evaluation", "运营未受重大影响；财务影响评估中")},
        {"from": "2025-11-25", "to": "2026-11-17", "text": B("10-K: the exception to “no material effect”", "10-K：“无重大影响”的例外")},
    ]
    for t in d["timeline"]:
        lab = t.get("label")
        if isinstance(lab, dict):
            for a, b in (("10-Q Q4 2025", "10-Q Q1 FY2026"), ("10-Q Q1 2026", "10-Q Q2 FY2026"), ("10-Q Q2 2026", "10-Q Q3 FY2026")):
                if lab["en"] == a:
                    lab["en"] = b
            for a, b in (("10-Q 2025 年 Q4", "10-Q 2026 财年 Q1"), ("10-Q 2026 年 Q1", "10-Q 2026 财年 Q2"), ("10-Q 2026 年 Q2", "10-Q 2026 财年 Q3")):
                if lab["zh"] == a:
                    lab["zh"] = b


PATCH["FFIV"] = patch_ffiv

# ---------------------------------------------------------------- CPNG
DEEP["CPNG"] = dict(
    zoom=["2025-11-17", "2026-01-15"],
    ex={
        "timeline": {
            "title": B("Customers were told in late November, the 8-K came on 16 December and the 8-K/A two weeks later; no filing ever gave a materiality conclusion",
                       "11 月底通知客户，12月16日 提交 8-K，两周后提交 8-K/A；没有任何申报给出重大性结论"),
            "src": B("Source: SEC EDGAR, Coupang 8-K (Item 1.05) of 16 Dec 2025, 8-K/A (Items 1.05, 7.01) of 29 Dec 2025, 10-K filings for fiscal 2024–2025 and 10-Q filings for 2026. The 8-K/A of 14 May 2026 amends an Item 5.02 filing and is not about the incident. The left panel zooms into mid-Nov 2025 – mid-Jan 2026.",
                     "来源：SEC EDGAR，Coupang 2025年12月16日 8-K（Item 1.05）、2025年12月29日 8-K/A（Item 1.05、7.01）、2024 至 2025 财年 10-K 及 2026 年 10-Q。2026年5月14日 的 8-K/A 修订的是 Item 5.02 申报，与事件无关。左侧面板放大显示 2025年11月中旬至2026年1月中旬。"),
        },
        "matrix": {
            "title": B("Item 1C for 2025 describes the incident at length, yet the rule-coded “prior incident” row stays off",
                       "2025 年 Item 1C 详细描述了事件，但规则编码的“提及过往事件”一行仍为否"),
            "src": B("Source: Item 1C of the 10-K for fiscal 2024 (filed before the incident) and 2025. Rows are rule-coded by this project’s pipeline; the incident sentences were read by hand (see the text).",
                     "来源：2024 财年（事发前提交）和 2025 财年 10-K 的 Item 1C。各行由本项目的规则编码得出；涉及事件的句子为人工阅读原文（见正文）。"),
        },
    },
    mat_first=Q("k8_1", "While one or more Korean regulators will potentially impose financial penalties, at this time we cannot reasonably estimate any amount of losses or range of losses that may result from such penalties.",
                "虽然一个或多个韩国监管机构可能处以罚款，但目前我们无法合理估计这些罚款可能造成的损失金额或损失范围。", "8-K (Item 1.05) · 16 Dec 2025", "8-K（Item 1.05）· 2025年12月16日"),
    outcome_add=[B(
        "The filings give no incident cost on one basis over two or more periods: the vouchers (about $1.2 billion) reduce revenue as they are redeemed, and the 10-Q filings describe their effect without a quarterly dollar figure, so there is no cost chart.",
        "申报中没有同一口径、两期以上的事件成本：代金券（约 12 亿美元）在使用时冲减收入，10-Q 只描述其影响而没有按季度给出金额，因此本页没有成本图。")],
    outcome_quotes=[
        Q("k260226", "The Customer Compensation Program may reduce net revenues growth and profitability primarily in the first quarter of 2026.",
          "客户补偿计划可能主要在 2026 年第一季度降低净收入增长和盈利能力。", "10-K FY2025 · MD&amp;A", "10-K 2025 财年 · MD&amp;A"),
        Q("q261103", "On June 10, 2026, the PIPC announced an administrative fine for Coupang Corp. of approximately $ 278 million, related to the Incident and directed Coupang Corp. to implement certain corrective measures relating to the Incident.",
          "2026年6月10日，个人信息保护委员会宣布就事件对 Coupang Corp. 处以约 2.78 亿美元的行政罚款，并要求其采取与事件相关的整改措施。", "10-Q Q3 2026 · notes", "10-Q 2026 年 Q3 · 附注"),
    ],
    i1c_ps=[B(
        "The fiscal 2024 Item 1C was filed in February 2025, before the incident, with a CISO leading security. Read by hand, the fiscal 2025 Item 1C, filed on 26 February 2026, describes the incident: a former employee, about 33 million accounts, data retained from a subset, and Korean investigations. It no longer carries the sentence that no cyber risk has materially affected the company. The rule-coded “prior incident” row is off although the incident is named.",
        "2024 财年 Item 1C 于 2025 年 2 月、事发前提交，由 CISO 负责安全。人工阅读原文：2026年2月26日 提交的 2025 财年 Item 1C 描述了事件：前员工、约 3,300 万个账户、部分账户数据被保留、韩国调查。它不再包含“网络风险未对公司产生重大影响”一句。规则编码的“提及过往事件”一行为否，但事件已被点名。")],
    i1c_quotes=[
        Q("k260226", "Notwithstanding the measures we have put in place, on November 18, 2025, Coupang Corp. became aware of a data incident involving unauthorized access to customer accounts by a former employee (the “Incident”).",
          "尽管我们已采取了各项措施，Coupang Corp. 仍于 2025年11月18日 发现一起前员工未经授权访问客户账户的数据事件（“事件”）。", "10-K FY2025 · Item 1C", "10-K 2025 财年 · Item 1C"),
    ],
    obs=[
        OBS("Timing", "节奏",
            "Aware on 18 November; customers were notified at the end of November; the 8-K came 28 days after awareness, after the close and after Korean investigations and the subsidiary chief executive’s resignation. An 8-K/A amending Item 1.05 followed 13 days later.",
            "11月18日 发现；11 月底通知客户；8-K 在发现后 28 天、收盘后提交，此时韩国调查已开始，子公司首席执行官已辞职。13 天后提交修订 Item 1.05 的 8-K/A。"),
        OBS("Wording", "措辞",
            "Operations not materially disrupted; penalties not estimable; “potentially material financial losses” named as a risk. The 8-K/A added the $1.2 billion voucher programme but no materiality statement, and no later 8-K gave one.",
            "运营未受重大干扰；罚款无法估计；把“可能重大的财务损失”列为风险。8-K/A 增加了 12 亿美元代金券计划，但没有重大性表述，之后也没有 8-K 给出结论。"),
        OBS("Cost channel", "成本渠道",
            "Revenue, not expense: vouchers reduce revenue as redeemed, and the 10-Q filings tie slower customer growth to the incident. A fine of about $278 million came on 10 June 2026.",
            "渠道是收入而非费用：代金券在使用时冲减收入，10-Q 把客户增长放缓归因于事件。2026年6月10日 被罚款约 2.78 亿美元。"),
        OBS("Item 1C", "Item 1C",
            "The fiscal 2025 Item 1C names and describes the incident and drops the “no material effect” sentence; the rule-coded “prior incident” row misses it. The only SEC letters in the period (June–July 2025) were about the fiscal 2024 10-K, before the incident.",
            "2025 财年 Item 1C 点名并描述了事件，并删去“无重大影响”一句；规则编码的“提及过往事件”一行漏判。期间仅有的 SEC 函件（2025 年 6 至 7 月）涉及 2024 财年 10-K，早于事件。"),
        OBS("Share price", "股价",
            "The market learned of the leak in Korea first: −5.4% on 1 December and −17.6% before the 8-K, against +3.1% for the sector ETF. The SEC filings moved the price by 2.0% and 1.4%.",
            "市场先从韩国得知泄露：12月1日 −5.4%，8-K 前累计 −17.6%，行业 ETF 同期 +3.1%。两份 SEC 申报后的变动分别为 2.0% 和 1.4%。"),
    ],
)
TIMELINE_FIX["CPNG"] = {
    ("2026-02-26", "k260226"): B("10-K: Item 1C describes the incident; vouchers may weigh on Q1 2026", "10-K：Item 1C 描述事件；代金券可能拖累 2026 年一季度"),
}


def patch_cpng(d):
    rail_rows(d, [
        [B("SEC letters on the incident", "SEC 就事件来函"), B("None public on EDGAR (checked 9 Dec 2026); the Jun–Jul 2025 letters concerned the fiscal 2024 10-K", "EDGAR 上没有公开函件（2026年12月9日 查询）；2025 年 6 至 7 月的函件涉及 2024 财年 10-K")],
        [B("Customers notified", "通知客户"), B("End of Nov 2025, before the 8-K", "2025 年 11 月底，早于 8-K")],
        [B("Other 8-K/A", "其他 8-K/A"), B("14 May 2026, Item 5.02 only (not the incident)", "2026年5月14日，仅 Item 5.02（与事件无关）")],
    ])
    d["materiality"] = [
        {"from": "2025-12-16", "to": "2025-12-29", "text": B("No conclusion; possible material losses flagged", "无结论；提示可能的重大损失")},
        {"from": "2025-12-29", "to": "2026-02-26", "text": B("No statement", "无表述")},
        {"from": "2026-02-26", "to": "2026-11-03", "text": B("10-K: XBRL material-effect flag set", "10-K：XBRL 重大影响标记为真"), "tone": "material"},
    ]
    m = b1.sec(d, "Materiality wording")
    b1.add_quotes(m, [
        Q("k8_2", "Further, the investigation to date indicates that while approximately 33 million accounts were accessed, the perpetrator only saved limited data from approximately 3,000 customer accounts, and such customer data has been deleted without having been shared with a third party.",
          "此外，迄今为止的调查表明，虽然约 3,300 万个账户被访问，但行为人只保存了约 3,000 个客户账户的有限数据，且这些数据已被删除，未与第三方共享。", "8-K/A (Item 1.05) · 29 Dec 2025", "8-K/A（Item 1.05）· 2025年12月29日"),
    ])


PATCH["CPNG"] = patch_cpng

# register with the batch-2 builder (its build() reads these dicts), so b2.build() works for batch-3 cases too
b2.DEEP.update(DEEP)
b2.TIMELINE_FIX.update(TIMELINE_FIX)
b2.PATCH.update(PATCH)


if __name__ == "__main__":
    for cid in sys.argv[1:] or list(DEEP):
        b2.build(cid)
