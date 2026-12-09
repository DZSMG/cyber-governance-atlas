"""python -I scripts/cases/build_price_batch4.py [ID ...]

Write data/cases/price_<T>.json for batch 4 (SYK, WST, STLN, NUTX, BSX, HPE). Same format and helpers as
build_price_batch2.py; merge with scripts/cases/merge_price.py <T>.
Figures from data/cases/price_stats_<T>.json (scripts/cases/price_stats.py).
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import build_price_batch2 as b2  # noqa: E402

B, node, exsrc, after_ps, ROOT = b2.B, b2.node, b2.exsrc, b2.after_ps, b2.ROOT
ABOUT = b2.ABOUT.replace("2026-12-08, batch 2", "2026-12-09, batch 4")

def short_window(src, n_after):
    """Label an incomplete window in the exhibit note (prices end on 8 Dec 2026, before 120 trading days)."""
    src["en"] = src["en"].replace("Window: 30 trading days before to 120 after.",
                                  f"Window: 30 trading days before to 120 after, but incomplete: data end on 8 Dec 2026, about {n_after} trading days after.")
    src["zh"] = src["zh"].replace("窗口：前 30 至后 120 个交易日。",
                                  f"窗口：前 30 至后 120 个交易日，但未满：数据截至 2026年12月8日，约为之后 {n_after} 个交易日。")
    assert "incomplete" in src["en"] and "未满" in src["zh"], src
    return src


# Cases whose page also carries a cost chart (deep module): price becomes C3.
WITH_COST = set()
CASES = {}

# ---------------------------------------------------------------- SYK
SK = "https://www.sec.gov/Archives/edgar/data/310764/"
CASES["SYK"] = dict(
    base="2026-04-09", peers=["SPY", "XLV"],
    src={
        "e_q1": SK + "000031076426000025/sykex991earningsq12026.htm",
        "e_q2": SK + "000031076426000048/sykex991earningsq22026.htm",
        "bb_syk": "https://www.insurancejournal.com/news/national/2026/03/12/861563.htm",
        "bb_bsx": "https://news.bgov.com/health-law-and-business/boston-scientific-unlikely-to-meet-forecasts-after-cyber-attack",
    },
    nodes=[
        node("2026-03-11", "sec", "x8_3", "SEC 8-K", B("Item 8.01 8-K (after the close)", "Item 8.01 8-K（收盘后提交）"),
             B("The disruption was public during the day; the Item 8.01 8-K followed after the close: a global disruption to the Microsoft environment, no indication of ransomware or malware, materiality not yet determined. Bloomberg reported the shares down 3.6% that day; SYK closed −3.6% (SPY −0.1%, XLV −0.2%) and fell 2.5% on 12 March (XLV −1.8%).",
               "中断在白天已经公开；收盘后提交 Item 8.01 8-K：微软环境全球性中断，没有勒索软件或恶意软件迹象，重大性尚未确定。彭博社报道当天股价下跌 3.6%；SYK 收盘下跌 3.6%（SPY −0.1%，XLV −0.2%），3月12日 再跌 2.5%（XLV −1.8%）。"),
             "bb_syk", "Bloomberg"),
        node("2026-03-23", "sec", "x8_1", "SEC 8-K", B("Item 7.01 update (before the open)", "Item 7.01 更新（开盘前）"),
             B("Furnished before the open: investigation with Palo Alto Networks’ Unit 42; the actor used a malicious file that could not spread; no malicious activity towards customers found. SYK −0.9% (SPY +1.1%, XLV flat).",
               "开盘前提供：与 Palo Alto Networks Unit 42 共同调查；攻击者使用了无法扩散的恶意文件；未发现针对客户的恶意活动。SYK 下跌 0.9%（SPY +1.1%，XLV 持平）。")),
        node("2026-04-09", "sec", "k8_1", "SEC 8-K/A", B("8-K/A under Item 1.05 (after the close)", "按 Item 1.05 提交的 8-K/A（收盘后）"),
             B("Filed after the close, 29 days after the incident: material impact on operations and first-quarter 2026 results, not on full-year guidance; fully operational again. SYK flat on 10 April (SPY −0.1%, XLV −1.4%).",
               "收盘后提交，距事件 29 天：对运营和 2026 年一季度业绩有重大影响，对全年指引没有；已全面恢复运营。4月10日 SYK 持平（SPY −0.1%，XLV −1.4%）。")),
        node("2026-04-30", "earn", "e_q1", "SEC 8-K Ex. 99.1", B("Q1 2026 results (after the close)", "2026 年一季度业绩（收盘后）"),
             B("Released after the close: organic sales +2.4%, adjusted operating margin down 180 bps, adjusted EPS −8.5%; full-year guidance kept; the chief executive spoke of recovering from the cyber incident. SYK −6.5% on 1 May (SPY +0.3%, XLV −0.6%).",
               "收盘后发布：内生销售增长 2.4%，调整后营业利润率下降 180 个基点，调整后每股收益下降 8.5%；维持全年指引；首席执行官提到从网络事件中恢复。5月1日 SYK 下跌 6.5%（SPY +0.3%，XLV −0.6%）。")),
        node("2026-07-30", "earn", "e_q2", "SEC 8-K Ex. 99.1", B("Q2 2026 results (after the close)", "2026 年二季度业绩（收盘后）"),
             B("Released after the close: organic sales +9.0%, adjusted EPS +17.9%, guidance narrowed. SYK −6.4% on 31 July (SPY +0.7%, XLV −0.6%).",
               "收盘后发布：内生销售增长 9.0%，调整后每股收益增长 17.9%，收窄全年指引。7月31日 SYK 下跌 6.4%（SPY +0.7%，XLV −0.6%）。")),
    ],
    ex=dict(
        title=B("SYK fell 3.6% the day the disruption became public and 2.5% the next; the Item 1.05 amendment left it flat, and the larger falls came with results",
                "中断公开当天 SYK 下跌 3.6%，次日下跌 2.5%；Item 1.05 修订申报后股价持平，更大的跌幅出现在业绩日"),
        src=exsrc("9 Apr 2026", "2026年4月9日", "XLV", "SEC EDGAR, Bloomberg", "SEC EDGAR、彭博社", after_close=True)),
    story=dict(
        h=B("The market reacted to the outage, not to the materiality filing", "市场对停运作出反应，而不是对重大性申报"),
        ps=[
            B("The disruption began early on Wednesday 11 March and was reported during the day; Bloomberg (Patrick Howell O’Neill and Ryan Gallagher) said the shares fell 3.6% to $345.78. SYK closed 3.6% lower while SPY and the health-care ETF were nearly flat; the Item 8.01 8-K came after the close, and the shares lost another 2.5% on 12 March (XLV −1.8%). <a data-src='bb_syk'></a> <a data-src='x8_3'></a>",
              "中断于 3月11日（周三）凌晨开始，并在白天被报道；彭博社（Patrick Howell O’Neill、Ryan Gallagher）报道股价下跌 3.6%，至 345.78 美元。SYK 收盘下跌 3.6%，SPY 和医疗保健 ETF 基本持平；Item 8.01 8-K 在收盘后提交，3月12日 再跌 2.5%（XLV −1.8%）。 <a data-src='bb_syk'></a> <a data-src='x8_3'></a>"),
            B("Over the outage weeks, from the close on 11 March to the close on 9 April, SYK lost 1.7% against −1.9% for XLV. The 8-K/A that called the incident material came after the close on 9 April; SYK was unchanged the next day while XLV fell 1.4%. The largest falls in the window came after results: −6.5% on 1 May, when first-quarter margins showed the idle production time, and −6.4% on 31 July, after a stronger second quarter. Both releases carried other news, so these falls are not attributed to the incident. From the close on 9 April to 30 September SYK lost 18.3%, against +12.7% for SPY and +13.7% for XLV. <a data-src='k8_1'></a> <a data-src='e_q1'></a> <a data-src='e_q2'></a>",
              "在停运几周内（3月11日收盘至 4月9日收盘），SYK 下跌 1.7%，XLV 下跌 1.9%。认定事件重大的 8-K/A 于 4月9日 收盘后提交；次日 SYK 持平，XLV 下跌 1.4%。窗口内最大的跌幅出现在业绩之后：5月1日 −6.5%，一季度利润率反映了停产时间；7月31日 −6.4%，此时二季度业绩已经好转。两份新闻稿都包含其他消息，因此不把这些跌幅归因于事件。从 4月9日收盘到 9月30日，SYK 下跌 18.3%，SPY 上涨 12.7%，XLV 上涨 13.7%。 <a data-src='k8_1'></a> <a data-src='e_q1'></a> <a data-src='e_q2'></a>"),
            B("All moves are computed from daily adjusted closes (Tiingo). Bloomberg’s 3.6% for 11 March matches the close (−3.6%). The window’s single largest fall, −8.8% on 8 September, came on a day with no Stryker filing: that morning Boston Scientific said its own cyberattack would cost it its guidance, and Bloomberg (Anna Edney) reported that Stryker’s restoration of manufacturing was taking longer than expected; XLV fell 2.5%. <a data-src='bb_bsx'></a>",
              "所有涨跌幅均按 Tiingo 的日调整收盘价计算。彭博社报道的 3月11日 下跌 3.6% 与收盘（−3.6%）一致。窗口内单日最大跌幅是 9月8日 的 −8.8%，当天 Stryker 没有任何申报：当天上午 Boston Scientific 称自身遭受的网络攻击将使其无法达到指引，彭博社（Anna Edney）报道 Stryker 恢复生产所需时间比预期更长；XLV 下跌 2.5%。 <a data-src='bb_bsx'></a>"),
        ]),
    sources=[
        ("bb_syk", "Bloomberg (Patrick Howell O’Neill, Ryan Gallagher), repost by Insurance Journal · 12 Mar 2026", "彭博社（Patrick Howell O’Neill、Ryan Gallagher），Insurance Journal 转载 · 2026年3月12日"),
        ("bb_bsx", "Bloomberg (Anna Edney), Bloomberg Government · 8 Sep 2026", "彭博社（Anna Edney），Bloomberg Government · 2026年9月8日"),
        ("e_q1", "8-K Ex. 99.1 (Q1 2026 results) · 30 Apr 2026", "8-K 附件 99.1（2026 年一季度业绩）· 2026年4月30日"),
        ("e_q2", "8-K Ex. 99.1 (Q2 2026 results) · 30 Jul 2026", "8-K 附件 99.1（2026 年二季度业绩）· 2026年7月30日"),
    ],
)

# ---------------------------------------------------------------- WST
WP = "https://www.sec.gov/Archives/edgar/data/105770/"
CASES["WST"] = dict(
    base="2026-05-11", peers=["SPY", "XLV"],
    src={
        "e_q1": WP + "000010577026000047/exh991q12026earningsrelease.htm",
        "e_q2": WP + "000010577026000097/exh991q22026earningsrelease.htm",
        "e_q3": WP + "000010577026000118/exh991q32026earningsrelease.htm",
    },
    nodes=[
        node("2026-04-23", "earn", "e_q1", "SEC 8-K Ex. 99.1", B("Q1 2026 results (before the open)", "2026 年一季度业绩（开盘前）"),
             B("Released before the open, eleven days before the intrusion. WST +12.9% that day (SPY −0.4%, XLV −0.1%).",
               "开盘前发布，比入侵早十一天。当天 WST 上涨 12.9%（SPY −0.4%，XLV −0.1%）。")),
        node("2026-05-11", "sec", "k8_1", "SEC 8-K", B("Item 1.05 8-K (after the close)", "Item 1.05 8-K（收盘后提交）"),
             B("Filed after the close, seven days after detection: a “material cybersecurity attack” with data exfiltrated and systems encrypted; operations disrupted globally, restart under way; financial impact not determined. WST −1.1% on 11 May and −3.2% on 12 May (SPY −0.2%, XLV +2.0%).",
               "检测到入侵 7 天后、收盘后提交：“重大网络安全攻击”，数据被窃取，系统被加密；全球运营中断，正在恢复；财务影响尚未确定。WST 5月11日 下跌 1.1%，5月12日 下跌 3.2%（SPY −0.2%，XLV +2.0%）。")),
        node("2026-05-20", "sec", "k8_2", "SEC 8-K/A", B("8-K/A (after the close)", "8-K/A（收盘后提交）"),
             B("Filed after the close: fully operational at all sites; not reasonably likely to be material to second-quarter and full-year guidance. WST +3.5% on 21 May (SPY +0.2%, XLV +0.7%).",
               "收盘后提交：所有工厂全面恢复运营；不太可能对二季度和全年指引产生重大影响。5月21日 WST 上涨 3.5%（SPY +0.2%，XLV +0.7%）。")),
        node("2026-07-23", "earn", "e_q2", "SEC 8-K Ex. 99.1", B("Q2 2026 results (before the open)", "2026 年二季度业绩（开盘前）"),
             B("Released before the open with full-year guidance raised; the 10-Q filed that evening put the downtime’s revenue effect at about $7 million. WST −0.8% that day and −7.7% on 24 July (XLV +1.3%, +0.7%).",
               "开盘前发布，上调全年指引；当晚提交的 10-Q 估计停产影响营收约 700 万美元。当天 WST 下跌 0.8%，7月24日 下跌 7.7%（XLV +1.3%、+0.7%）。"),
             "q260723", "SEC 10-Q"),
        node("2026-10-29", "earn", "e_q3", "SEC 8-K Ex. 99.1", B("Q3 2026 results (before the open)", "2026 年三季度业绩（开盘前）"),
             B("Released before the open. WST +3.2% (SPY −0.4%, XLV +2.4%).",
               "开盘前发布。WST 上涨 3.2%（SPY −0.4%，XLV +2.4%）。")),
    ],
    ex=dict(
        title=B("WST rose 7.2% between detection and the Item 1.05 8-K, then fell 3.2% the day after it; the 8-K/A saying guidance was intact added 3.5%",
                "从发现入侵到 Item 1.05 8-K，WST 上涨 7.2%，8-K 次日下跌 3.2%；称指引不受影响的 8-K/A 后上涨 3.5%"),
        src=exsrc("11 May 2026", "2026年5月11日", "XLV", "SEC EDGAR", "SEC EDGAR", after_close=True)),
    story=dict(
        h=B("A small fall on the filing and a rebound on the amendment", "申报后小幅下跌，修订后反弹"),
        ps=[
            B("West detected the intrusion on Monday 4 May and took systems offline worldwide. Between the close on 1 May and the close on 11 May, before the 8-K was filed, WST rose 7.2% while the health-care ETF fell 1.5%. The 8-K came after the close on 11 May; the next day WST fell 3.2% as XLV rose 2.0%. The 8-K/A of 20 May, filed after the close, said all sites were running and guidance was not at risk; WST rose 3.5% the next day. <a data-src='k8_1'></a> <a data-src='k8_2'></a>",
              "West 于 5月4日（周一）发现入侵，并在全球范围内让系统下线。从 5月1日收盘到 5月11日收盘、8-K 提交之前，WST 上涨 7.2%，医疗保健 ETF 下跌 1.5%。8-K 于 5月11日 收盘后提交；次日 WST 下跌 3.2%，XLV 上涨 2.0%。5月20日 收盘后提交的 8-K/A 称所有工厂已恢复运营、指引不受影响；次日 WST 上涨 3.5%。 <a data-src='k8_1'></a> <a data-src='k8_2'></a>"),
            B("Second-quarter results on 23 July raised full-year guidance; the 10-Q filed that evening put the downtime at about $7 million of revenue and blamed it for a weaker West Vantage quarter. WST fell 0.8% that day and 7.7% on 24 July; the release carried other news, so the fall is not attributed to the incident. From the close on 11 May to 30 October WST gained 28.1%, against +2.7% for SPY and +30.3% for XLV. <a data-src='e_q2'></a> <a data-src='q260723'></a>",
              "7月23日 的二季度业绩上调了全年指引；当晚提交的 10-Q 估计停产影响营收约 700 万美元，并把 West Vantage 当季走弱归因于此。WST 当天下跌 0.8%，7月24日 下跌 7.7%；新闻稿包含其他消息，因此不把这一跌幅归因于事件。从 5月11日收盘到 10月30日，WST 上涨 28.1%，SPY 上涨 2.7%，XLV 上涨 30.3%。 <a data-src='e_q2'></a> <a data-src='q260723'></a>"),
            B("All moves are computed from daily adjusted closes (Tiingo). The press reports of the attack found online either give no share-price figure or could not be checked against a bylined repost from this project’s outlet list, so none is used.",
              "所有涨跌幅均按 Tiingo 的日调整收盘价计算。网上找到的事件报道要么没有股价数字，要么无法通过本项目名单内媒体的署名转载核对，因此都不采用。"),
        ]),
    sources=[
        ("e_q1", "8-K Ex. 99.1 (Q1 2026 results) · 23 Apr 2026", "8-K 附件 99.1（2026 年一季度业绩）· 2026年4月23日"),
        ("e_q2", "8-K Ex. 99.1 (Q2 2026 results) · 23 Jul 2026", "8-K 附件 99.1（2026 年二季度业绩）· 2026年7月23日"),
        ("e_q3", "8-K Ex. 99.1 (Q3 2026 results) · 29 Oct 2026", "8-K 附件 99.1（2026 年三季度业绩）· 2026年10月29日"),
    ],
)

# ---------------------------------------------------------------- STLN
SL = "https://www.sec.gov/Archives/edgar/data/1799191/"
CASES["STLN"] = dict(
    base="2026-05-22", peers=["SPY", "XLV"],
    src={
        "e_q1": SL + "000107997326000611/ex99x1.htm",
        "e_q2": SL + "000107997326001006/ex99x1.htm",
        "e_q3": SL + "000107997326001430/ex99x1.htm",
        "x_name": SL + "000107997326000997/toi_8k.htm",
    },
    nodes=[
        node("2026-05-07", "earn", "e_q1", "SEC 8-K Ex. 99.1", B("Q1 2026 results (after the close)", "2026 年一季度业绩（收盘后）"),
             B("Released after the close, two weeks before the vendor’s administrator called. STLN (then TOI) −1.7% on 8 May (SPY +0.8%, XLV −0.9%).",
               "收盘后发布，比供应商的管理方来电早两周。5月8日 STLN（当时代码 TOI）下跌 1.7%（SPY +0.8%，XLV −0.9%）。")),
        node("2026-05-22", "sec", "k8_1", "SEC 8-K", B("Item 1.05 8-K (after the close, Friday)", "Item 1.05 8-K（周五收盘后）"),
             B("Filed after the close on the Friday before Memorial Day, two days after Kroll’s notice: a vendor’s intruder reached company systems holding patient data; operations continued in all material respects; other material impact still being evaluated. Unchanged on 26 May, the next session (SPY +0.7%, XLV −0.9%); +0.4% on 27 May.",
               "在阵亡将士纪念日前的周五收盘后提交，距 Kroll 通知两天：供应商事件的入侵者进入了公司存有患者数据的系统；运营在所有重大方面继续；其他重大影响仍在评估。下一个交易日 5月26日 股价持平（SPY +0.7%，XLV −0.9%），5月27日 上涨 0.4%。")),
        node("2026-08-03", "conf", "x_name", "SEC 8-K", B("Renamed Starling Oncology; ticker TOI → STLN (before the open)", "更名为 Starling Oncology；代码 TOI → STLN（开盘前）"),
             B("Concurrent news, unrelated to the incident. STLN +5.6% that day (XLV −0.2%).",
               "同期其他消息，与事件无关。当天 STLN 上涨 5.6%（XLV −0.2%）。")),
        node("2026-08-06", "earn", "e_q2", "SEC 8-K Ex. 99.1", B("Q2 2026 results and raised outlook (after the close)", "2026 年二季度业绩并上调展望（收盘后）"),
             B("Released after the close; revenue and gross-profit guidance raised; no mention of the incident. STLN +28.5% on 7 August (XLV +0.8%).",
               "收盘后发布；上调营收和毛利指引；没有提到事件。8月7日 STLN 上涨 28.5%（XLV +0.8%）。")),
        node("2026-11-05", "earn", "e_q3", "SEC 8-K Ex. 99.1", B("Q3 2026 results (after the close)", "2026 年三季度业绩（收盘后）"),
             B("Released after the close; full-year revenue range narrowed to $650–660 million; no mention of the incident. STLN −46.0% on 6 November (XLV −0.1%).",
               "收盘后发布；全年营收区间收窄至 6.5 亿至 6.6 亿美元；没有提到事件。11月6日 STLN 下跌 46.0%（XLV −0.1%）。")),
    ],
    ex=dict(
        title=B("STLN did not move on the first session after the Item 1.05 8-K; its largest moves in the window came with results that did not mention the incident",
                "Item 1.05 8-K 后第一个交易日 STLN 持平；窗口内最大的波动出现在未提及事件的业绩日"),
        src=exsrc("22 May 2026", "2026年5月22日", "XLV", "SEC EDGAR", "SEC EDGAR", after_close=True)),
    story=dict(
        h=B("No visible reaction to the filing", "申报后没有明显反应"),
        ps=[
            B("Kroll told the company on Wednesday 20 May that the vendor’s intruder had reached its systems; the 8-K came after the close on Friday 22 May, before the Memorial Day weekend. STLN, still trading as TOI, closed unchanged on Tuesday 26 May, while SPY rose 0.7% and the health-care ETF fell 0.9%, and rose 0.4% on 27 May. <a data-src='k8_1'></a>",
              "Kroll 于 5月20日（周三）通知公司，供应商事件的入侵者进入了其系统；8-K 于 5月22日（周五）收盘后、阵亡将士纪念日长周末前提交。当时仍以 TOI 交易的 STLN 在 5月26日（周二）收盘持平，SPY 上涨 0.7%，医疗保健 ETF 下跌 0.9%；5月27日 上涨 0.4%。 <a data-src='k8_1'></a>"),
            B("The big moves came with results, and neither release mentions the incident: +28.5% on 7 August after a raised outlook, and −46.0% on 6 November after third-quarter results narrowed the revenue range. From the close on 22 May to 12 November STLN lost 18.3%, against +2.1% for SPY and +26.3% for XLV. <a data-src='e_q2'></a> <a data-src='e_q3'></a>",
              "大幅波动出现在业绩日，两份新闻稿都没有提到事件：8月7日 上调展望后上涨 28.5%，11月6日 三季度业绩收窄营收区间后下跌 46.0%。从 5月22日收盘到 11月12日，STLN 下跌 18.3%，SPY 上涨 2.1%，XLV 上涨 26.3%。 <a data-src='e_q2'></a> <a data-src='e_q3'></a>"),
            B("All moves are computed from daily adjusted closes (Tiingo), under the ticker STLN for the whole window (TOI until 3 August). The first, voluntary disclosure (Item 7.01, 6 November 2025) falls outside the chart. No report from this project’s outlet list was found.",
              "所有涨跌幅均按 Tiingo 的日调整收盘价计算，整个窗口使用 STLN 代码（8月3日 前为 TOI）。首次自愿披露（Item 7.01，2025年11月6日）不在图中。未找到本项目名单内媒体的报道。"),
        ]),
    sources=[
        ("x_name", "8-K (Item 7.01): name and ticker change · 3 Aug 2026", "8-K（Item 7.01）：更名及代码变更 · 2026年8月3日"),
        ("e_q1", "8-K Ex. 99.1 (Q1 2026 results) · 7 May 2026", "8-K 附件 99.1（2026 年一季度业绩）· 2026年5月7日"),
        ("e_q2", "8-K Ex. 99.1 (Q2 2026 results) · 6 Aug 2026", "8-K 附件 99.1（2026 年二季度业绩）· 2026年8月6日"),
        ("e_q3", "8-K Ex. 99.1 (Q3 2026 results) · 5 Nov 2026", "8-K 附件 99.1（2026 年三季度业绩）· 2026年11月5日"),
    ],
)

# ---------------------------------------------------------------- NUTX
NX = "https://www.sec.gov/Archives/edgar/data/1479681/"
CASES["NUTX"] = dict(
    base="2026-08-31", peers=["SPY", "XLV"],
    src={
        "e_q2": NX + "000162828026054274/nutx-20260630xexx99.htm",
        "e_q3": NX + "000162828026071003/nutx-20260930xexx99.htm",
        "x_nsa": NX + "000162828026056696/nutx-20260811.htm",
        "x_upd": NX + "000162828026061432/materiality_assessmentxupd.htm",
    },
    nodes=[
        node("2026-08-11", "conf", "x_nsa", "SEC 8-K", B("Appeals-court ruling on No Surprises Act rates", "上诉法院就《无意外账单法》费率作出裁决"),
             B("Concurrent news: the company reported a Fifth Circuit en banc decision on how insurers calculate the payment benchmark used in its arbitration claims. NUTX −15.7% that day, after +21.9% on 10 August (XLV −0.3%).",
               "同期其他消息：公司报告第五巡回上诉法院全院庭就保险公司计算其仲裁所用支付基准作出的裁决。当天 NUTX 下跌 15.7%，前一交易日 8月10日 上涨 21.9%（XLV −0.3%）。")),
        node("2026-08-24", "sec", "x8_1", "SEC 8-K", B("Item 8.01 8-K (after the close)", "Item 8.01 8-K（收盘后提交）"),
             B("Filed after the close: unauthorized activity on the network; some data accessed and exfiltrated; not reasonably likely to be material. NUTX +0.3% on 25 August and +4.2% on 26 August (XLV +0.3%, −1.0%).",
               "收盘后提交：网络上的未授权活动；部分数据被访问并窃取；不太可能重大。8月25日 NUTX 上涨 0.3%，8月26日 上涨 4.2%（XLV +0.3%、−1.0%）。")),
        node("2026-08-31", "sec", "k8_1", "SEC 8-K", B("Item 1.05 8-K (after the close)", "Item 1.05 8-K（收盘后提交）"),
             B("Filed after the close: patient, employee, provider and financial data exfiltrated; the intruder threatened to post it; a class action filed on 27 August; impact cannot yet be estimated. NUTX −0.8% on 1 September (SPY −0.7%, XLV +0.7%).",
               "收盘后提交：患者、员工、医生和财务数据被窃取；入侵者威胁公开数据；8月27日 已有集体诉讼；影响尚无法估计。9月1日 NUTX 下跌 0.8%（SPY −0.7%，XLV +0.7%）。")),
        node("2026-09-10", "sec", "x_upd", "SEC 8-K Ex. 99.1", B("Update: the data has been published", "更新：数据已被公开"),
             B("Press release (furnished on 11 September): the intruder has published the data on its website; materiality assessment unchanged. NUTX −1.3% on 10 September and +2.6% on 11 September (XLV −0.6%, −0.2%).",
               "新闻稿（9月11日 提交 SEC）：入侵者已在其网站公开数据；重大性评估不变。9月10日 NUTX 下跌 1.3%，9月11日 上涨 2.6%（XLV −0.6%、−0.2%）。")),
        node("2026-11-05", "earn", "e_q3", "SEC 8-K Ex. 99.1", B("Q3 2026 results (after the close)", "2026 年三季度业绩（收盘后）"),
             B("Released after the close; the 10-Q filed the same evening lists the class actions and keeps the materiality assessment unchanged. NUTX −6.8% on 6 November (XLV −0.1%).",
               "收盘后发布；同晚提交的 10-Q 列出了集体诉讼，重大性评估不变。11月6日 NUTX 下跌 6.8%（XLV −0.1%）。"),
             "q261105", "SEC 10-Q"),
    ],
    ex=dict(
        title=B("NUTX barely moved on either cyber filing (+0.3% and −0.8% the next day); its large moves in the window came with a court ruling and results",
                "两份网络事件申报后的次日 NUTX 几乎没有波动（+0.3% 和 −0.8%）；窗口内的大幅波动来自法院裁决和业绩"),
        src=short_window(exsrc("31 Aug 2026", "2026年8月31日", "XLV", "SEC EDGAR", "SEC EDGAR", after_close=True), 69)),
    story=dict(
        h=B("Two filings a week apart, little movement", "相隔一周的两份申报，股价变化不大"),
        ps=[
            B("Nutex filed an Item 8.01 8-K after the close on 24 August, saying data had been taken but that a material impact was not reasonably likely. NUTX rose 0.3% the next day and 4.2% the day after. The Item 1.05 8-K followed after the close on 31 August, adding a threat to publish the data and a class action; NUTX fell 0.8% on 1 September, close to SPY’s −0.7%, while the health-care ETF rose 0.7%. On 10 September the company said the data had been published; NUTX fell 1.3% that day. <a data-src='x8_1'></a> <a data-src='k8_1'></a> <a data-src='x_upd'></a>",
              "Nutex 于 8月24日 收盘后提交 Item 8.01 8-K，称数据被窃取，但不太可能产生重大影响。次日 NUTX 上涨 0.3%，再下一个交易日上涨 4.2%。Item 1.05 8-K 于 8月31日 收盘后提交，补充了入侵者威胁公开数据和一起集体诉讼；9月1日 NUTX 下跌 0.8%，与 SPY 的 −0.7% 接近，医疗保健 ETF 上涨 0.7%。9月10日 公司称数据已被公开；当天 NUTX 下跌 1.3%。 <a data-src='x8_1'></a> <a data-src='k8_1'></a> <a data-src='x_upd'></a>"),
            B("The larger moves were elsewhere: +21.9% on 10 August and −15.7% on 11 August, around a Fifth Circuit ruling on No Surprises Act payment rates that the company reported in its own 8-K, and −6.8% after third-quarter results on 6 November. From the close on 31 August to 8 December NUTX lost 19.0%, against −5.3% for SPY and +9.0% for XLV. <a data-src='x_nsa'></a> <a data-src='e_q3'></a>",
              "更大的波动来自别处：8月10日 +21.9%、8月11日 −15.7%，前后是公司自己用 8-K 报告的第五巡回法院关于《无意外账单法》支付费率的裁决；11月6日 三季度业绩后下跌 6.8%。从 8月31日收盘到 12月8日，NUTX 下跌 19.0%，SPY 下跌 5.3%，XLV 上涨 9.0%。 <a data-src='x_nsa'></a> <a data-src='e_q3'></a>"),
            B("All moves are computed from daily adjusted closes (Tiingo). The window is incomplete: the chart ends on 8 December 2026, about 70 trading days after the 8-K rather than 120. No report from this project’s outlet list was found; a ransomware group’s claim reported by security sites is not in the company’s filings and is not used.",
              "所有涨跌幅均按 Tiingo 的日调整收盘价计算。窗口未满：图截至 2026年12月8日，为 8-K 后约 70 个交易日，而不是 120 个。未找到本项目名单内媒体的报道；安全网站报道的勒索团伙声明不在公司申报中，不予采用。"),
        ]),
    sources=[
        ("x_nsa", "8-K (Item 8.01): Fifth Circuit decision in Texas Medical Association v. HHS · 13 Aug 2026", "8-K（Item 8.01）：第五巡回法院 Texas Medical Association v. HHS 案裁决 · 2026年8月13日"),
        ("x_upd", "8-K Ex. 99.1: update on the cybersecurity event · 10 Sep 2026 (filed 11 Sep)", "8-K 附件 99.1：网络安全事件更新 · 2026年9月10日（9月11日 提交）"),
        ("e_q2", "8-K Ex. 99.1 (Q2 2026 results) · 6 Aug 2026", "8-K 附件 99.1（2026 年二季度业绩）· 2026年8月6日"),
        ("e_q3", "8-K Ex. 99.1 (Q3 2026 results) · 5 Nov 2026", "8-K 附件 99.1（2026 年三季度业绩）· 2026年11月5日"),
    ],
)

# ---------------------------------------------------------------- BSX
BS = "https://www.sec.gov/Archives/edgar/data/885725/"
CASES["BSX"] = dict(
    base="2026-09-08", peers=["SPY", "XLV"],
    src={
        "e_q2": BS + "000088572526000051/q22026earningsrelease.htm",
        "e_q3": BS + "000088572526000066/earningsrelease_live.htm",
        "rt_bsx": "https://www.insurancejournal.com/news/east/2026/09/08/884346.htm",
        "bb_bsx": "https://news.bgov.com/health-law-and-business/boston-scientific-unlikely-to-meet-forecasts-after-cyber-attack",
    },
    nodes=[
        node("2026-07-29", "earn", "e_q2", "SEC 8-K Ex. 99.1", B("Q2 2026 results and guidance (before the open)", "2026 年二季度业绩及指引（开盘前）"),
             B("Released before the open, four weeks before the incident; the third-quarter and full-year guidance that the Item 1.05 8-K later said would be missed. BSX flat that day (SPY −1.5%, XLV −0.6%).",
               "开盘前发布，比事件早四周；Item 1.05 8-K 后来称无法达到的正是这次给出的三季度和全年指引。当天 BSX 持平（SPY −1.5%，XLV −0.6%）。")),
        node("2026-08-26", "sec", "x8_1", "SEC 8-K", B("Item 8.01 8-K (before the open)", "Item 8.01 8-K（开盘前提交）"),
             B("Filed before the open, the day after the incident was identified: a global disruption to operations, including order processing and shipping; materiality not yet determined. BSX −3.4% that day and −3.1% on 27 August (XLV −1.0%, −1.1%).",
               "发现事件次日开盘前提交：全球运营中断，包括订单处理和发货；重大性尚未确定。当天 BSX 下跌 3.4%，8月27日 再跌 3.1%（XLV −1.0%、−1.1%）。")),
        node("2026-09-08", "sec", "k8_1", "SEC 8-K", B("Item 1.05 8-K (before the open, after Labor Day)", "Item 1.05 8-K（劳动节后开盘前提交）"),
             B("Filed before the open: likely material to third-quarter and full-year 2026 results; the July guidance unlikely to be met; not material to long-term financial condition. Reuters reported the shares down 2.1% before the bell; BSX closed −5.9% (SPY −0.6%, XLV −2.5%).",
               "开盘前提交：很可能对 2026 年三季度和全年业绩重大；7 月的指引很可能无法达到；对长期财务状况不重大。路透社报道盘前下跌 2.1%；BSX 收盘下跌 5.9%（SPY −0.6%，XLV −2.5%）。"),
             "rt_bsx", "Reuters"),
        node("2026-10-28", "earn", "e_q3", "SEC 8-K Ex. 99.1", B("Q3 2026 results and lower guidance (before the open)", "2026 年三季度业绩及下调指引（开盘前）"),
             B("Released before the open: full-year organic growth now about 3.75%, fourth-quarter sales expected to decline; the chief executive cited the response to the incident. BSX −5.8% (SPY +0.3%, XLV +0.3%).",
               "开盘前发布：全年内生增长下调至约 3.75%，预计四季度销售下降；首席执行官提到对事件的应对。BSX 下跌 5.8%（SPY +0.3%，XLV +0.3%）。")),
    ],
    ex=dict(
        title=B("BSX fell 3.4% on the Item 8.01 filing and 5.9% on the Item 1.05 8-K that withdrew its guidance; the health-care ETF fell 2.5% the same day",
                "Item 8.01 申报当天 BSX 下跌 3.4%，撤回指引的 Item 1.05 8-K 当天下跌 5.9%；同日医疗保健 ETF 下跌 2.5%"),
        src=short_window(exsrc("8 Sep 2026", "2026年9月8日", "XLV", "SEC EDGAR, Reuters, Bloomberg", "SEC EDGAR、路透社、彭博社"), 64)),
    story=dict(
        h=B("Two filings, two falls, and a sector that fell with it", "两份申报、两次下跌，行业同日走弱"),
        ps=[
            B("Boston Scientific identified the incident on 25 August and filed an Item 8.01 8-K before the open the next day; BSX fell 3.4% that day and 3.1% on 27 August, against −1.0% and −1.1% for the health-care ETF. The Item 1.05 8-K came before the open on Tuesday 8 September, after the Labor Day weekend, and said the July guidance would probably be missed. Reuters (Siddhi Mahatole) reported the shares down 2.1% before the bell; BSX closed 5.9% lower. <a data-src='x8_1'></a> <a data-src='k8_1'></a> <a data-src='rt_bsx'></a>",
              "Boston Scientific 于 8月25日 发现事件，次日开盘前提交 Item 8.01 8-K；当天 BSX 下跌 3.4%，8月27日 再跌 3.1%，医疗保健 ETF 分别下跌 1.0% 和 1.1%。Item 1.05 8-K 于劳动节长周末后的 9月8日（周二）开盘前提交，称 7 月的指引很可能无法达到。路透社（Siddhi Mahatole）报道盘前下跌 2.1%；BSX 收盘下跌 5.9%。 <a data-src='x8_1'></a> <a data-src='k8_1'></a> <a data-src='rt_bsx'></a>"),
            B("The sector fell too: XLV lost 2.5% that day, and Bloomberg (Anna Edney) reported that both Boston Scientific and Stryker fell as each dealt with the fallout of separate cyberattacks. Third-quarter results on 28 October cut the full-year outlook and BSX fell another 5.8%. From the close on 8 September to 8 December BSX lost 2.0%, against −5.2% for SPY and +11.2% for XLV; from the 8.01 filing (close on 25 August) it lost 11.6%. <a data-src='bb_bsx'></a> <a data-src='e_q3'></a>",
              "行业同日走弱：当天 XLV 下跌 2.5%，彭博社（Anna Edney）报道 Boston Scientific 和 Stryker 都因各自遭遇的网络攻击后果而下跌。10月28日 的三季度业绩下调了全年展望，BSX 再跌 5.8%。从 9月8日收盘到 12月8日，BSX 下跌 2.0%，SPY 下跌 5.2%，XLV 上涨 11.2%；从 8.01 申报算起（8月25日收盘）累计下跌 11.6%。 <a data-src='bb_bsx'></a> <a data-src='e_q3'></a>"),
            B("All moves are computed from daily adjusted closes (Tiingo). Reuters’ 2.1% for 8 September is premarket; the close was −5.9%. The window is incomplete: the chart ends on 8 December 2026, about 64 trading days after the 8-K rather than 120.",
              "所有涨跌幅均按 Tiingo 的日调整收盘价计算。路透社报道的 9月8日 2.1% 是盘前数，收盘为 −5.9%。窗口未满：图截至 2026年12月8日，为 8-K 后约 64 个交易日，而不是 120 个。"),
        ]),
    sources=[
        ("rt_bsx", "Reuters (Siddhi Mahatole), repost by Insurance Journal · 8 Sep 2026", "路透社（Siddhi Mahatole），Insurance Journal 转载 · 2026年9月8日"),
        ("bb_bsx", "Bloomberg (Anna Edney), Bloomberg Government · 8 Sep 2026", "彭博社（Anna Edney），Bloomberg Government · 2026年9月8日"),
        ("e_q2", "8-K Ex. 99.1 (Q2 2026 results) · 29 Jul 2026", "8-K 附件 99.1（2026 年二季度业绩）· 2026年7月29日"),
        ("e_q3", "8-K Ex. 99.1 (Q3 2026 results) · 28 Oct 2026", "8-K 附件 99.1（2026 年三季度业绩）· 2026年10月28日"),
    ],
)

# ---------------------------------------------------------------- HPE
HP = "https://www.sec.gov/Archives/edgar/data/1645590/"
CASES["HPE"] = dict(
    base="2024-01-24", peers=["SPY", "XLK"],
    src={
        "x_jnpr": HP + "000114036124001613/ny20018436x1_8k.htm",
        "x_msft": "https://www.sec.gov/Archives/edgar/data/789019/000119312524011295/d708866d8k.htm",
        "e_q1": HP + "000164559024000058/ex-991x2292024x8k.htm",
        "e_q2": HP + "000164559024000090/ex-991x642024x8k.htm",
        "c_sec": "https://www.sec.gov/Archives/edgar/data/1645590/000000000024006387/filename1.pdf",
    },
    nodes=[
        node("2024-01-10", "conf", "x_jnpr", "SEC 8-K", B("Agreement to buy Juniper Networks (8-K before the open)", "收购 Juniper Networks 协议（开盘前 8-K）"),
             B("Concurrent news, unrelated to the incident: the deal was reported on 9 January, when HPE fell 8.9% (XLK +0.2%); the 8-K came before the open on 10 January (HPE +1.8%).",
               "同期其他消息，与事件无关：交易于 1月9日 见报，当天 HPE 下跌 8.9%（XLK +0.2%）；8-K 于 1月10日 开盘前提交（HPE +1.8%）。")),
        node("2024-01-22", "conf", "x_msft", "SEC 8-K (Microsoft)", B("Microsoft’s Item 1.05 8-K on the same actor (first session after)", "微软就同一攻击者提交 Item 1.05 8-K（之后首个交易日）"),
             B("Concurrent news: Microsoft filed an Item 1.05 8-K after the close on Friday 19 January about Midnight Blizzard; HPE later cited it in its reply to the SEC. HPE +0.9% on 22 January (XLK +0.4%).",
               "同期其他消息：微软于 1月19日（周五）收盘后就 Midnight Blizzard 提交 Item 1.05 8-K；HPE 后来在回复 SEC 时引用了这份申报。1月22日 HPE 上涨 0.9%（XLK +0.4%）。")),
        node("2024-01-24", "sec", "k8_1", "SEC 8-K", B("Item 1.05 8-K (after the close)", "Item 1.05 8-K（收盘后提交）"),
             B("Filed after the close, 43 days after notice: a suspected nation-state actor in the cloud email since May 2023; no material impact on operations; financial impact not determined. HPE +1.0% on 25 January (SPY +0.5%, XLK +0.4%).",
               "收盘后提交，距接到通知 43 天：疑似国家级攻击者自 2023 年 5 月起进入云邮箱；对运营没有重大影响；财务影响尚未确定。1月25日 HPE 上涨 1.0%（SPY +0.5%，XLK +0.4%）。")),
        node("2024-02-29", "earn", "e_q1", "SEC 8-K Ex. 99.1", B("Q1 fiscal 2024 results (after the close)", "2024 财年一季度业绩（收盘后）"),
             B("Released after the close; the 10-Q filed on 5 March cites the incident as an example in its risk factors. HPE +2.2% on 1 March (XLK +1.8%).",
               "收盘后发布；3月5日 提交的 10-Q 在风险因素中把事件作为例子。3月1日 HPE 上涨 2.2%（XLK +1.8%）。")),
        node("2024-06-04", "earn", "e_q2", "SEC 8-K Ex. 99.1", B("Q2 fiscal 2024 results (after the close)", "2024 财年二季度业绩（收盘后）"),
             B("Released after the close, the same day the SEC staff asked why HPE had used Item 1.05; the letter was not public until later. HPE +10.7% on 5 June (XLK +2.2%).",
               "收盘后发布；同一天 SEC 工作人员来函询问 HPE 为何按 Item 1.05 申报，该函之后才公开。6月5日 HPE 上涨 10.7%（XLK +2.2%）。"),
             "c_sec", "SEC staff letter"),
    ],
    ex=dict(
        title=B("HPE rose 1.0% the day after the Item 1.05 8-K; its largest fall in the window came two weeks earlier, with the Juniper deal",
                "Item 1.05 8-K 次日 HPE 上涨 1.0%；窗口内最大跌幅出现在两周前的 Juniper 收购消息"),
        src=exsrc("24 Jan 2024", "2024年1月24日", "XLK", "SEC EDGAR", "SEC EDGAR", after_close=True)),
    story=dict(
        h=B("No visible reaction to the filing", "申报后没有明显反应"),
        ps=[
            B("HPE was notified on 12 December 2023 and filed the 8-K after the close on 24 January 2024, three trading days after Microsoft’s filing about the same actor. Between notice and filing HPE lost 4.7% while the technology ETF rose 8.2%, but most of that gap came on 9 January (−8.9%), when the Juniper deal was reported. The day after the 8-K HPE rose 1.0%, against +0.4% for XLK. <a data-src='k8_1'></a> <a data-src='x_msft'></a> <a data-src='x_jnpr'></a>",
              "HPE 于 2023年12月12日 接到通知，2024年1月24日 收盘后提交 8-K，比微软就同一攻击者的申报晚三个交易日。从接到通知到申报，HPE 下跌 4.7%，科技 ETF 上涨 8.2%，但差距大部分来自 1月9日（−8.9%），即 Juniper 交易见报当天。8-K 次日 HPE 上涨 1.0%，XLK 上涨 0.4%。 <a data-src='k8_1'></a> <a data-src='x_msft'></a> <a data-src='x_jnpr'></a>"),
            B("The larger later moves were not tied to the incident in any filing: +10.2% on 4 March and +10.7% on 5 June, the day after second-quarter results. From the close on 24 January to 17 July 2024 HPE gained 33.8%, against +15.5% for SPY and +10.8% for XLK. <a data-src='e_q1'></a> <a data-src='e_q2'></a>",
              "之后较大的波动在任何申报中都没有与事件挂钩：3月4日 +10.2%，6月5日（二季度业绩次日）+10.7%。从 1月24日收盘到 2024年7月17日，HPE 上涨 33.8%，SPY 上涨 15.5%，XLK 上涨 10.8%。 <a data-src='e_q1'></a> <a data-src='e_q2'></a>"),
            B("All moves are computed from daily adjusted closes (Tiingo). The 4 March rise came on a day with no HPE filing. Wire reports of the hack found online either give no share-price figure or carry no reporter byline, so none is used.",
              "所有涨跌幅均按 Tiingo 的日调整收盘价计算。3月4日 的上涨当天 HPE 没有申报。网上找到的通讯社报道要么没有股价数字，要么没有记者署名，因此都不采用。"),
        ]),
    sources=[
        ("x_msft", "Microsoft 8-K (Item 1.05) on Midnight Blizzard · 19 Jan 2024", "微软 8-K（Item 1.05），关于 Midnight Blizzard · 2024年1月19日"),
        ("x_jnpr", "8-K: agreement to acquire Juniper Networks · 10 Jan 2024", "8-K：收购 Juniper Networks 协议 · 2024年1月10日"),
        ("e_q1", "8-K Ex. 99.1 (Q1 fiscal 2024 results) · 29 Feb 2024", "8-K 附件 99.1（2024 财年一季度业绩）· 2024年2月29日"),
        ("e_q2", "8-K Ex. 99.1 (Q2 fiscal 2024 results) · 4 Jun 2024", "8-K 附件 99.1（2024 财年二季度业绩）· 2024年6月4日"),
    ],
)


def main(ids):
    b2.CASES.update(CASES)
    b2.WITH_COST.update(WITH_COST)
    b2.ABOUT = ABOUT
    b2.main(ids or list(CASES))


if __name__ == "__main__":
    main(sys.argv[1:])
