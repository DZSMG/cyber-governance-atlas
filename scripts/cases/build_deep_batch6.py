"""python -I scripts/cases/build_deep_batch6.py [ID ...]

Deep modules for batch 6 (AHCO, AMGN, ASTH). Same template and builder as build_deep_batch5.py
(DESIGN.md §7B.9-10): this file only holds the per-case content. Run after scripts/cases/merge_price.py; idempotent.
Quotes are checked verbatim by scripts/cases/verify_quotes.py and tests/test_deep_batch2.py (its BATCH2 list covers
batch 6 too). Disputed codes and flags get notes from flag_notes.py (user decision 2026-12-09); values are unchanged.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import build_deep_batch1 as b1  # noqa: E402
import build_deep_batch2 as b2  # noqa: E402
import build_deep_batch3 as b3  # noqa: E402
import build_deep_batch5 as b5  # noqa: E402
import flag_notes  # noqa: E402

B, Q, OBS = b1.B, b1.Q, b1.OBS
NO_LETTERS = b3.NO_LETTERS
rail_add_rows = b5.rail_add_rows
DEEP, TIMELINE_FIX, PATCH = {}, {}, {}


def replace_in(d, section, pairs):
    s = b1.sec(d, section)
    for p in s["ps"]:
        for a, b in pairs:
            for lang in ("en", "zh"):
                if a[lang] in p[lang]:
                    p[lang] = p[lang].replace(a[lang], b[lang])


# ---------------------------------------------------------------- AHCO
DEEP["AHCO"] = dict(
    zoom=["2026-06-01", "2026-08-14"],
    ex={
        "timeline": {
            "title": B("A threat actor’s message on 15 June, a materiality decision on 27 June and an 8-K on 2 July; the next 10-Q added that the financial impact was not reasonably likely to be material",
                       "6月15日 收到攻击者信息，6月27日 认定重大，7月2日 提交 8-K；下一份 10-Q 补充称财务影响不太可能重大"),
            "src": B("Source: SEC EDGAR, AdaptHealth 8-K (Item 1.05) of 2 Jul 2026, 10-Q filings for Q2 and Q3 2026 and 10-K filings for 2023–2025. No 8-K/A was filed. The left panel zooms into Jun – mid-Aug 2026. The price window is incomplete (about 110 trading days after the 8-K).",
                     "来源：SEC EDGAR，AdaptHealth 2026年7月2日 8-K（Item 1.05）、2026 年二、三季度 10-Q、2023 至 2025 年 10-K。没有提交 8-K/A。左侧面板放大显示 2026年6月至8月中旬。股价窗口未满（8-K 后约 110 个交易日）。"),
        },
        "matrix": {
            "title": B("Every Item 1C so far predates the incident: a CTO, CIO and CISO jointly lead the programme and update the Audit Committee",
                       "目前所有 Item 1C 都早于事件：CTO、CIO 和 CISO 共同负责安全项目，并向审计委员会汇报"),
            "src": B("Source: Item 1C of the 10-K for 2023, 2024 and 2025 (the last filed on 24 Feb 2026, four months before the incident). Rows are rule-coded by this project’s pipeline. The first annual report after the incident is due in early 2027.",
                     "来源：2023、2024、2025 年 10-K 的 Item 1C（最后一份于 2026年2月24日 提交，比事件早四个月）。各行由本项目的规则编码得出。事件后的第一份年报预计在 2027 年初提交。"),
        },
    },
    outcome_ex="timeline",
    outcome_add=[B(
        "No filing gives a cost for the incident, so there is no cost chart. The two 10-Q filings since the 8-K repeat its facts with two changes: they describe the compromised session as “a single Company user session”, where the 8-K had said it was associated with a third-party contractor, and they add that the incident is not reasonably likely to have a material impact on financial condition or results. The second-quarter results release, which cut the full-year outlook, does not mention the incident. <a data-src='q260804'></a> <a data-src='q261103'></a> <a data-src='e_q2'></a>",
        "没有任何申报给出事件成本，因此不做成本图。8-K 之后的两份 10-Q 重复了事实，但有两处变化：把被入侵的会话写成“公司的单个用户会话”，而 8-K 说的是与一家第三方承包商有关的会话；并补充称事件不太可能对财务状况或经营成果产生重大影响。下调全年展望的二季度业绩新闻稿没有提到事件。<a data-src='q260804'></a> <a data-src='q261103'></a> <a data-src='e_q2'></a>")],
    outcome_quotes=[
        Q("q260804", "The incident was the result of a successful social engineering attack that compromised a single Company user session.",
          "该事件源于一次成功的社会工程攻击，攻击危及了公司的单个用户会话。", "10-Q Q2 2026 · Note", "10-Q 2026 年 Q2 · 附注"),
        Q("q260804", "…but currently believes the incident is not reasonably likely to have a material impact on its financial condition or results of operations.",
          "……但目前认为该事件不太可能对其财务状况或经营成果产生重大影响。", "10-Q Q2 2026 · Note", "10-Q 2026 年 Q2 · 附注"),
    ],
    i1c_ps=[B(
        "The 2025 Item 1C, filed on 24 February 2026, has the Chief Technology Officer, Chief Information Officer and CISO lead the programme together and give periodic updates to the Audit Committee, which reviews a “cybersecurity materiality matrix” used to decide on timely disclosure. It says no previous incident has materially affected the company. The first annual report after the incident is not yet filed.",
        "2026年2月24日 提交的 2025 年 Item 1C 由首席技术官、首席信息官和 CISO 共同负责安全项目，并定期向审计委员会汇报；审计委员会还审阅用于决定及时披露的“网络安全重大性矩阵”。它称以往事件都没有对公司产生重大影响。事件后的第一份年报尚未提交。")],
    i1c_quotes=[
        Q("k260224", "During the period covered by this report, AdaptHealth has not identified any previous cybersecurity incidents that have materially affected or are reasonably likely to materially affect AdaptHealth, including its business strategy, results of operations or financial condition.",
          "在本报告所涵盖的期间内，AdaptHealth 没有发现任何以往的网络安全事件对公司（包括业务战略、经营成果或财务状况）产生重大影响或合理可能产生重大影响。", "10-K 2025 · Item 1C", "10-K 2025 年 · Item 1C"),
    ],
    obs=[
        OBS("Timing", "节奏",
            "A threat actor’s message on 15 June 2026, a materiality decision on Saturday 27 June and the 8-K five days later, after the close on 2 July, the eve of a market holiday. No amendment followed.",
            "2026年6月15日 收到攻击者信息，6月27日（周六）认定重大，五天后、7月2日 收盘后提交 8-K，次日休市。之后没有修订。"),
        OBS("Wording", "措辞",
            "Material “due to the nature and potential volume of the data”, with operations unaffected and the financial impact not yet known; the next 10-Q added that it was not reasonably likely to be material to results. The automatic code reads “not material”; see the note beside the code.",
            "因“数据的性质和可能的数量”认定重大，运营未受影响，财务影响尚不清楚；下一份 10-Q 补充称不太可能对经营成果产生重大影响。自动编码为“不重大”；见编码旁的附注。"),
        OBS("Flags", "标记",
            "Data taken matches the 8-K. Third party is off, although the 8-K says the compromised session was associated with a third-party contractor; the 10-Q calls it a Company user session. The flag value is kept; see the note beside the flags.",
            "数据被窃取与 8-K 一致。涉及第三方为否，但 8-K 称被入侵的会话与一家第三方承包商有关；10-Q 则称其为公司的用户会话。标记取值保留，见标记旁的附注。"),
        OBS("Share price", "股价",
            "AHCO fell 4.6% in the first session after the 8-K; the −38.0% on 4 August came with a guidance cut that gives other reasons. The window ends about 110 trading days after the 8-K, short of 120.",
            "8-K 后第一个交易日 AHCO 下跌 4.6%；8月4日 的 −38.0% 伴随下调指引，给出的是其他原因。窗口截至 8-K 后约 110 个交易日，不足 120 个。"),
    ],
)


def patch_ahco(d):
    rail_add_rows(d, [NO_LETTERS])
    d["materiality"] = [
        {"from": "2026-07-02", "to": "2026-08-04", "text": B("Material (data); operations not materially affected", "重大（数据）；运营未受重大影响"), "tone": "material"},
        {"from": "2026-08-04", "to": "2026-11-03", "text": B("Material (data); financial impact not reasonably likely to be material (10-Q)", "重大（数据）；财务影响不太可能重大（10-Q）"), "tone": "material"},
    ]
    replace_in(d, "Materiality wording", [
        (B("“not material”; the text says “material”, so that code needs review.", "但原文写的是“重大”，该编码需要复核。"),
         B("“not material”, but the text says “material” (see the note beside the code).", "但原文写的是“重大”；见编码旁的附注。")),
    ])


PATCH["AHCO"] = patch_ahco
TIMELINE_FIX["AHCO"] = {
    ("2026-08-04", "q260804"): B("10-Q: facts repeated; a “single Company user session”; financial impact not reasonably likely to be material",
                                 "10-Q：重复事实；“公司的单个用户会话”；财务影响不太可能重大"),
    ("2026-11-03", "q261103"): B("10-Q repeats the Q2 wording", "10-Q 重复二季度的表述"),
}

# ---------------------------------------------------------------- AMGN
AM = "https://www.sec.gov/Archives/edgar/data/318154/"
DEEP["AMGN"] = dict(
    zoom=["2026-07-06", "2026-08-21"],
    src_add={"q261104": AM + "000031815426000155/amgn-20260930.htm"},
    sources_add=[("q261104", B("10-Q Q3 2026 · 4 Nov 2026", "10-Q 2026 年 Q3 · 2026年11月4日"))],
    timeline_add=[{"d": "2026-11-04", "lane": 1, "src": "q261104", "label": "10-Q Q3 2026", "short": "10-Q",
                   "desc": B("10-Q for Q3 2026 does not mention the incident", "2026 年三季度 10-Q 没有提到事件"), "mat": None}],
    ex={
        "timeline": {
            "title": B("Declared material on 29 July because of the volume and sensitivity of the files, filed two days later; no material financial effect expected, and no later filing adds facts",
                       "7月29日 因文件数量和敏感性认定重大，两天后申报；预计无重大财务影响，之后的申报没有补充事实"),
            "src": B("Source: SEC EDGAR, Amgen 8-K (Item 1.05) of 31 Jul 2026, 10-Q filings for Q2 and Q3 2026 and 10-K filings for 2023–2025. No 8-K/A was filed. The left panel zooms into Jul – mid-Aug 2026. The price window is incomplete (about 90 trading days after the 8-K).",
                     "来源：SEC EDGAR，Amgen 2026年7月31日 8-K（Item 1.05）、2026 年二、三季度 10-Q、2023 至 2025 年 10-K。没有提交 8-K/A。左侧面板放大显示 2026年7月至8月中旬。股价窗口未满（8-K 后约 90 个交易日）。"),
        },
        "matrix": {
            "title": B("Every Item 1C so far predates the incident: a board compliance committee, not the Audit Committee, has primary oversight",
                       "目前所有 Item 1C 都早于事件：主要监督由董事会的合规委员会而不是审计委员会负责"),
            "src": B("Source: Item 1C of the 10-K for 2023, 2024 and 2025 (the last filed on 13 Feb 2026, five months before the incident). Rows are rule-coded by this project’s pipeline. The first annual report after the incident is due in early 2027.",
                     "来源：2023、2024、2025 年 10-K 的 Item 1C（最后一份于 2026年2月13日 提交，比事件早五个月）。各行由本项目的规则编码得出。事件后的第一份年报预计在 2027 年初提交。"),
        },
    },
    outcome_ex="timeline",
    outcome_add=[B(
        "No filing gives a cost for the incident, so there is no cost chart. The 10-Q for the second quarter mentions the incident only in a risk factor on cloud security, as a case in which credentials, keys or tokens were compromised without a breach of the corporate network. The 10-Q for the third quarter and both results releases do not mention it. <a data-src='q260805'></a> <a data-src='q261104'></a>",
        "没有任何申报给出事件成本，因此不做成本图。二季度 10-Q 只在云安全风险因素中提到事件，把它作为凭证、密钥或令牌被盗用而公司网络未被入侵的例子。三季度 10-Q 和两份业绩新闻稿都没有提到事件。<a data-src='q260805'></a> <a data-src='q261104'></a>")],
    outcome_quotes=[
        Q("q260805", "As our use of cloud-hosted environments and services has increased, we and others have experienced incidents in which threat actors accessed, copied or exfiltrated data stored in such environments by compromising credentials, access keys, tokens, accounts, configurations or permissions, including cases that did not involve a prior compromise of the corporate network or other on-premises systems, such as the cybersecurity incident we disclosed under Item 1.05 of our Current Report on Form 8-K filed on July 31, 2026.",
          "随着我们越来越多地使用云托管环境和服务，我们和其他公司都经历过这样的事件：攻击者通过盗用凭证、访问密钥、令牌、账户、配置或权限，访问、复制或窃取存储在这些环境中的数据，其中包括没有先入侵公司网络或其他本地系统的情况，例如我们在 2026年7月31日 提交的 8-K 中按 Item 1.05 披露的网络安全事件。", "10-Q Q2 2026 · Item 1A", "10-Q 2026 年 Q2 · Item 1A"),
        Q("k8_1", "To date, the Company has not identified any impact to its products, manufacturing operations, or financial reporting systems, or to the Company's ability to meet patient needs.",
          "迄今为止，公司没有发现事件对其产品、生产运营、财务报告系统或满足患者需求的能力产生任何影响。", "8-K (Item 1.05) · 31 Jul 2026", "8-K（Item 1.05）· 2026年7月31日"),
    ],
    i1c_ps=[B(
        "The 2025 Item 1C, filed on 13 February 2026, gives primary oversight to the board’s Corporate Responsibility and Compliance Committee, which hears from the Chief Information Officer and the CISO; the Audit Committee receives copies of those materials. It says no known threat, including prior incidents, has materially affected the company. The first annual report after the incident is not yet filed.",
        "2026年2月13日 提交的 2025 年 Item 1C 把主要监督职责交给董事会的企业责任与合规委员会，由首席信息官和 CISO 向其汇报；审计委员会收到相关材料的副本。它称没有已知威胁（包括以往事件）对公司产生重大影响。事件后的第一份年报尚未提交。")],
    i1c_quotes=[
        Q("k260213", "…we have not identified risk from known cybersecurity threats, including as a result of any prior cybersecurity incidents, that have materially affected or are reasonably likely to materially affect us, including our operations, business strategy, results of operations or financial condition.",
          "……我们没有发现已知网络安全威胁（包括以往网络安全事件造成的威胁）带来的风险对我们（包括运营、业务战略、经营成果或财务状况）产生重大影响或合理可能产生重大影响。", "10-K 2025 · Item 1C", "10-K 2025 年 · Item 1C"),
    ],
    obs=[
        OBS("Timing", "节奏",
            "Activity identified in July 2026 (no exact date given), declared material on 29 July and reported after the close on Friday 31 July. No amendment followed.",
            "2026年7月 发现异常活动（未给出具体日期），7月29日 认定重大，7月31日（周五）收盘后申报。之后没有修订。"),
        OBS("Wording", "措辞",
            "Material because of the volume and possible sensitivity of the files, while not reasonably likely to be material to finances. The automatic code reads “not yet determined”; see the note beside the code.",
            "因文件数量和可能的敏感性认定重大，同时不太可能对财务产生重大影响。自动编码为“尚未确定”；见编码旁的附注。"),
        OBS("Flags", "标记",
            "Data taken matches the 8-K. Third party is off, although the data were in cloud environments hosted by third-party providers. The flag value is kept; see the note beside the flags.",
            "数据被窃取与 8-K 一致。涉及第三方为否，但数据存放在第三方服务商托管的云环境中。标记取值保留，见标记旁的附注。"),
        OBS("Share price", "股价",
            "AMGN fell 1.6% after the filing and gained 26.4% over the rest of the window; the largest move (−10.1% on 8 September) came on a day with no filing. The window ends about 90 trading days after the 8-K.",
            "申报后 AMGN 下跌 1.6%，之后整个窗口上涨 26.4%；最大的波动（9月8日 −10.1%）当天没有申报。窗口截至 8-K 后约 90 个交易日。"),
    ],
)


def patch_amgn(d):
    rail_add_rows(d, [NO_LETTERS])
    replace_in(d, "Materiality wording", [
        (B("“not yet determined”; the text reads as “material”, so that code needs review.", "但原文应读作“重大”，该编码需要复核。"),
         B("“not yet determined”, but the text reads as “material” (see the note beside the code).", "但原文应读作“重大”；见编码旁的附注。")),
    ])
    replace_in(d, "Outcome", [
        (B("the third-quarter 10-Q did not add new facts.", "三季度 10-Q 没有新增事实。"),
         B("the third-quarter 10-Q does not mention it.", "三季度 10-Q 没有提到事件。")),
    ])


PATCH["AMGN"] = patch_amgn
TIMELINE_FIX["AMGN"] = {}

# ---------------------------------------------------------------- ASTH
DEEP["ASTH"] = dict(
    zoom=["2026-09-08", "2026-11-13"],
    ex={
        "timeline": {
            "title": B("Material as of 22 September because of the data, filed before the open the next day; the next 10-Q reported several class actions and no loss provision",
                       "9月22日 因数据认定重大，次日开盘前申报；下一份 10-Q 披露多起集体诉讼，未计提损失准备"),
            "src": B("Source: SEC EDGAR, Astrana 8-K (Item 1.05) of 23 Sep 2026, 10-Q for Q3 2026 and 10-K filings for 2023–2025. No 8-K/A was filed. The left panel zooms into mid-Sep – mid-Nov 2026. The price window is incomplete (about 53 trading days after the 8-K).",
                     "来源：SEC EDGAR，Astrana 2026年9月23日 8-K（Item 1.05）、2026 年三季度 10-Q、2023 至 2025 年 10-K。没有提交 8-K/A。左侧面板放大显示 2026年9月中旬至11月中旬。股价窗口未满（8-K 后约 53 个交易日）。"),
        },
        "matrix": {
            "title": B("Every Item 1C so far predates the incident: a CISO leads the programme and reports to the Audit Committee",
                       "目前所有 Item 1C 都早于事件：CISO 负责安全项目，并向审计委员会汇报"),
            "src": B("Source: Item 1C of the 10-K for 2023, 2024 and 2025 (the last filed on 12 Mar 2026, six months before the incident). Rows are rule-coded by this project’s pipeline. The first annual report after the incident is due in early 2027.",
                     "来源：2023、2024、2025 年 10-K 的 Item 1C（最后一份于 2026年3月12日 提交，比事件早六个月）。各行由本项目的规则编码得出。事件后的第一份年报预计在 2027 年初提交。"),
        },
    },
    outcome_ex="timeline",
    outcome_add=[B(
        "No filing gives a cost for the incident, so there is no cost chart. The 10-Q says Astrana expects further costs for experts, remediation, litigation and notifications, and that insurance should offset a portion; the third-quarter results release does not mention the incident. <a data-src='q261106'></a> <a data-src='e_q3'></a>",
        "没有任何申报给出事件成本，因此不做成本图。10-Q 称 Astrana 预计还会发生专家、修复、诉讼和通知方面的费用，保险应能抵消一部分；三季度业绩新闻稿没有提到事件。<a data-src='q261106'></a> <a data-src='e_q3'></a>")],
    outcome_quotes=[
        Q("q261106", "Accordingly, the Company has not recorded a provision for any estimated losses in respect of the litigation relating to the Cybersecurity Incident as of September 30, 2026.",
          "因此，截至 2026年9月30日，公司没有就与网络安全事件相关的诉讼计提任何估计损失准备。", "10-Q Q3 2026 · Note 11", "10-Q 2026 年 Q3 · 附注 11"),
        Q("q261106", "We expect to continue to incur costs related to the incident, for ongoing fees to cybersecurity experts and other advisors, as well as additional remediation, litigation, and notification-related expenses and costs.",
          "我们预计将继续发生与事件相关的费用，包括持续支付给网络安全专家和其他顾问的费用，以及额外的修复、诉讼和通知相关费用和成本。", "10-Q Q3 2026 · MD&amp;A", "10-Q 2026 年 Q3 · MD&amp;A"),
    ],
    i1c_ps=[B(
        "The 2025 Item 1C, filed on 12 March 2026, puts a CISO in charge of security and broader IT governance, reporting regularly to the Audit Committee. It notes that Astrana has experienced cyber incidents before, and says none of those it knows of is reasonably likely to materially affect the company. The first annual report after the incident is not yet filed.",
        "2026年3月12日 提交的 2025 年 Item 1C 由 CISO 负责安全和更广泛的 IT 治理，定期向审计委员会汇报。它提到 Astrana 以前经历过网络事件，并称已知的以往事件都不太可能对公司产生重大影响。事件后的第一份年报尚未提交。")],
    i1c_quotes=[
        Q("k260312", "We do not believe that cybersecurity threats resulting from any previous cybersecurity incidents of which we are aware are reasonably likely to materially affect the Company.",
          "我们认为，我们所知的以往网络安全事件带来的网络安全威胁都不太可能对公司产生重大影响。", "10-K 2025 · Item 1C", "10-K 2025 年 · Item 1C"),
    ],
    obs=[
        OBS("Timing", "节奏",
            "The 8-K gives no date for detection; it says Astrana “recently became aware” of the activity, decided on 22 September 2026 that the incident was material and filed before the open the next day. No amendment followed.",
            "8-K 没有给出发现日期，只说 Astrana“最近获悉”异常活动；2026年9月22日 认定重大，次日开盘前申报。之后没有修订。"),
        OBS("Wording", "措辞",
            "Material “due to the potential confidential and sensitive nature of the data”, while the company did not expect a material effect on its finances. The automatic code reads “not yet determined”; see the note beside the code.",
            "因“数据可能具有的机密和敏感性质”认定重大，同时公司预计不会对财务产生重大影响。自动编码为“尚未确定”；见编码旁的附注。"),
        OBS("Litigation", "诉讼",
            "Within six weeks of the 8-K the company had been served with several putative class actions in state and federal courts in California; it recorded no provision at 30 September 2026.",
            "8-K 后六周内，公司已在加州州法院和联邦法院收到多起集体诉讼；截至 2026年9月30日 没有计提准备。"),
        OBS("Share price", "股价",
            "ASTH fell 2.2% on the day of the pre-open 8-K; the larger falls came on 17 September (−9.0%, no filing) and after third-quarter results (−11.6%). The window ends about 53 trading days after the 8-K.",
            "开盘前 8-K 当天 ASTH 下跌 2.2%；更大的跌幅出现在 9月17日（−9.0%，没有申报）和三季度业绩后（−11.6%）。窗口截至 8-K 后约 53 个交易日。"),
    ],
)


def patch_asth(d):
    rail_add_rows(d, [NO_LETTERS])
    replace_in(d, "Materiality wording", [
        (B("“not yet determined”; the text reads as “material”.", "但原文应读作“重大”。"),
         B("“not yet determined”, but the text reads as “material” (see the note beside the code).", "但原文应读作“重大”；见编码旁的附注。")),
    ])
    b1.add_quotes(b1.sec(d, "Materiality wording"), [
        Q("k8_1", "Although the Company is unable to predict the full impact of this incident, the Company currently does not expect that it will have a material effect on the Company’s financial condition and results of operations.",
          "尽管公司无法预测该事件的全部影响，但公司目前预计它不会对公司的财务状况和经营成果产生重大影响。", "8-K (Item 1.05) · 23 Sep 2026", "8-K（Item 1.05）· 2026年9月23日"),
    ])


PATCH["ASTH"] = patch_asth
TIMELINE_FIX["ASTH"] = {}


def _with_notes(cid, f):   # user decision 2026-12-09: disputed flags get a note; values unchanged (flag_notes.py)
    def g(d):
        f(d)
        flag_notes.apply(d, cid)
    return g


for _c in list(PATCH):
    if _c in flag_notes.NOTES:
        PATCH[_c] = _with_notes(_c, PATCH[_c])

b2.DEEP.update(DEEP)
b2.TIMELINE_FIX.update(TIMELINE_FIX)
b2.PATCH.update(PATCH)

if __name__ == "__main__":
    for cid in sys.argv[1:] or list(DEEP):
        b2.build(cid)
