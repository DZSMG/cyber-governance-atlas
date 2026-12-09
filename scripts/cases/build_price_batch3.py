"""python -I scripts/cases/build_price_batch3.py [ID ...]

Write data/cases/price_<T>.json for batch 3 (one case per round: DNUT first; NUE, COIN, UNFI, FFIV, CPNG follow after
approval). Same format and helpers as build_price_batch2.py; merge with scripts/cases/merge_price.py <T>.
Figures from data/cases/price_stats_<T>.json (scripts/cases/price_stats.py).
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import build_price_batch2 as b2  # noqa: E402

B, node, exsrc, after_ps, ROOT = b2.B, b2.node, b2.exsrc, b2.after_ps, b2.ROOT
b2.SECTOR.update({"XLB": ("materials ETF", "原材料 ETF"), "XLP": ("consumer-staples ETF", "必需消费 ETF")})
ABOUT = b2.ABOUT.replace("2026-12-08, batch 2", "2026-12-09, batch 3")

# Cases whose page also carries a cost chart (deep module): price becomes C3.
WITH_COST = set()
CASES = {}

# ---------------------------------------------------------------- DNUT
WITH_COST.add("DNUT")
KK = "https://www.sec.gov/Archives/edgar/data/1857154/"
CASES["DNUT"] = dict(
    base="2024-12-11", peers=["SPY", "XLY"],
    src={
        "e_q3": KK + "000185715424000110/exh991q3pressrelease2024.htm",
        "e_q4": KK + "000185715425000009/exh991q4pressrelease2024.htm",
        "e_q1": "https://www.sec.gov/Archives/edgar/data/1857154/000119312525115450/d129226dex991.htm",
        "rt_dnut": "https://www.thestar.com.my/tech/tech-news/2024/12/11/krispy-kreme-says-cybersecurity-incident-is-impacting-online-orders-in-us",
        "bb_dnut": "https://www.insurancejournal.com/news/national/2024/12/11/804373.htm",
    },
    nodes=[
        node("2024-11-07", "earn", "e_q3", "SEC 8-K Ex. 99.1", B("Q3 2024 results (before the open)", "2024 年三季度业绩（开盘前）"),
             B("Released before the open, three weeks before the incident; the first quarter without most of Insomnia Cookies. DNUT −4.6% on 7 November (SPY +0.8%, XLY +1.3%).",
               "开盘前发布，比事件早三周；这是出售 Insomnia Cookies 多数股权后的首个季度。11月7日 DNUT 下跌 4.6%（SPY +0.8%，XLY +1.3%）。")),
        node("2024-12-11", "sec", "k8_1", "SEC 8-K", B("Item 1.05 8-K (before the open)", "Item 1.05 8-K（开盘前提交）"),
             B("Filed before the open: notified on 29 November; online ordering disrupted in parts of the US; material to operations until recovery; costs reasonably likely material to results. Reuters reported the shares down about 2% premarket, Bloomberg down 2.13% at 9:34 a.m.; DNUT closed −0.8% (SPY +0.8%, XLY +1.8%) and rose 0.4% on 12 December.",
               "开盘前提交：11月29日 接到通知；美国部分地区网上订购受阻；在恢复前对运营重大；成本很可能对经营成果重大。路透社报道盘前下跌约 2%，彭博社报道上午 9:34 下跌 2.13%；DNUT 收盘下跌 0.8%（SPY +0.8%，XLY +1.8%），12月12日 上涨 0.4%。"),
             "rt_dnut", "Reuters"),
        node("2025-02-25", "earn", "e_q4", "SEC 8-K Ex. 99.1", B("Q4 2024 results and 2025 guidance (before the open)", "2024 年四季度业绩及 2025 年指引（开盘前）"),
             B("Released before the open: the incident cut fourth-quarter adjusted EBITDA by an estimated $10 million and adjusted EPS by $0.04; 2025 guidance introduced. DNUT −21.9% on 25 February and −16.3% on 26 February (XLY −0.5%, −0.4%).",
               "开盘前发布：事件估计使四季度调整后 EBITDA 减少约 1,000 万美元，调整后每股收益减少 0.04 美元；同时发布 2025 年指引。2月25日 DNUT 下跌 21.9%，2月26日 下跌 16.3%（XLY −0.5%、−0.4%）。")),
        node("2025-02-27", "sec", "k250227", "SEC 10-K", B("10-K (after the close)", "10-K（收盘后提交）"),
             B("Filed after the close: the incident materially affected operations; $3.1 million of remediation; a material weakness found in evaluations after the incident, which the company says the incident did not cause. DNUT +0.2% on 28 February (XLY +1.7%).",
               "收盘后提交：事件对运营产生重大影响；修复成本 310 万美元；事件后的评估发现一项重大缺陷，公司称并非由事件造成。2月28日 DNUT 上涨 0.2%（XLY +1.7%）。")),
        node("2025-05-08", "earn", "e_q1", "SEC 8-K Ex. 99.1", B("Q1 2025 results (before the open)", "2025 年一季度业绩（开盘前）"),
             B("Released before the open: full-year outlook withdrawn, dividend ended, McDonald’s rollout under review; the incident cost $4.4 million of remediation and an estimated $5 million of US inefficiencies early in the quarter. DNUT −24.7% on 8 May and −16.3% on 9 May (XLY +1.2%, +0.5%).",
               "开盘前发布：撤回全年展望，停止派息，与麦当劳的铺货计划重新评估；事件带来 440 万美元修复成本，并估计在季初造成约 500 万美元美国业务效率损失。5月8日 DNUT 下跌 24.7%，5月9日 下跌 16.3%（XLY +1.2%、+0.5%）。")),
    ],
    ex=dict(
        title=B("DNUT closed 0.8% lower on the day of the Item 1.05 8-K; its two largest falls came with results, the first of which carried an estimated $10 million incident hit",
                "Item 1.05 8-K 当天 DNUT 收盘下跌 0.8%；两次最大跌幅都出现在业绩日，其中第一次业绩含事件约 1,000 万美元的估计影响"),
        src=exsrc("11 Dec 2024", "2024年12月11日", "XLY", "SEC EDGAR, Reuters, Bloomberg", "SEC EDGAR、路透社、彭博社")),
    story=dict(
        h=B("A small move on the filing; the large falls came with results and guidance",
            "申报当天波动很小；大幅下跌出现在业绩和指引发布时"),
        ps=[
            B("Krispy Kreme was notified on 29 November, the day after Thanksgiving, and filed before the open on 11 December. Between the close on 27 November and the close on 10 December, before anything was public, DNUT fell 8.0% while the consumer-discretionary ETF rose 5.6%. On the filing day Reuters reported the shares down about 2% premarket and Bloomberg down 2.13% shortly after the open; DNUT closed 0.8% lower, while SPY rose 0.8% and XLY 1.8%. <a data-src='k8_1'></a> <a data-src='rt_dnut'></a> <a data-src='bb_dnut'></a>",
              "Krispy Kreme 于感恩节次日 11月29日 接到通知，12月11日开盘前提交 8-K。从 11月27日收盘到 12月10日收盘，在事件尚未公开时，DNUT 下跌 8.0%，可选消费 ETF 上涨 5.6%。申报当天，路透社报道盘前下跌约 2%，彭博社报道开盘后不久下跌 2.13%；DNUT 收盘下跌 0.8%，SPY 上涨 0.8%，XLY 上涨 1.8%。 <a data-src='k8_1'></a> <a data-src='rt_dnut'></a> <a data-src='bb_dnut'></a>"),
            B("The largest moves in the window came with results. Fourth-quarter results on 25 February put the incident’s cost at an estimated $10 million of adjusted EBITDA and $0.04 of adjusted EPS and introduced 2025 guidance; DNUT fell 21.9% that day and 16.3% the next. First-quarter results on 8 May withdrew the outlook and ended the dividend; DNUT fell 24.7% and then 16.3%. Both releases also carried other news, so these falls are not attributed to the incident. Over the whole window, from the close on 11 December to 6 June 2025, DNUT lost 70.5%, against −0.7% for SPY and −9.9% for XLY. <a data-src='e_q4'></a> <a data-src='e_q1'></a>",
              "窗口内最大的波动都出现在业绩日。2月25日 的四季度业绩估计事件使调整后 EBITDA 减少约 1,000 万美元、调整后每股收益减少 0.04 美元，并发布 2025 年指引；DNUT 当天下跌 21.9%，次日再跌 16.3%。5月8日 的一季度业绩撤回展望并停止派息；DNUT 先跌 24.7%，次日再跌 16.3%。两份新闻稿都包含其他消息，因此不把这些跌幅归因于事件。整个窗口（12月11日收盘至 2025年6月6日）DNUT 下跌 70.5%，SPY 下跌 0.7%，XLY 下跌 9.9%。 <a data-src='e_q4'></a> <a data-src='e_q1'></a>"),
            B("All moves are computed from daily adjusted closes (Tiingo). Both press figures for 11 December are intraday (premarket and 9:34 a.m.); the close-to-close move that day was −0.8%. Reports of the February results-day fall found online are from outlets outside this project’s list, so they are not used.",
              "所有涨跌幅均按 Tiingo 的日调整收盘价计算。两家媒体 12月11日 的数字都是盘中数字（盘前和上午 9:34）；当天收盘对收盘的跌幅为 0.8%。网上找到的 2 月业绩日跌幅报道都来自本项目名单以外的媒体，因此不采用。"),
        ]),
    sources=[
        ("rt_dnut", "Reuters (Neil J Kanatt), repost by The Star · 11 Dec 2024", "路透社（Neil J Kanatt），The Star 转载 · 2024年12月11日"),
        ("bb_dnut", "Bloomberg (Andrew Martin), repost by Insurance Journal · 11 Dec 2024", "彭博社（Andrew Martin），Insurance Journal 转载 · 2024年12月11日"),
        ("e_q3", "8-K Ex. 99.1 (Q3 2024 results) · 7 Nov 2024", "8-K 附件 99.1（2024 年三季度业绩）· 2024年11月7日"),
        ("e_q4", "8-K Ex. 99.1 (Q4 2024 results) · 25 Feb 2025", "8-K 附件 99.1（2024 年四季度业绩）· 2025年2月25日"),
        ("e_q1", "8-K Ex. 99.1 (Q1 2025 results) · 8 May 2025", "8-K 附件 99.1（2025 年一季度业绩）· 2025年5月8日"),
    ],
)

# ---------------------------------------------------------------- NUE
NU = "https://www.sec.gov/Archives/edgar/data/73309/"
CASES["NUE"] = dict(
    base="2025-05-14", peers=["SPY", "XLB"],
    src={
        "e_q1": NU + "000119312525100774/d809255dex991.htm",
        "e_q2": NU + "000119312525166550/d82440dex991.htm",
        "rt_nue": "https://www.aol.com/news/steelmaker-nucor-halts-production-cyber-105657389.html",
        "bb_nue": "https://www.insurancejournal.com/news/southeast/2025/05/14/823663.htm",
        "wh_tariff": "https://www.federalregister.gov/documents/2025/06/09/2025-10524/adjusting-imports-of-aluminum-and-steel-into-the-united-states",
    },
    nodes=[
        node("2025-04-28", "earn", "e_q1", "SEC 8-K Ex. 99.1", B("Q1 2025 results (after the close)", "2025 年一季度业绩（收盘后）"),
             B("Released after the close, two weeks before the incident filing, with an outlook for higher second-quarter earnings. NUE +1.9% on 29 April (SPY +0.6%, XLB +0.8%).",
               "收盘后发布，比事件申报早两周，并预计二季度盈利上升。4月29日 NUE 上涨 1.9%（SPY +0.6%，XLB +0.8%）。")),
        node("2025-05-14", "sec", "k8_1", "SEC 8-K", B("Item 1.05 8-K (before the open)", "Item 1.05 8-K（开盘前提交）"),
             B("Filed before the open: unauthorised access to some IT systems; certain production halted as a precaution and being restarted; materiality still being monitored. Reuters and Bloomberg reported the halt the same morning, without share-price figures. NUE −1.6% that day (SPY +0.1%, XLB −0.9%) and −1.4% on 15 May (XLB +1.0%).",
               "开盘前提交：部分 IT 系统遭未经授权访问；作为预防措施暂停部分生产，正在恢复；重大性仍在关注。路透社和彭博社当天上午报道了停产，没有给出股价数字。当天 NUE 下跌 1.6%（SPY +0.1%，XLB −0.9%），5月15日 再跌 1.4%（XLB +1.0%）。"),
             "rt_nue", "Reuters"),
        node("2025-06-03", "conf", "wh_tariff", "Federal Register", B("Steel tariff raised to 50% (proclamation)", "钢铁关税提高到 50%（总统公告）"),
             B("Concurrent news: a proclamation of 3 June raised the tariff on steel imports from 25% to 50% from 4 June. NUE rose 10.1% on 2 June, the trading day before (XLB +0.6%).",
               "同期其他消息：6月3日 的总统公告把进口钢铁关税从 25% 提高到 50%，6月4日 起生效。前一个交易日 6月2日 NUE 上涨 10.1%（XLB +0.6%）。")),
        node("2025-06-20", "sec", "k8_2", "SEC 8-K/A", B("8-K/A (before the open)", "8-K/A（开盘前提交）"),
             B("Filed before the open: a threat actor exfiltrated limited data; production and applications restored; not material to operations, financial condition or results. Markets were closed on 19 June; from the close on 18 June NUE fell 1.5% (SPY −0.2%, XLB −0.7%).",
               "开盘前提交：攻击者窃取了有限数据；生产和应用已恢复；对运营、财务状况和经营成果都不重大。6月19日 休市；从 6月18日收盘算起 NUE 下跌 1.5%（SPY −0.2%，XLB −0.7%）。")),
        node("2025-07-28", "earn", "e_q2", "SEC 8-K Ex. 99.1", B("Q2 2025 results (after the close)", "2025 年二季度业绩（收盘后）"),
             B("Released after the close; the release does not mention the incident. NUE −2.7% on 29 July (XLB −0.4%).",
               "收盘后发布；新闻稿没有提到事件。7月29日 NUE 下跌 2.7%（XLB −0.4%）。")),
    ],
    ex=dict(
        title=B("NUE fell 1.6% on the day of the Item 1.05 8-K and 1.4% the next; the largest rise in the weeks after came with a steel-tariff increase",
                "Item 1.05 8-K 当天 NUE 下跌 1.6%，次日再跌 1.4%；之后几周最大的涨幅出现在钢铁关税上调时"),
        src=exsrc("14 May 2025", "2025年5月14日", "XLB", "SEC EDGAR, Reuters, Bloomberg, Federal Register", "SEC EDGAR、路透社、彭博社、联邦公报")),
    story=dict(
        h=B("Two down days on the filing, then a tariff rally", "申报后连跌两天，随后关税带动上涨"),
        ps=[
            B("Nucor filed the Item 1.05 8-K before the open on 14 May. Reuters (Aatreyee Dasgupta) and Bloomberg (Ryan Gallagher) reported the production halt that morning; neither gave a share-price figure. NUE closed 1.6% lower that day, while SPY rose 0.1% and the materials ETF fell 0.9%, and lost another 1.4% on 15 May as XLB rose 1.0%. Over the two days NUE fell 2.9%, against +0.1% for XLB. <a data-src='k8_1'></a> <a data-src='rt_nue'></a> <a data-src='bb_nue'></a>",
              "纽柯于 5月14日开盘前提交 Item 1.05 8-K。路透社（Aatreyee Dasgupta）和彭博社（Ryan Gallagher）当天上午报道了停产，都没有给出股价数字。当天 NUE 收盘下跌 1.6%，SPY 上涨 0.1%，原材料 ETF 下跌 0.9%；5月15日 NUE 再跌 1.4%，XLB 上涨 1.0%。两天合计 NUE 下跌 2.9%，XLB 上涨 0.1%。 <a data-src='k8_1'></a> <a data-src='rt_nue'></a> <a data-src='bb_nue'></a>"),
            B("Between the 8-K and the 8-K/A the largest move was policy, not the incident: on 2 June NUE rose 10.1% while XLB rose 0.6%, the trading day before a proclamation raised the steel import tariff from 25% to 50%. The 8-K/A came before the open on 20 June, after the 19 June market holiday; from the close on 18 June NUE fell 1.5%, XLB 0.7%. From the close on 14 May to 4 November NUE gained 24.3%, against +15.6% for SPY and +0.3% for XLB; the tariff and steel prices weigh on that figure, so it is not attributed to the incident. <a data-src='wh_tariff'></a> <a data-src='k8_2'></a>",
              "从 8-K 到 8-K/A 之间最大的波动来自政策，而不是事件：6月2日 NUE 上涨 10.1%，XLB 上涨 0.6%，次日总统公告把进口钢铁关税从 25% 提高到 50%。8-K/A 在 6月19日 休市后、6月20日 开盘前提交；从 6月18日 收盘算起 NUE 下跌 1.5%，XLB 下跌 0.7%。从 5月14日收盘到 11月4日，NUE 上涨 24.3%，SPY 上涨 15.6%，XLB 上涨 0.3%；关税和钢价对这一数字影响很大，因此不归因于事件。 <a data-src='wh_tariff'></a> <a data-src='k8_2'></a>"),
            B("All moves are computed from daily adjusted closes (Tiingo). Neither news report on 14 May gives a share-price figure, so there is nothing to compare with the close.",
              "所有涨跌幅均按 Tiingo 的日调整收盘价计算。5月14日 的两篇报道都没有给出股价数字，所以无法与收盘价对照。"),
        ]),
    sources=[
        ("rt_nue", "Reuters (Aatreyee Dasgupta), repost by AOL · 14 May 2025", "路透社（Aatreyee Dasgupta），AOL 转载 · 2025年5月14日"),
        ("bb_nue", "Bloomberg (Ryan Gallagher), repost by Insurance Journal · 14 May 2025", "彭博社（Ryan Gallagher），Insurance Journal 转载 · 2025年5月14日"),
        ("wh_tariff", "Proclamation 10947, Adjusting Imports of Aluminum and Steel (Federal Register) · signed 3 Jun 2025", "第 10947 号总统公告《调整铝和钢铁进口》（联邦公报）· 2025年6月3日 签署"),
        ("e_q1", "8-K Ex. 99.1 (Q1 2025 results) · 28 Apr 2025", "8-K 附件 99.1（2025 年一季度业绩）· 2025年4月28日"),
        ("e_q2", "8-K Ex. 99.1 (Q2 2025 results) · 28 Jul 2025", "8-K 附件 99.1（2025 年二季度业绩）· 2025年7月28日"),
    ],
)

# ---------------------------------------------------------------- COIN
CB = "https://www.sec.gov/Archives/edgar/data/1679788/"
WITH_COST.add("COIN")
CASES["COIN"] = dict(
    base="2025-05-15", peers=["SPY", "XLF"],
    src={
        "e_q1": CB + "000167978825000088/q125shareholderletter.htm",
        "e_q2": CB + "000167978825000153/q225shareholderletter.htm",
        "sp_coin": "https://press.spglobal.com/2025-05-12-Coinbase-Global-Set-to-Join-S-P-500",
        "rt_coin": "https://www.thestar.com.my/tech/tech-news/2025/05/15/coinbase-says-cyber-criminals-stole-account-data-for-some-customers",
        "bb_coin": "https://www.insurancejournal.com/news/national/2025/05/15/823862.htm",
        "cn_coin": "https://www.cnbc.com/2025/05/15/coinbase-says-hackers-bribed-staff-to-steal-customer-data-and-are-demanding-20-million-ransom.html",
        "cn_sec": "https://www.cnbc.com/2025/05/15/coinbase-shares-dive-on-new-york-times-report-of-sec-investigation.html",
    },
    nodes=[
        node("2025-05-08", "earn", "e_q1", "SEC 8-K Ex. 99.1", B("Q1 2025 results and Deribit deal (after the close)", "2025 年一季度业绩及收购 Deribit（收盘后）"),
             B("Released after the close, three days before the extortion email: revenue down 10% on the quarter and an agreement to buy Deribit for about $2.9 billion. COIN −3.5% on 9 May (XLF flat).",
               "收盘后发布，比勒索邮件早三天：营收环比下降 10%，并宣布以约 29 亿美元收购 Deribit。5月9日 COIN 下跌 3.5%（XLF 持平）。")),
        node("2025-05-12", "conf", "sp_coin", "S&P Dow Jones Indices", B("S&P 500 addition announced (after the close)", "宣布纳入标普 500（收盘后）"),
             B("Concurrent news: S&P Dow Jones Indices said Coinbase would replace Discover Financial in the S&P 500 before the open on 19 May. COIN +24.0% on 13 May (XLF +0.4%); −0.9% on 19 May, the day it joined.",
               "同期其他消息：标普道琼斯指数公司宣布 Coinbase 将于 5月19日开盘前取代 Discover Financial 纳入标普 500。5月13日 COIN 上涨 24.0%（XLF +0.4%）；纳入当天 5月19日 下跌 0.9%。")),
        node("2025-05-15", "sec", "k8_1", "SEC 8-K", B("Item 1.05 8-K (before the open)", "Item 1.05 8-K（开盘前提交）"),
             B("Filed before the open: extortion email of 11 May; support staff outside the US paid to take customer data; demand refused; cost estimated at about $180–400 million. The same day a report of an SEC inquiry into Coinbase’s user figures also hit the shares. COIN −7.2% (SPY +0.5%, XLF +0.7%), then +9.0% on 16 May.",
               "开盘前提交：5月11日 收到勒索邮件；美国境外的客服人员被收买窃取客户数据；拒绝付款；成本估计约 1.8 亿至 4 亿美元。同一天，SEC 调查 Coinbase 用户数字的报道也压低了股价。COIN 下跌 7.2%（SPY +0.5%，XLF +0.7%），5月16日 上涨 9.0%。"),
             "rt_coin", "Reuters"),
        node("2025-07-31", "earn", "e_q2", "SEC 8-K Ex. 99.1", B("Q2 2025 results (after the close)", "2025 年二季度业绩（收盘后）"),
             B("Released after the close: operating expenses included $307 million related to the data theft incident. COIN −16.7% on 1 August (SPY −1.6%, XLF −1.9%), a day the whole market fell.",
               "收盘后发布：营业费用中有 3.07 亿美元与数据窃取事件有关。8月1日 COIN 下跌 16.7%（SPY −1.6%，XLF −1.9%），当天大盘普遍下跌。")),
    ],
    ex=dict(
        title=B("COIN fell 7.2% on the day of the Item 1.05 8-K, which was also the day an SEC inquiry into its user figures was reported; two days earlier it had jumped 24% on its S&amp;P 500 addition",
                "Item 1.05 8-K 当天 COIN 下跌 7.2%，同一天还有 SEC 调查其用户数字的报道；两天前它因纳入标普 500 上涨 24%"),
        src=exsrc("15 May 2025", "2025年5月15日", "XLF", "SEC EDGAR, S&amp;P Dow Jones Indices, Reuters, Bloomberg, CNBC", "SEC EDGAR、标普道琼斯指数、路透社、彭博社、CNBC")),
    story=dict(
        h=B("Three pieces of news in four days", "四天里的三条消息"),
        ps=[
            B("The extortion email came on Sunday 11 May. After the close the next day S&amp;P Dow Jones Indices said Coinbase would join the S&amp;P 500, and COIN rose 24.0% on 13 May. The 8-K came before the open on Thursday 15 May. Bloomberg (Emily Nicolle) reported the shares down more than 3% premarket; CNBC (Tanaya Macheel) down more than 6% in morning trading; Reuters (Niket Nishant and Chris Prentice) last down 6.5%. COIN closed 7.2% lower, while SPY rose 0.5% and the financials ETF 0.7%. <a data-src='sp_coin'></a> <a data-src='k8_1'></a> <a data-src='bb_coin'></a> <a data-src='cn_coin'></a> <a data-src='rt_coin'></a>",
              "勒索邮件于 5月11日（周日）到达。次日收盘后，标普道琼斯指数公司宣布 Coinbase 将纳入标普 500，5月13日 COIN 上涨 24.0%。8-K 在 5月15日（周四）开盘前提交。彭博社（Emily Nicolle）报道盘前下跌逾 3%；CNBC（Tanaya Macheel）报道早盘下跌逾 6%；路透社（Niket Nishant 和 Chris Prentice）报道最新下跌 6.5%。COIN 收盘下跌 7.2%，SPY 上涨 0.5%，金融 ETF 上涨 0.7%。 <a data-src='sp_coin'></a> <a data-src='k8_1'></a> <a data-src='bb_coin'></a> <a data-src='cn_coin'></a> <a data-src='rt_coin'></a>"),
            B("The 15 May fall cannot be put on the incident alone. That afternoon Coinbase confirmed a reported SEC inquiry into whether it had misstated its user numbers, and CNBC tied the move to that report as well as to the breach. COIN rose 9.0% the next day and closed 0.9% lower on 19 May, its first day in the index. Its largest fall in the window, −16.7% on 1 August, came after second-quarter results that carried $307 million of incident expenses, on a day SPY fell 1.6%. From the close on 15 May to 5 November COIN gained 30.6%, against +15.4% for SPY and +3.3% for XLF. <a data-src='cn_sec'></a> <a data-src='e_q2'></a>",
              "5月15日 的跌幅不能只归因于事件。当天下午 Coinbase 证实了有关 SEC 调查其是否误报用户数字的报道，CNBC 把股价下跌同时归因于这篇报道和数据泄露。次日 COIN 上涨 9.0%；5月19日（纳入指数首日）下跌 0.9%。窗口内最大跌幅是 8月1日 的 −16.7%，出现在含 3.07 亿美元事件费用的二季度业绩之后，当天 SPY 下跌 1.6%。从 5月15日收盘到 11月5日，COIN 上涨 30.6%，SPY 上涨 15.4%，XLF 上涨 3.3%。 <a data-src='cn_sec'></a> <a data-src='e_q2'></a>"),
            B("All moves are computed from daily adjusted closes (Tiingo). The three press figures for 15 May are intraday (premarket, morning and afternoon); the close-to-close move that day was −7.2%.",
              "所有涨跌幅均按 Tiingo 的日调整收盘价计算。5月15日 三家媒体的数字都是盘中数（盘前、早盘、午后）；当天收盘对收盘的跌幅为 7.2%。"),
        ]),
    sources=[
        ("rt_coin", "Reuters (Niket Nishant, Chris Prentice), repost by The Star · 15 May 2025", "路透社（Niket Nishant、Chris Prentice），The Star 转载 · 2025年5月15日"),
        ("bb_coin", "Bloomberg (Emily Nicolle), repost by Insurance Journal · 15 May 2025", "彭博社（Emily Nicolle），Insurance Journal 转载 · 2025年5月15日"),
        ("cn_coin", "CNBC (Tanaya Macheel), on the breach · 15 May 2025", "CNBC（Tanaya Macheel），关于数据泄露 · 2025年5月15日"),
        ("cn_sec", "CNBC (Tanaya Macheel), on the SEC user-metric inquiry · 15 May 2025", "CNBC（Tanaya Macheel），关于 SEC 用户数字调查 · 2025年5月15日"),
        ("sp_coin", "S&amp;P Dow Jones Indices, “Coinbase Global Set to Join S&amp;P 500” · 12 May 2025", "标普道琼斯指数《Coinbase Global 将纳入标普 500》· 2025年5月12日"),
        ("e_q1", "8-K Ex. 99.1 (Q1 2025 shareholder letter) · 8 May 2025", "8-K 附件 99.1（2025 年一季度股东信）· 2025年5月8日"),
        ("e_q2", "8-K Ex. 99.1 (Q2 2025 shareholder letter) · 31 Jul 2025", "8-K 附件 99.1（2025 年二季度股东信）· 2025年7月31日"),
    ],
)

# ---------------------------------------------------------------- UNFI
UN = "https://www.sec.gov/Archives/edgar/data/1020859/"
WITH_COST.add("UNFI")
CASES["UNFI"] = dict(
    base="2025-06-26", peers=["SPY", "XLP"],
    src={
        "e_q3": UN + "000102085925000025/q3fy25-earningsrelease.htm",
        "e_jul": UN + "000102085925000038/julyfy25-earningsreleasefo.htm",
        "e_q4": UN + "000102085925000050/f25q4earningsrelease.htm",
        "rt_unfi": "https://www.claimsjournal.com/news/west/2025/07/16/331832.htm",
    },
    nodes=[
        node("2025-06-09", "sec", "x8_9", "SEC 8-K", B("Item 8.01 8-K (before the open)", "Item 8.01 8-K（开盘前提交）"),
             B("Filed before the open: aware of unauthorised activity on 5 June; some systems taken offline, which temporarily affected order fulfilment; no statement on materiality. UNFI −6.9% that day (SPY +0.1%, XLP −0.1%).",
               "开盘前提交：6月5日 发现未经授权活动；部分系统下线，暂时影响订单履行；没有重大性表述。当天 UNFI 下跌 6.9%（SPY +0.1%，XLP −0.1%）。")),
        node("2025-06-10", "earn", "e_q3", "SEC 8-K Ex. 99.1", B("Q3 fiscal 2025 results (before the open)", "2025 财年三季度业绩（开盘前）"),
             B("Released before the open, the day after the 8.01 filing; the release does not mention the incident, and the outlook change it describes concerns a customer contract exit. UNFI −10.2% (XLP +0.2%).",
               "开盘前发布，在 8.01 申报次日；新闻稿没有提到事件，其中的展望调整涉及退出一份客户合同。UNFI 下跌 10.2%（XLP +0.2%）。")),
        node("2025-06-26", "sec", "k8_1", "SEC 8-K", B("Item 1.05 8-K (after the close)", "Item 1.05 8-K（收盘后提交）"),
             B("Filed after the close: activity contained, products shipping again; reasonably likely material to fourth-quarter net income and adjusted EBITDA against internal projections, not to financial condition. UNFI +6.0% on 27 June (XLP +0.5%).",
               "收盘后提交：入侵已控制，产品恢复发货；与内部预测相比，很可能对四季度净利润和调整后 EBITDA 重大，但对财务状况不重大。6月27日 UNFI 上涨 6.0%（XLP +0.5%）。")),
        node("2025-07-16", "earn", "e_jul", "SEC 8-K Ex. 99.1", B("Outlook update with incident estimate (before the open)", "含事件估计的展望更新（开盘前）"),
             B("Furnished before the open: the incident estimated to cut fiscal 2025 net sales by about $350–400 million and adjusted EBITDA by about $40–50 million; full-year sales outlook slightly raised. Reuters reported the shares up nearly 8% premarket; UNFI closed +12.3% (XLP +0.4%).",
               "开盘前提供：估计事件使 2025 财年净销售额减少约 3.5 亿至 4 亿美元、调整后 EBITDA 减少约 4,000 万至 5,000 万美元；全年销售展望略微上调。路透社报道盘前上涨近 8%；UNFI 收盘上涨 12.3%（XLP +0.4%）。"),
             "rt_unfi", "Reuters"),
        node("2025-09-30", "earn", "e_q4", "SEC 8-K Ex. 99.1", B("Q4 fiscal 2025 results and fiscal 2026 guidance (before the open)", "2025 财年四季度业绩及 2026 财年指引（开盘前）"),
             B("Released before the open: fourth quarter included $15 million of incident costs in gross profit; fiscal 2026 guidance introduced. UNFI +18.5% (XLP +0.3%). The 10-K followed that evening.",
               "开盘前发布：四季度毛利中含 1,500 万美元事件成本；发布 2026 财年指引。UNFI 上涨 18.5%（XLP +0.3%）。10-K 于当晚提交。")),
    ],
    ex=dict(
        title=B("UNFI fell 6.9% on the Item 8.01 filing and 22.9% over the outage weeks; it rose after the Item 1.05 8-K and on each later update",
                "Item 8.01 申报当天 UNFI 下跌 6.9%，停运几周累计下跌 22.9%；Item 1.05 8-K 之后及此后每次更新都上涨"),
        src=exsrc("26 Jun 2025", "2025年6月26日", "XLP", "SEC EDGAR, Reuters", "SEC EDGAR、路透社", after_close=True)),
    story=dict(
        h=B("The fall came with the outage, before the Item 1.05 filing", "跌幅出现在停运期间、Item 1.05 申报之前"),
        ps=[
            B("UNFI became aware of the intrusion on Thursday 5 June and filed an Item 8.01 8-K before the open on Monday 9 June; the shares fell 6.9% that day, with the consumer-staples ETF flat. Third-quarter results the next morning did not mention the incident, and UNFI fell another 10.2%. From the close on 6 June to the close on 26 June, while orders were disrupted and then restored, UNFI lost 22.9%, against +2.4% for SPY and −1.2% for XLP. <a data-src='x8_9'></a> <a data-src='e_q3'></a>",
              "UNFI 于 6月5日（周四）发现入侵，6月9日（周一）开盘前提交 Item 8.01 8-K；当天股价下跌 6.9%，必需消费 ETF 持平。次日上午发布的三季度业绩没有提到事件，UNFI 再跌 10.2%。从 6月6日 收盘到 6月26日 收盘，订单先受阻后恢复，UNFI 累计下跌 22.9%，SPY 上涨 2.4%，XLP 下跌 1.2%。 <a data-src='x8_9'></a> <a data-src='e_q3'></a>"),
            B("The Item 1.05 8-K came after the close on 26 June, with the materiality statement and the news that shipping had resumed; UNFI rose 6.0% the next day. On 16 July the outlook update put the incident at about $350–400 million of lost sales but slightly raised the sales outlook; Reuters (Neil J Kanatt) reported the shares up nearly 8% premarket, and they closed 12.3% higher. Fourth-quarter results on 30 September added 18.5%. From the close on 26 June to 16 December UNFI gained 53.0%, against +11.3% for SPY and −0.4% for XLP. <a data-src='k8_1'></a> <a data-src='e_jul'></a> <a data-src='rt_unfi'></a> <a data-src='e_q4'></a>",
              "Item 1.05 8-K 于 6月26日 收盘后提交，同时给出重大性表述和恢复发货的消息；次日 UNFI 上涨 6.0%。7月16日 的展望更新估计事件造成约 3.5 亿至 4 亿美元销售损失，但略微上调了销售展望；路透社（Neil J Kanatt）报道盘前上涨近 8%，收盘上涨 12.3%。9月30日 四季度业绩当天再涨 18.5%。从 6月26日收盘到 12月16日，UNFI 上涨 53.0%，SPY 上涨 11.3%，XLP 下跌 0.4%。 <a data-src='k8_1'></a> <a data-src='e_jul'></a> <a data-src='rt_unfi'></a> <a data-src='e_q4'></a>"),
            B("All moves are computed from daily adjusted closes (Tiingo). The Reuters figure for 16 July is premarket; the close-to-close move was +12.3%. Reports of the 9 June fall found online could not be checked against a bylined repost from this project’s outlet list, so they are not used.",
              "所有涨跌幅均按 Tiingo 的日调整收盘价计算。路透社 7月16日 的数字是盘前数；当天收盘对收盘涨幅为 12.3%。网上找到的 6月9日 跌幅报道无法通过本项目名单内媒体的署名转载核对，因此不采用。"),
        ]),
    sources=[
        ("rt_unfi", "Reuters (Neil J Kanatt), repost by Claims Journal · 16 Jul 2025", "路透社（Neil J Kanatt），Claims Journal 转载 · 2025年7月16日"),
        ("e_q3", "8-K Ex. 99.1 (Q3 fiscal 2025 results) · 10 Jun 2025", "8-K 附件 99.1（2025 财年三季度业绩）· 2025年6月10日"),
        ("e_jul", "8-K Ex. 99.1 (business update and revised outlook) · 16 Jul 2025", "8-K 附件 99.1（业务更新及修订展望）· 2025年7月16日"),
        ("e_q4", "8-K Ex. 99.1 (Q4 fiscal 2025 results) · 30 Sep 2025", "8-K 附件 99.1（2025 财年四季度业绩）· 2025年9月30日"),
    ],
)

# ---------------------------------------------------------------- FFIV
F5 = "https://www.sec.gov/Archives/edgar/data/1048695/"
WITH_COST.add("FFIV")
CASES["FFIV"] = dict(
    base="2025-10-15", peers=["SPY", "XLK"],
    src={
        "e_q4": F5 + "000104869525000153/ex991-q425earningsreleasef.htm",
        "cisa_ed": "https://www.cisa.gov/news-events/directives/ed-26-01-mitigate-vulnerabilities-f5-devices",
        "bb_ffiv": "https://www.claimsjournal.com/news/national/2025/10/15/333537.htm",
        "cn_ffiv": "https://www.cnbc.com/2025/10/16/cybersecurity-f5-stock-hack.html",
    },
    nodes=[
        node("2025-10-15", "sec", "k8_1", "SEC 8-K", B("Item 1.05 8-K, after a DOJ delay (before the open)", "Item 1.05 8-K，经司法部批准延迟（开盘前）"),
             B("Filed before the open, 67 days after F5 learned of the access: a nation-state actor took parts of the BIG-IP source code and notes on undisclosed vulnerabilities; operations not materially affected; financial effect being evaluated. The same day CISA issued an emergency directive ordering federal agencies to update F5 devices. Bloomberg reported the shares down 5.6% at 1:10 p.m.; FFIV closed −3.6% (SPY +0.4%, XLK +1.0%).",
               "开盘前提交，距 F5 得知入侵 67 天：国家级攻击者窃取了部分 BIG-IP 源代码和未公开漏洞的记录；运营未受重大影响；财务影响评估中。同一天 CISA 发布紧急指令，要求联邦机构更新 F5 设备。彭博社报道下午 1:10 下跌 5.6%；FFIV 收盘下跌 3.6%（SPY +0.4%，XLK +1.0%）。"),
             "bb_ffiv", "Bloomberg"),
        node("2025-10-16", "ev", "cn_ffiv", "CNBC", B("Second day of coverage", "报道第二天"),
             B("CNBC reported the stock closed down 10% on Thursday; the close-to-close move was −10.7% (SPY −0.7%, XLK +0.1%), its worst day since April 2022 according to CNBC.",
               "CNBC 报道周四收盘下跌 10%；收盘对收盘为 −10.7%（SPY −0.7%，XLK +0.1%），据 CNBC，这是 2022 年 4 月以来最差的一天。")),
        node("2025-10-27", "earn", "e_q4", "SEC 8-K Ex. 99.1", B("Q4 fiscal 2025 results and guidance (after the close)", "2025 财年四季度业绩及指引（收盘后）"),
             B("Released after the close: fiscal 2026 revenue growth guided to 0–4%, with near-term disruption to sales cycles expected as customers assess and remediate after the incident. FFIV −7.9% on 28 October (XLK +1.0%).",
               "收盘后发布：2026 财年营收增长指引为 0–4%，预计客户评估和修复期间短期内销售周期会受到干扰。10月28日 FFIV 下跌 7.9%（XLK +1.0%）。")),
        node("2025-11-25", "sec", "k251125", "SEC 10-K", B("10-K (during trading)", "10-K（交易时段提交）"),
             B("Item 1C makes the incident the one exception to its statement that cyber risks have not materially affected F5. FFIV −0.8% on 26 November (XLK +1.2%).",
               "Item 1C 把事件列为“网络风险未对 F5 产生重大影响”这一表述的唯一例外。11月26日 FFIV 下跌 0.8%（XLK +1.2%）。")),
    ],
    ex=dict(
        title=B("FFIV fell 3.6% on the day of the Item 1.05 8-K and 10.7% the next; a guidance cut tied to the incident took another 7.9% after results",
                "Item 1.05 8-K 当天 FFIV 下跌 3.6%，次日下跌 10.7%；与事件相关的指引下调在业绩后又使股价下跌 7.9%"),
        src=exsrc("15 Oct 2025", "2025年10月15日", "XLK", "SEC EDGAR, CISA, Bloomberg, CNBC", "SEC EDGAR、CISA、彭博社、CNBC")),
    story=dict(
        h=B("The fall came over the two days after the filing, then again with guidance", "申报后两天下跌，指引发布后再跌"),
        ps=[
            B("F5 learned of the access on 9 August; the Justice Department allowed a delay on 12 September, and the 8-K came before the open on 15 October, the same day CISA ordered federal agencies to patch F5 devices. Bloomberg (Margi Murphy, Jordan Robertson and Ryan Gallagher) reported the shares down 5.6% at 1:10 p.m.; FFIV closed 3.6% lower while the technology ETF rose 1.0%. The next day it fell 10.7%; CNBC (Jaures Yip) reported a 10% drop at the close. Over the two days FFIV lost 13.9%, against +1.1% for XLK. <a data-src='k8_1'></a> <a data-src='cisa_ed'></a> <a data-src='bb_ffiv'></a> <a data-src='cn_ffiv'></a>",
              "F5 于 8月9日 得知入侵；司法部于 9月12日 批准延迟披露，8-K 在 10月15日开盘前提交，同一天 CISA 要求联邦机构为 F5 设备打补丁。彭博社（Margi Murphy、Jordan Robertson、Ryan Gallagher）报道下午 1:10 下跌 5.6%；FFIV 收盘下跌 3.6%，科技 ETF 上涨 1.0%。次日下跌 10.7%；CNBC（Jaures Yip）报道收盘下跌 10%。两天合计 FFIV 下跌 13.9%，XLK 上涨 1.1%。 <a data-src='k8_1'></a> <a data-src='cisa_ed'></a> <a data-src='bb_ffiv'></a> <a data-src='cn_ffiv'></a>"),
            B("Here the later fall is tied to the incident in the company’s own words: the fourth-quarter release on 27 October guided fiscal 2026 revenue growth to 0–4% and said customers assessing and remediating after the incident would disrupt sales cycles; FFIV fell 7.9% the next day. From the close on 15 October to 9 April 2026 FFIV lost 10.9%, against +2.8% for SPY and +0.2% for XLK. <a data-src='e_q4'></a>",
              "这一次，后续跌幅由公司自己的表述与事件挂钩：10月27日 的四季度新闻稿把 2026 财年营收增长指引定为 0–4%，并称客户在事件后评估和修复会干扰销售周期；次日 FFIV 下跌 7.9%。从 10月15日收盘到 2026年4月9日，FFIV 下跌 10.9%，SPY 上涨 2.8%，XLK 上涨 0.2%。 <a data-src='e_q4'></a>"),
            B("All moves are computed from daily adjusted closes (Tiingo). Bloomberg’s 5.6% is intraday; the close that day was −3.6%. CNBC’s 10% for 16 October matches the close (−10.7%).",
              "所有涨跌幅均按 Tiingo 的日调整收盘价计算。彭博社的 5.6% 是盘中数，当天收盘为 −3.6%。CNBC 报道的 10月16日 下跌 10% 与收盘（−10.7%）一致。"),
        ]),
    sources=[
        ("bb_ffiv", "Bloomberg (Margi Murphy, Jordan Robertson, Ryan Gallagher), repost by Claims Journal · 15 Oct 2025", "彭博社（Margi Murphy、Jordan Robertson、Ryan Gallagher），Claims Journal 转载 · 2025年10月15日"),
        ("cn_ffiv", "CNBC (Jaures Yip) · 16 Oct 2025", "CNBC（Jaures Yip）· 2025年10月16日"),
        ("cisa_ed", "CISA Emergency Directive 26-01, Mitigate Vulnerabilities in F5 Devices · 15 Oct 2025", "CISA 紧急指令 26-01《缓解 F5 设备漏洞》· 2025年10月15日"),
        ("e_q4", "8-K Ex. 99.1 (Q4 fiscal 2025 results) · 27 Oct 2025", "8-K 附件 99.1（2025 财年四季度业绩）· 2025年10月27日"),
    ],
)

# ---------------------------------------------------------------- CPNG
CP = "https://www.sec.gov/Archives/edgar/data/1834584/"
CASES["CPNG"] = dict(
    base="2025-12-16", peers=["SPY", "XLY"],
    src={
        "e_q4": CP + "000183458426000022/cpng-12312025ex991.htm",
        "e_q1": CP + "000183458426000039/cpng-03312026ex991.htm",
        "q260505": CP + "000183458426000042/cpng-20260331.htm",
        "rt_cpng": "https://www.insurancejournal.com/news/international/2025/12/01/849500.htm",
        "rt_cpng2": "https://www.claimsjournal.com/news/national/2026/02/11/335616.htm",
        "bb_cpng": "https://www.claimsjournal.com/news/national/2026/06/11/338132.htm",
    },
    nodes=[
        node("2025-12-01", "ev", "rt_cpng", "Reuters", B("Leak made public in Korea; first US session", "韩国公开泄露事件后的首个美股交易日"),
             B("Customers were notified at the end of November, three weeks before any SEC filing. Reuters reported the shares down 6.5% in morning trading on Monday 1 December; CPNG closed −5.4% (SPY −0.5%, XLY +0.1%).",
               "客户在 11 月底收到通知，比任何 SEC 申报早三周。路透社报道 12月1日（周一）早盘下跌 6.5%；CPNG 收盘下跌 5.4%（SPY −0.5%，XLY +0.1%）。"),
             "k8_2", "SEC 8-K/A"),
        node("2025-12-10", "ev", "k8_1", "SEC 8-K", B("Korean subsidiary’s chief executive resigns", "韩国子公司首席执行官辞职"),
             B("The chief executive of Coupang Corp. resigned on 10 December, as the 8-K later reported. CPNG −3.2% that day (XLY +1.5%).",
               "据后来的 8-K，Coupang Corp. 首席执行官于 12月10日 辞职。当天 CPNG 下跌 3.2%（XLY +1.5%）。")),
        node("2025-12-16", "sec", "k8_1", "SEC 8-K", B("Item 1.05 8-K (after the close)", "Item 1.05 8-K（收盘后）"),
             B("Filed after the close, 28 days after awareness: up to 33 million accounts; operations not materially disrupted; possible Korean penalties not estimable. CPNG −2.0% on 17 December (SPY −1.1%, XLY −1.2%).",
               "收盘后提交，距发现 28 天：最多 3,300 万个账户；运营未受重大干扰；韩国可能的罚款无法估计。12月17日 CPNG 下跌 2.0%（SPY −1.1%，XLY −1.2%）。")),
        node("2025-12-29", "sec", "k8_2", "SEC 8-K/A", B("8-K/A amending Item 1.05 (after the close)", "修订 Item 1.05 的 8-K/A（收盘后）"),
             B("Data saved from about 3,000 accounts and deleted; a voucher programme of about $1.2 billion. CPNG −1.4% on 30 December (XLY −0.4%).",
               "约 3,000 个账户的数据被保存后删除；约 12 亿美元的代金券计划。12月30日 CPNG 下跌 1.4%（XLY −0.4%）。")),
        node("2026-02-26", "earn", "e_q4", "SEC 8-K Ex. 99.1", B("Q4 2025 results and 10-K (after the close)", "2025 年四季度业绩及 10-K（收盘后）"),
             B("The release says the incident hurt fourth-quarter revenue growth, active customers and profitability from December. CPNG +2.0% on 27 February (XLY −0.2%).",
               "新闻稿称事件影响了四季度营收增长、活跃客户数，并从 12 月起影响盈利。2月27日 CPNG 上涨 2.0%（XLY −0.2%）。")),
        node("2026-05-05", "earn", "e_q1", "SEC 8-K Ex. 99.1", B("Q1 2026 results and 10-Q (after the close)", "2026 年一季度业绩及 10-Q（收盘后）"),
             B("The 10-Q ties slower customer growth and a higher cost of sales to the incident and the voucher programme. CPNG −13.8% on 6 May (SPY +1.4%, XLY +1.5%).",
               "10-Q 把客户增长放缓和销售成本上升归因于事件和代金券计划。5月6日 CPNG 下跌 13.8%（SPY +1.4%，XLY +1.5%）。"),
             "q260505", "SEC 10-Q"),
    ],
    ex=dict(
        title=B("Most of the fall came between the Korean disclosure and the 8-K: −17.6% in the 2½ weeks before the filing; the 8-K and 8-K/A days moved 2.0% and 1.4%",
                "大部分跌幅出现在韩国公开和 8-K 之间：申报前两周半下跌 17.6%；8-K 和 8-K/A 后一天分别变动 2.0% 和 1.4%"),
        src=exsrc("16 Dec 2025", "2025年12月16日", "XLY", "SEC EDGAR, Reuters, Bloomberg", "SEC EDGAR、路透社、彭博社", after_close=True)),
    story=dict(
        h=B("The market heard about it in Korea first", "市场先从韩国得知"),
        ps=[
            B("Coupang notified customers at the end of November, according to the 8-K/A. Reuters (Hyunjoo Jin and Joyce Lee) reported the shares down 6.5% in morning trading on 1 December; CPNG closed 5.4% lower. From the close on 28 November to the eve of the 8-K on 16 December it lost 17.6%, while the consumer-discretionary ETF rose 3.1%; the window includes the resignation of the Korean subsidiary’s chief executive on 10 December (−3.2%). <a data-src='rt_cpng'></a> <a data-src='k8_2'></a> <a data-src='k8_1'></a>",
              "据 8-K/A，Coupang 于 11 月底通知客户。路透社（Hyunjoo Jin、Joyce Lee）报道 12月1日 早盘下跌 6.5%；CPNG 收盘下跌 5.4%。从 11月28日 收盘到 12月16日 8-K 前夕，累计下跌 17.6%，同期可选消费 ETF 上涨 3.1%；其间韩国子公司首席执行官于 12月10日 辞职（当天 −3.2%）。 <a data-src='rt_cpng'></a> <a data-src='k8_2'></a> <a data-src='k8_1'></a>"),
            B("The SEC filings themselves moved the price little: −2.0% after the 8-K (SPY −1.1%) and −1.4% after the 8-K/A. The largest later falls came on 5 February 2026 (−13.7%, with no company filing that day) and after the first-quarter results on 6 May (−13.8%), when the 10-Q tied slower customer growth to the incident. On 11 February Reuters (Heekyong Yang and Hyunjoo Jin) reported that Korea’s science ministry had blamed management failures. From 16 December to 10 June CPNG lost 34.8%, against +7.5% for SPY and −6.6% for XLY. <a data-src='e_q1'></a> <a data-src='q260505'></a> <a data-src='rt_cpng2'></a>",
              "SEC 申报本身对股价影响不大：8-K 后 −2.0%（SPY −1.1%），8-K/A 后 −1.4%。之后最大的跌幅出现在 2026年2月5日（−13.7%，当天公司没有申报）和 5月6日 一季度业绩后（−13.8%），10-Q 把客户增长放缓归因于事件。2月11日 路透社（Heekyong Yang、Hyunjoo Jin）报道，韩国科学部把事件归咎于管理失误。从 12月16日 到 6月10日，CPNG 下跌 34.8%，SPY 上涨 7.5%，XLY 下跌 6.6%。 <a data-src='e_q1'></a> <a data-src='q260505'></a> <a data-src='rt_cpng2'></a>"),
            B("All moves are computed from daily adjusted closes (Tiingo). Reuters’ 6.5% for 1 December is a morning figure; the close was −5.4%. On the last day of the window, 10 June 2026, Korea’s privacy regulator announced a fine of about $278 million over the incident, reported by Bloomberg the next day; that reaction falls outside the chart. <a data-src='bb_cpng'></a>",
              "所有涨跌幅均按 Tiingo 的日调整收盘价计算。路透社报道的 12月1日 6.5% 是早盘数，收盘为 −5.4%。在窗口最后一天 2026年6月10日，韩国个人信息保护委员会宣布就事件罚款约 2.78 亿美元，彭博社次日报道；其股价反应不在图中。 <a data-src='bb_cpng'></a>"),
        ]),
    sources=[
        ("rt_cpng", "Reuters (Hyunjoo Jin, Joyce Lee), repost by Insurance Journal · 1 Dec 2025", "路透社（Hyunjoo Jin、Joyce Lee），Insurance Journal 转载 · 2025年12月1日"),
        ("rt_cpng2", "Reuters (Heekyong Yang, Hyunjoo Jin), repost by Claims Journal · 11 Feb 2026", "路透社（Heekyong Yang、Hyunjoo Jin），Claims Journal 转载 · 2026年2月11日"),
        ("bb_cpng", "Bloomberg (Jaehyun Eom, Shinhye Kang), repost by Claims Journal · 11 Jun 2026", "彭博社（Jaehyun Eom、Shinhye Kang），Claims Journal 转载 · 2026年6月11日"),
        ("e_q4", "8-K Ex. 99.1 (Q4 2025 results) · 26 Feb 2026", "8-K 附件 99.1（2025 年四季度业绩）· 2026年2月26日"),
        ("e_q1", "8-K Ex. 99.1 (Q1 2026 results) · 5 May 2026", "8-K 附件 99.1（2026 年一季度业绩）· 2026年5月5日"),
        ("q260505", "10-Q Q1 2026 · 5 May 2026", "10-Q 2026 年 Q1 · 2026年5月5日"),
    ],
)


def main(ids):
    b2.CASES.update(CASES)
    b2.WITH_COST.update(WITH_COST)
    b2.ABOUT = ABOUT
    b2.main(ids or list(CASES))


if __name__ == "__main__":
    main(sys.argv[1:])
