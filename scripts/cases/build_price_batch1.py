"""python -I scripts/cases/build_price_batch1.py`n`nWrite data/cases/price_<T>.json for batch 1 (CNDT, T, VFC, FAF, MSFT, SSB). Figures from data/cases/price_stats_<T>.json."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SEC = "https://www.sec.gov/Archives/edgar/data/"
ABOUT = ("Share-price module content for the {t} case page (2026-12-08, batch 1). Merged into web/data/cases/{t}.json by "
         "scripts/cases/merge_price.py. Moves computed from Tiingo daily adjusted closes (scripts/cases/price_stats.py -> "
         "data/cases/price_stats_{t}.json); filing times from EDGAR acceptance timestamps. Concurrent news is kind=conf and is "
         "not attributed to the incident; press figures are quoted only from the linked sources, differences noted.")
SECTOR = {"XLI": ("industrials ETF", "工业 ETF"), "XLC": ("communication-services ETF", "通信服务 ETF"),
          "XLY": ("consumer-discretionary ETF", "可选消费 ETF"), "XLF": ("financials ETF", "金融 ETF"),
          "XLK": ("technology ETF", "科技 ETF")}
NOTES = {
    "en": "Facts come from the linked filings and dated news reports. Share prices are descriptive context only: no abnormal returns or statistical tests. Filing times are EDGAR acceptance times.",
    "zh": "事实来自所链接的申报文件和有日期的新闻报道。股价仅作描述性背景，不计算超额收益，不做统计检验。申报时间按 EDGAR 受理时间。",
}


def B(en, zh):
    return {"en": en, "zh": zh}


def node(d, kind, src, by, label, note, src2=None, by2=None):
    n = {"d": d, "kind": kind, "src": src, "by": by, "label": label, "note": note}
    if src2:
        n.update(src2=src2, by2=by2)
    return n


def exsrc(base_en, base_zh, etf, outlets_en, outlets_zh, after_close=False):
    en_name, zh_name = SECTOR[etf]
    ac_en = " (the 8-K was filed after that close)" if after_close else ""
    ac_zh = "（8-K 在当日收盘后提交）" if after_close else ""
    return B(
        f"Prices: Tiingo, daily adjusted close, rebased to 100 at the close on {base_en}{ac_en}; SPY = S&amp;P 500 ETF, {etf} = {en_name}. "
        f"Window: 30 trading days before to 120 after. Events: {outlets_en}; each marker links to its source. Descriptive only; no abnormal returns.",
        f"股价：Tiingo 日调整收盘价，以 {base_zh}收盘为 100{ac_zh}；SPY 为标普 500 ETF，{etf} 为{zh_name}。"
        f"窗口：前 30 至后 120 个交易日。事件：{outlets_zh}；每个标记都链接到出处。仅作描述，不计算超额收益。")


def after_ps(has_conf=True, ex="C2"):
    # ex: the price exhibit's number on the page (C2 without a cost chart, C3 with one).
    if not has_conf:
        return [B(f"Dated events in Exhibit {ex} (numbers match the chart):", f"图表 {ex} 中的事件（编号与图中一致）：")]
    return [B(f"Dated events in Exhibit {ex} (numbers match the chart; grey rings are concurrent news):",
              f"图表 {ex} 中的事件（编号与图中一致；灰色空心圈为同期其他消息）：")]


# Cases whose page also carries a cost chart (deep module, scripts/cases/build_deep_batch1.py): price becomes C3.
WITH_COST = {"CNDT", "SSB"}


def src_label(en, zh):
    return {"en": en, "zh": zh}


CASES = {}

# ---------------------------------------------------------------- CNDT
CASES["CNDT"] = dict(
    base="2025-04-14", peers=["SPY", "XLI"],
    src={
        "e_q1": SEC + "1677703/000167770325000075/cndtq12025ex991-pressrelea.htm",
        "e_q2": SEC + "1677703/000167770325000125/cndtq22025ex991-pressrelea.htm",
        "x_buy": SEC + "1677703/000167770325000095/cndt-20250520.htm",
        "x_chair": SEC + "1677703/000167770325000103/cndt-20250625.htm",
        "x_credit": SEC + "1677703/000167770325000130/cndt-20250826.htm",
        "ap_tariff": "https://www.pbs.org/newshour/economy/u-s-stocks-shoot-to-historic-gains-after-trump-pauses-most-of-his-tariffs",
    },
    nodes=[
        node("2025-04-09", "conf", "ap_tariff", "AP", B("Tariff pause: market rally", "暂停关税：大盘反弹"),
             B("AP reported the S&amp;P 500 up 9.5% after most new tariffs were paused; SPY closed +10.5% and XLI +8.9%, CNDT +1.4%. Concurrent news, not part of the incident.",
               "美联社报道，多数新关税暂停后标普 500 上涨 9.5%；当日 SPY 收涨 10.5%，XLI 收涨 8.9%，CNDT 收涨 1.4%。属同期消息，与网络事件无关。")),
        node("2025-04-14", "sec", "k8_1", "SEC 8-K", B("Item 1.05 8-K (after the close)", "Item 1.05 8-K（收盘后提交）"),
             B("Filed after the close; material notification expenses incurred and accrued, no figure. CNDT had closed +3.9% that day; on 15 April it fell 2.8% (SPY −0.3%, XLI −0.5%).",
               "收盘后提交；称已发生并计提重大的通知费用，未给数字。当日 CNDT 收涨 3.9%；4月15日下跌 2.8%（SPY −0.3%，XLI −0.5%）。")),
        node("2025-05-07", "earn", "e_q1", "SEC 8-K Ex. 99.1", B("Q1 results: $25m cyber costs", "一季度业绩：网络事件成本 2,500 万美元"),
             B("Released before the open with the 10-Q: $25 million of “direct response costs – cyber event” in the quarter. CNDT −3.4% that day (SPY +0.4%), +11.1% on 8 May, a day with no Conduent filing.",
               "开盘前与 10-Q 一同发布：当季“直接应对成本——网络事件”2,500 万美元。当日 CNDT 下跌 3.4%（SPY +0.4%）；5月8日上涨 11.1%，当天 Conduent 没有申报。"),
             "q250507", "SEC 10-Q"),
        node("2025-05-27", "ev", "x_buy", "SEC 8-K", B("8-K: $50m buyback", "8-K：5,000 万美元回购"),
             B("Board authorised a three-year buyback of up to $50 million on 20 May; the 8-K was filed after the close on 27 May. On 23 May, before it, CNDT fell 9.2% with no company filing.",
               "董事会于 5月20日批准最多 5,000 万美元、为期三年的回购；8-K 于 5月27日收盘后提交。此前 5月23日 CNDT 下跌 9.2%，当天没有公司申报。")),
        node("2025-06-26", "ev", "x_chair", "SEC 8-K", B("New board chair", "更换董事会主席"),
             B("Harsha V. Agadi succeeded Scott Letier as chair (board refreshment). CNDT +3.5% that day (XLI +1.1%).",
               "Harsha V. Agadi 接替 Scott Letier 任董事会主席（董事会例行更替）。当日 CNDT 上涨 3.5%（XLI +1.1%）。")),
        node("2025-08-06", "earn", "e_q2", "SEC 8-K Ex. 99.1", B("Q2 results: no new cyber cost", "二季度业绩：无新增网络事件成本"),
             B("The “direct response costs – cyber event” line was zero for the quarter ($25 million for the half-year). CNDT −0.4% that day.",
               "“直接应对成本——网络事件”一行当季为零（上半年合计 2,500 万美元）。当日 CNDT 下跌 0.4%。")),
        node("2025-08-27", "ev", "x_credit", "SEC 8-K", B("Credit agreement amended", "修订信贷协议"),
             B("Amendment No. 3 to the credit agreement, announced after the close. CNDT −1.8% the next day. Five days earlier, on 22 August, CNDT rose 10.7% with no company filing.",
               "收盘后公布信贷协议第 3 号修订。次日 CNDT 下跌 1.8%。此前 8月22日 CNDT 上涨 10.7%，当天没有公司申报。")),
    ],
    ex=dict(
        title=B("Most of Conduent’s fall came before the 8-K; the largest later moves fell on days without a company filing",
                "Conduent 的大部分跌幅出现在 8-K 之前；此后最大的几次波动都在没有公司申报的日子"),
        src=exsrc("14 Apr 2025", "2025年4月14日", "XLI", "SEC EDGAR and AP", "SEC EDGAR 和美联社", after_close=True)),
    story=dict(
        h=B("The cost figure came with the first-quarter results; the biggest moves came on days with no filing",
            "成本数字随一季度业绩公布；最大的波动出现在没有申报的日子"),
        ps=[
            B("The 8-K was filed after the close on 14 April, so the first trading reaction came on 15 April: CNDT fell 2.8%, against −0.3% for the S&amp;P 500 ETF and −0.5% for the industrials ETF. The 8-K said only that material notification expenses had been incurred and accrued. The figure, $25 million of direct response costs, came before the open on 7 May with the first-quarter results and 10-Q; CNDT fell 3.4% that day and rose 11.1% the next, when Conduent filed nothing. <a data-src='k8_1'></a> <a data-src='e_q1'></a> <a data-src='q250507'></a>",
              "8-K 于 4月14日收盘后提交，因此市场的第一个交易日反应在 4月15日：CNDT 下跌 2.8%，标普 500 ETF 下跌 0.3%，工业 ETF 下跌 0.5%。8-K 只说已发生并计提重大的通知费用。具体数字（直接应对成本 2,500 万美元）在 5月7日开盘前随一季度业绩和 10-Q 公布；当日 CNDT 下跌 3.4%，次日上涨 11.1%，而次日 Conduent 没有任何申报。 <a data-src='k8_1'></a> <a data-src='e_q1'></a> <a data-src='q250507'></a>"),
            B("The window opens during the April 2025 tariff sell-off. From 3 March to 14 April CNDT lost 36.7%, against −7.4% for SPY and −5.2% for XLI, so most of the fall came before the 8-K. On 9 April, when AP reported the S&amp;P 500 up 9.5% after most new tariffs were paused, CNDT rose only 1.4%. Other company news in the window: a $50 million buyback authorised on 20 May, a new board chair on 25 June and a credit-agreement amendment on 26 August. <a data-src='ap_tariff'></a> <a data-src='x_buy'></a> <a data-src='x_chair'></a> <a data-src='x_credit'></a>",
              "窗口开始时正值 2025 年 4 月的关税抛售。从 3月3日到 4月14日，CNDT 下跌 36.7%，SPY 下跌 7.4%，XLI 下跌 5.2%，即大部分跌幅出现在 8-K 之前。4月9日美联社报道多数新关税暂停、标普 500 上涨 9.5%，当日 CNDT 只涨 1.4%。窗口内的其他公司消息：5月20日批准 5,000 万美元回购，6月25日更换董事会主席，8月26日修订信贷协议。 <a data-src='ap_tariff'></a> <a data-src='x_buy'></a> <a data-src='x_chair'></a> <a data-src='x_credit'></a>"),
            B("None of these moves can be assigned to the incident alone. The three largest daily moves after the 8-K, +11.1% on 8 May, −9.2% on 23 May and +10.7% on 22 August, all came on days when Conduent filed nothing with the SEC. Over the whole window, from 14 April to 6 October, CNDT rose 28.8%, against 25.3% for SPY and 23.0% for XLI. These comparisons are descriptive only.",
              "这些波动都不能单独归因于网络事件。8-K 之后最大的三次单日波动（5月8日 +11.1%、5月23日 −9.2%、8月22日 +10.7%）都发生在 Conduent 没有向 SEC 申报的日子。整个窗口（4月14日至10月6日）CNDT 上涨 28.8%，SPY 上涨 25.3%，XLI 上涨 23.0%。以上对比仅作描述。"),
            B("All moves are computed from daily adjusted closes (Tiingo). I found no Reuters, AP, Bloomberg or CNBC report giving Conduent’s share move on the 8-K, so there is no press figure to compare.",
              "所有涨跌幅均按 Tiingo 的日调整收盘价计算。未找到路透社、美联社、彭博或 CNBC 对 8-K 当日 Conduent 股价的报道，因此没有媒体数字可供对照。"),
        ]),
    sources=[
        ("e_q1", "8-K Ex. 99.1 (Q1 2025 results) · 7 May 2025", "8-K 附件 99.1（2025 年一季度业绩）· 2025年5月7日"),
        ("e_q2", "8-K Ex. 99.1 (Q2 2025 results) · 6 Aug 2025", "8-K 附件 99.1（2025 年二季度业绩）· 2025年8月6日"),
        ("x_buy", "8-K (buyback) · 27 May 2025", "8-K（回购）· 2025年5月27日"),
        ("x_chair", "8-K (board chair) · 26 Jun 2025", "8-K（董事会主席）· 2025年6月26日"),
        ("x_credit", "8-K (credit agreement) · 27 Aug 2025", "8-K（信贷协议）· 2025年8月27日"),
        ("ap_tariff", "AP (via PBS) · 9 Apr 2025", "美联社（PBS 转载）· 2025年4月9日"),
    ],
)

# ---------------------------------------------------------------- T
CASES["T"] = dict(
    base="2024-07-12", peers=["SPY", "XLC"],
    src={
        "e_q2": SEC + "732717/000073271724000050/t-2q2024exhibit991.htm",
        "e_q3": SEC + "732717/000073271724000056/t3q2024exhibit991.htm",
        "x_aid": SEC + "732717/000073271724000062/ex991pressreleasedateddece.htm",
        "rt_t": "https://investing.com/news/stock-market-news/att-says-data-from-around-109-million-us-customer-accounts-illegally-downloaded-3517157",
        "ap_t": "https://www.news4jax.com/business/2024/07/12/att-2022-security-breach-hits-nearly-all-cellular-customers-and-landline-accounts-with-contact/",
        "bb_vz": "https://ca.finance.yahoo.com/news/verizon-revenue-misses-estimates-lower-135321977.html",
        "rt_aid": "https://ca.investing.com/news/stock-market-news/att-expects-over-18-billion-in-free-cash-flow-in-2027-driven-by-5g-fiber-expansion-3733581",
    },
    nodes=[
        node("2024-07-12", "sec", "k8_1", "SEC 8-K", B("Item 1.05 8-K (before the open)", "Item 1.05 8-K（开盘前提交）"),
             B("Call and text records of nearly all wireless customers (May–Oct 2022) downloaded; disclosure had been delayed under the national-security exception. Reuters put the shares down 1.2% in early trading; T closed −0.3% (SPY +0.6%, XLC −0.3%).",
               "几乎所有无线用户 2022 年 5–10 月的通话和短信记录被下载；披露曾依国家安全例外推迟。路透社报道早盘股价下跌 1.2%；当日 T 收跌 0.3%（SPY +0.6%，XLC −0.3%）。"),
             "rt_t", "Reuters"),
        node("2024-07-22", "conf", "bb_vz", "Bloomberg", B("Verizon results miss", "Verizon 业绩不及预期"),
             B("Bloomberg reported Verizon’s second-quarter revenue below estimates and its shares down as much as 7% that morning. T closed −3.0% while XLC rose 0.4%. Concurrent news, not part of the incident.",
               "彭博报道 Verizon 二季度营收低于预期，其股价早盘一度下跌 7%。当日 T 收跌 3.0%，XLC 上涨 0.4%。属同期消息，与网络事件无关。")),
        node("2024-07-24", "earn", "e_q2", "SEC 8-K Ex. 99.1", B("Q2 2024 results", "2024 年二季度业绩"),
             B("Released before the open; the release does not mention the incident. T +5.2% that day while SPY fell 2.3% and XLC 2.6%.",
               "开盘前发布；新闻稿未提及该事件。当日 T 上涨 5.2%，SPY 下跌 2.3%，XLC 下跌 2.6%。")),
        node("2024-07-25", "sec", "q240725", "SEC 10-Q", B("10-Q: incident as a risk-factor example", "10-Q：事件作为风险因素示例"),
             B("Filed after the close; cites the incident once, as an example in a cyber risk factor, with no cost figure. T −0.9% the next day (XLC +1.9%).",
               "收盘后提交；只在网络风险因素中把事件作为示例提及一次，没有成本数字。次日 T 下跌 0.9%（XLC +1.9%）。")),
        node("2024-10-23", "earn", "e_q3", "SEC 8-K Ex. 99.1", B("Q3 2024 results", "2024 年三季度业绩"),
             B("Released before the open. T +4.6% that day (SPY −0.9%, XLC −0.8%).",
               "开盘前发布。当日 T 上涨 4.6%（SPY −0.9%，XLC −0.8%）。")),
        node("2024-12-03", "ev", "x_aid", "SEC 8-K Ex. 99.1", B("Analyst &amp; Investor Day", "分析师与投资者日"),
             B("Targets for 2025–2027 and planned shareholder returns. Reuters reported the shares up more than 4% to their highest since May 2021; T closed +4.6% (XLC +0.8%).",
               "公布 2025–2027 年目标和股东回报计划。路透社报道股价上涨逾 4%，创 2021 年 5 月以来新高；当日 T 收涨 4.6%（XLC +0.8%）。"),
             "rt_aid", "Reuters"),
    ],
    ex=dict(
        title=B("AT&amp;T’s biggest gains in the window came with its own results and investor day, not with the Item 1.05 filing",
                "AT&amp;T 窗口内最大的涨幅出现在自己的业绩发布和投资者日，而不在 Item 1.05 申报日"),
        src=exsrc("12 Jul 2024", "2024年7月12日", "XLC", "SEC EDGAR, Reuters, AP and Bloomberg", "SEC EDGAR、路透社、美联社和彭博")),
    story=dict(
        h=B("The 8-K day was quiet; the largest moves came with results, a rival’s report and the investor day",
            "8-K 当日波动不大；最大的波动来自业绩、同业报告和投资者日"),
        ps=[
            B("The 8-K came out before the open on 12 July. Reuters reported the shares down 1.2% in early trading and AP that they fell slightly; at the close T was down 0.3%, while the S&amp;P 500 ETF rose 0.6% and the communication-services ETF fell 0.3%. T fell another 1.2% on 15 July. The 8-K gave no cost figure, and the later reports cite the incident only as a risk-factor example. <a data-src='k8_1'></a> <a data-src='rt_t'></a> <a data-src='ap_t'></a>",
              "8-K 于 7月12日开盘前发布。路透社报道早盘股价下跌 1.2%，美联社称小幅下跌；收盘时 T 下跌 0.3%，标普 500 ETF 上涨 0.6%，通信服务 ETF 下跌 0.3%。7月15日 T 又下跌 1.2%。8-K 没有给出成本数字，之后的定期报告也只把事件作为风险因素示例提及。 <a data-src='k8_1'></a> <a data-src='rt_t'></a> <a data-src='ap_t'></a>"),
            B("One piece of news in the same weeks is not part of the incident. On 22 July Bloomberg reported that Verizon’s revenue had missed estimates; T fell 3.0% that day while XLC rose 0.4%. From the close on 11 July to the eve of AT&amp;T’s own results on 23 July, T lost 3.5%, against −0.5% for SPY and −1.4% for XLC, over a span that includes that day. <a data-src='bb_vz'></a>",
              "同期有一条与网络事件无关的消息：7月22日彭博报道 Verizon 营收不及预期，当日 T 下跌 3.0%，XLC 上涨 0.4%。从 7月11日收盘到 AT&amp;T 自己发布业绩前一天（7月23日），T 下跌 3.5%，SPY 下跌 0.5%，XLC 下跌 1.4%，而这段时间包含上述一天。 <a data-src='bb_vz'></a>"),
            B("The three largest up days in the window were AT&amp;T’s own events: second-quarter results on 24 July (+5.2% while SPY fell 2.3%), third-quarter results on 23 October (+4.6%) and the investor day on 3 December (+4.6%). Over the whole window, from 12 July to 2 January, T rose 23.0%, against 5.1% for SPY and 13.3% for XLC. These comparisons are descriptive only. <a data-src='e_q2'></a> <a data-src='e_q3'></a> <a data-src='x_aid'></a>",
              "窗口内三个最大的上涨日都是 AT&amp;T 自己的事件：7月24日二季度业绩（+5.2%，同日 SPY 下跌 2.3%）、10月23日三季度业绩（+4.6%）和 12月3日投资者日（+4.6%）。整个窗口（7月12日至次年1月2日）T 上涨 23.0%，SPY 上涨 5.1%，XLC 上涨 13.3%。以上对比仅作描述。 <a data-src='e_q2'></a> <a data-src='e_q3'></a> <a data-src='x_aid'></a>"),
            B("All moves are computed from daily adjusted closes (Tiingo). Reuters’ −1.2% for 12 July was an early-trading figure; the close was −0.3%. Its “more than 4%” for 3 December agrees with the close (+4.6%). <a data-src='rt_aid'></a>",
              "所有涨跌幅均按 Tiingo 的日调整收盘价计算。路透社 7月12日的 −1.2% 是早盘数字，收盘为 −0.3%；12月3日“上涨逾 4%”与收盘值（+4.6%）一致。 <a data-src='rt_aid'></a>"),
        ]),
    sources=[
        ("e_q2", "8-K Ex. 99.1 (Q2 2024 results) · 24 Jul 2024", "8-K 附件 99.1（2024 年二季度业绩）· 2024年7月24日"),
        ("e_q3", "8-K Ex. 99.1 (Q3 2024 results) · 23 Oct 2024", "8-K 附件 99.1（2024 年三季度业绩）· 2024年10月23日"),
        ("x_aid", "8-K Ex. 99.1 (Analyst &amp; Investor Day) · 3 Dec 2024", "8-K 附件 99.1（分析师与投资者日）· 2024年12月3日"),
        ("rt_t", "Reuters · 12 Jul 2024", "路透社 · 2024年7月12日"),
        ("ap_t", "AP · 12 Jul 2024", "美联社 · 2024年7月12日"),
        ("bb_vz", "Bloomberg · 22 Jul 2024", "彭博 · 2024年7月22日"),
        ("rt_aid", "Reuters · 3 Dec 2024", "路透社 · 2024年12月3日"),
    ],
)

# ---------------------------------------------------------------- VFC
CASES["VFC"] = dict(
    base="2023-12-18", peers=["SPY", "XLY"],
    src={
        "e_q3": SEC + "103379/000115752324000175/a53892618_ex99.htm",
        "e_q4": SEC + "103379/000010337924000006/vfcq42024exhibit99.htm",
        "cnbc_vf": "https://www.cnbc.com/2023/12/18/vans-owner-vf-corp-shares-tumble-after-cyberattack.html",
        "rt_q3": "https://finance.yahoo.com/news/vans-sneaker-maker-misses-quarterly-215434190.html",
        "rt_eng": "https://investing.com/news/stock-market-news/exclusiveengaged-capital-gains-support-of-vf-heirs-to-shake-up-north-face-owner-3300129",
    },
    nodes=[
        node("2023-12-18", "sec", "k8_1", "SEC 8-K", B("Item 1.05 8-K (before the open)", "Item 1.05 8-K（开盘前提交）"),
             B("Systems encrypted and data stolen; a material impact on operations was reasonably likely to continue. VFC closed −7.8% (SPY +0.6%, XLY +0.6%); CNBC: “closed down more than 7%”.",
               "部分系统被加密、数据被窃取；对运营的重大影响合理可能持续。当日 VFC 收跌 7.8%（SPY +0.6%，XLY +0.6%）；CNBC 报道“收盘下跌逾 7%”。"),
             "cnbc_vf", "CNBC"),
        node("2024-01-18", "sec", "k8_2", "SEC 8-K/A", B("8-K/A: 35.5m consumers; impact over", "8-K/A：3,550 万消费者；影响已结束"),
             B("Filed after the close: operational impacts no longer ongoing and not material to financial results; data of about 35.5 million consumers stolen. VFC +2.6% the next day (SPY +1.3%, XLY +1.0%).",
               "收盘后提交：对运营的影响已不再持续，对财务结果不重大；约 3,550 万消费者的数据被窃取。次日 VFC 上涨 2.6%（SPY +1.3%，XLY +1.0%）。")),
        node("2024-02-06", "earn", "e_q3", "SEC 8-K Ex. 99.1", B("Q3 FY2024 results", "2024 财年三季度业绩"),
             B("Released after the close, with a strategic portfolio review. Reuters: results missed, the CFO would step down and the incident cut EPS by about 4–5 cents; shares −7% after hours. VFC closed −9.7% on 7 February (XLY +1.1%).",
               "收盘后发布，同时宣布战略组合评估。路透社：业绩不及预期、首席财务官将离任，事件使每股收益减少约 4–5 美分；盘后下跌约 7%。2月7日 VFC 收跌 9.7%（XLY +1.1%）。"),
             "rt_q3", "Reuters"),
        node("2024-02-07", "sec", "q240207", "SEC 10-Q", B("10-Q: not material to results", "10-Q：对财务结果不重大"),
             B("Repeats that the impacts are not material to financial condition and results; VF is seeking reimbursement from its cyber insurers. No cost figure.",
               "重申事件对财务状况和经营结果不重大；公司正向网络保险人索赔。没有成本数字。")),
        node("2024-02-12", "conf", "rt_eng", "Reuters", B("Report: heir backs activist", "报道：创始人后裔支持激进投资者"),
             B("Reuters reported that a great-grandson of VF’s founder backed Engaged Capital’s push for board seats (later corrected: he does not speak for his family). VFC +14.0%, XLY −0.1%. Concurrent news, not part of the incident.",
               "路透社报道 VF 创始人的曾孙支持 Engaged Capital 争取董事席位（后更正：他不代表家族）。当日 VFC 上涨 14.0%，XLY −0.1%。属同期消息，与网络事件无关。")),
        node("2024-05-22", "earn", "e_q4", "SEC 8-K Ex. 99.1", B("Q4 FY2024 results", "2024 财年四季度业绩"),
             B("Released after the close. VFC −2.9% the next day (XLY −1.6%).", "收盘后发布。次日 VFC 下跌 2.9%（XLY −1.6%）。")),
        node("2024-05-23", "sec", "k240523", "SEC 10-K", B("10-K FY2024", "2024 财年 10-K"),
             B("Repeats the facts of the incident and the insurance claims; no cost figure.", "重述事件经过和保险索赔；没有成本数字。")),
    ],
    ex=dict(
        title=B("VF fell 7.8% on the 8-K day; the larger moves that followed came with results and an activist report",
                "VF 在 8-K 当日下跌 7.8%；此后更大的波动来自业绩和激进投资者报道"),
        src=exsrc("18 Dec 2023", "2023年12月18日", "XLY", "SEC EDGAR, CNBC and Reuters", "SEC EDGAR、CNBC 和路透社")),
    story=dict(
        h=B("The 8-K day was the one clear move on the disclosure itself; later moves followed results and an activist campaign",
            "8-K 当日是披露本身唯一明显的一次波动；之后的波动跟随业绩和激进投资者"),
        ps=[
            B("The 8-K came out before the open on 18 December, the Monday after the attack was detected. VFC closed down 7.8%, while the S&amp;P 500 ETF and the consumer-discretionary ETF each rose 0.6%. After the 8-K/A of 18 January said the operational impact was over and not material to financial results, VFC rose 2.6% the next day (SPY +1.3%, XLY +1.0%). <a data-src='k8_1'></a> <a data-src='cnbc_vf'></a> <a data-src='k8_2'></a>",
              "8-K 于 12月18日（发现攻击后的周一）开盘前发布。当日 VFC 收跌 7.8%，标普 500 ETF 和可选消费 ETF 均上涨 0.6%。1月18日的 8-K/A 称对运营的影响已结束、对财务结果不重大，次日 VFC 上涨 2.6%（SPY +1.3%，XLY +1.0%）。 <a data-src='k8_1'></a> <a data-src='cnbc_vf'></a> <a data-src='k8_2'></a>"),
            B("The only figure came with the fiscal third-quarter results after the close on 6 February. Reuters reported that the incident cut earnings by about 4–5 cents a share, that the quarter missed estimates and that the finance chief would step down; the release also announced a strategic portfolio review. VFC closed down 9.7% on 7 February while XLY rose 1.1%. From the close on 15 December, before the 8-K, to 6 February, VFC lost 14.9%, against +5.3% for SPY and −1.7% for XLY. <a data-src='rt_q3'></a> <a data-src='e_q3'></a>",
              "唯一的数字随 2月6日收盘后的财年三季度业绩出现。路透社报道事件使每股收益减少约 4–5 美分，当季不及预期，首席财务官将离任；新闻稿同时宣布战略组合评估。2月7日 VFC 收跌 9.7%，XLY 上涨 1.1%。从 8-K 之前的 12月15日收盘到 2月6日，VFC 下跌 14.9%，SPY 上涨 5.3%，XLY 下跌 1.7%。 <a data-src='rt_q3'></a> <a data-src='e_q3'></a>"),
            B("One piece of news in the same weeks is not part of the incident. On 12 February Reuters reported that a great-grandson of VF’s founder backed the activist Engaged Capital’s push for board seats; VFC rose 14.0% while XLY was flat. Over the whole window, from 18 December to 11 June, VFC lost 25.3%, against +14.1% for SPY and −1.0% for XLY. The period also holds a results miss, a CFO departure, a portfolio review and an activist campaign, so the decline cannot be assigned to the incident alone. <a data-src='rt_eng'></a>",
              "同期有一条与网络事件无关的消息：2月12日路透社报道 VF 创始人的曾孙支持激进投资者 Engaged Capital 争取董事席位，当日 VFC 上涨 14.0%，XLY 基本持平。整个窗口（12月18日至次年6月11日）VFC 下跌 25.3%，SPY 上涨 14.1%，XLY 下跌 1.0%。这段时间还包括业绩不及预期、首席财务官离任、组合评估和激进投资者行动，因此跌幅不能单独归因于网络事件。 <a data-src='rt_eng'></a>"),
            B("All moves are computed from daily adjusted closes (Tiingo). CNBC’s “more than 7%” for 18 December agrees with −7.8%. Reuters’ “about 7%” for the results was an after-hours figure; the next close was −9.7%.",
              "所有涨跌幅均按 Tiingo 的日调整收盘价计算。CNBC 报道 12月18日“下跌逾 7%”，与 −7.8% 一致；路透社业绩报道中的“约 7%”是盘后数字，次日收盘为 −9.7%。"),
        ]),
    sources=[
        ("e_q3", "8-K Ex. 99 (Q3 FY2024 results) · 6 Feb 2024", "8-K 附件 99（2024 财年三季度业绩）· 2024年2月6日"),
        ("e_q4", "8-K Ex. 99 (Q4 FY2024 results) · 22 May 2024", "8-K 附件 99（2024 财年四季度业绩）· 2024年5月22日"),
        ("cnbc_vf", "CNBC · 18 Dec 2023", "CNBC · 2023年12月18日"),
        ("rt_q3", "Reuters · 6 Feb 2024", "路透社 · 2024年2月6日"),
        ("rt_eng", "Reuters · 12 Feb 2024", "路透社 · 2024年2月12日"),
    ],
)

# ---------------------------------------------------------------- FAF
CASES["FAF"] = dict(
    base="2023-12-22", peers=["SPY", "XLF"],
    src={
        "e_q4": SEC + "1472787/000095017024012211/faf-ex99_1.htm",
        "e_q1": SEC + "1472787/000095017024047628/faf-ex99_1.htm",
        "rt_faf": "https://www.boursorama.com/bourse/actualites/first-american-financial-chute-apres-un-incident-de-cybersecurite-fe80c0a8069cd3e0c95e6514d3935910",
        "rt_cpi": "https://www.kitco.com/news/off-the-wire/2024-04-10/wall-st-drops-over-1-after-hot-consumer-prices-data",
    },
    nodes=[
        node("2023-12-21", "ev", "rt_faf", "Reuters", B("Company: systems taken offline", "公司：系统下线"),
             B("First American said it had taken some systems offline. Reuters reported the shares down 2.8% to $62.36 during trading; FAF closed −0.6% while SPY and XLF rose 1.0%.",
               "First American 称已让部分系统下线。路透社报道盘中股价下跌 2.8% 至 62.36 美元；当日 FAF 收跌 0.6%，SPY 和 XLF 均上涨 1.0%。")),
        node("2023-12-22", "sec", "k8_1", "SEC 8-K", B("Item 1.05 8-K (during trading)", "Item 1.05 8-K（交易时段提交）"),
             B("Systems isolated; impact could not yet be determined. FAF closed +1.6% (XLF +0.2%).",
               "系统已隔离；影响尚无法确定。当日 FAF 收涨 1.6%（XLF +0.2%）。")),
        node("2023-12-29", "sec", "k8_2", "SEC 8-K/A", B("8-K/A: data exfiltrated, encrypted", "8-K/A：数据被窃取并加密"),
             B("Filed after the close. On the next trading day, 2 January, FAF fell 3.0% while XLF rose 0.4%.",
               "收盘后提交。下一个交易日（1月2日）FAF 下跌 3.0%，XLF 上涨 0.4%。")),
        node("2024-01-12", "sec", "k8_3", "SEC 8-K/A", B("8-K/A: material to Q4 results", "8-K/A：对四季度业绩重大"),
             B("Filed after the close: material to fourth-quarter results, not to the company overall. FAF −1.9% on 16 January (XLF −0.7%).",
               "收盘后提交：对四季度业绩重大，对公司整体不重大。1月16日 FAF 下跌 1.9%（XLF −0.7%）。")),
        node("2024-02-07", "earn", "e_q4", "SEC 8-K Ex. 99.1", B("Q4 2023 results", "2023 年四季度业绩"),
             B("Released after the close: results “materially impacted” by the incident; EPS $0.33 ($0.69 adjusted), revenue −15%. FAF −0.8% the next day.",
               "收盘后发布：业绩受事件“重大影响”；每股收益 0.33 美元（调整后 0.69 美元），营收下降 15%。次日 FAF 下跌 0.8%。")),
        node("2024-04-10", "conf", "rt_cpi", "Reuters", B("Hot March CPI", "3 月 CPI 高于预期"),
             B("Reuters reported the main indexes down after a stronger-than-expected inflation reading, with the 10-year yield near 4.48%. FAF −7.7%, XLF −1.5%. Concurrent news, not part of the incident.",
               "路透社报道通胀数据高于预期后主要指数下跌，10 年期收益率升至约 4.48%。当日 FAF 下跌 7.7%，XLF 下跌 1.5%。属同期消息，与网络事件无关。")),
        node("2024-04-24", "earn", "e_q1", "SEC 8-K Ex. 99.1", B("Q1 2024 results", "2024 年一季度业绩"),
             B("Released after the close. FAF −6.1% the next day (XLF −0.6%).", "收盘后发布。次日 FAF 下跌 6.1%（XLF −0.6%）。")),
    ],
    ex=dict(
        title=B("First American lagged its sector from the incident onward; its largest falls came with an inflation report and first-quarter results",
                "First American 自事件起落后于所在板块；最大的两次下跌出现在通胀数据和一季度业绩发布后"),
        src=exsrc("22 Dec 2023", "2023年12月22日", "XLF", "SEC EDGAR and Reuters", "SEC EDGAR 和路透社")),
    story=dict(
        h=B("Each filing drew a small move; the cost reached investors through the fourth-quarter results",
            "每份申报只引起小幅波动；成本通过四季度业绩传达给投资者"),
        ps=[
            B("First American said on 21 December that it had taken some systems offline. Reuters reported the shares down 2.8% during trading; they closed down 0.6%, while the S&amp;P 500 ETF and the financials ETF each rose 1.0%. The 8-K, filed during trading on 22 December, left the impact undetermined, and FAF closed up 1.6%. After the first 8-K/A, filed after the close on 29 December, FAF fell 3.0% on 2 January while XLF rose 0.4%. <a data-src='rt_faf'></a> <a data-src='k8_1'></a> <a data-src='k8_2'></a>",
              "First American 于 12月21日称已让部分系统下线。路透社报道盘中股价下跌 2.8%；收盘下跌 0.6%，标普 500 ETF 和金融 ETF 均上涨 1.0%。12月22日交易时段提交的 8-K 称影响尚无法确定，当日 FAF 收涨 1.6%。12月29日收盘后提交第一份 8-K/A，1月2日 FAF 下跌 3.0%，XLF 上涨 0.4%。 <a data-src='rt_faf'></a> <a data-src='k8_1'></a> <a data-src='k8_2'></a>"),
            B("The figures came with the fourth-quarter results after the close on 7 February, which said results were “materially impacted” by the incident (EPS $0.33, or $0.69 adjusted; revenue down 15%). FAF fell 0.8% the next day. From the close on 19 December, the day before systems were isolated, to 7 February, FAF lost 8.7%, against +4.9% for SPY and +4.1% for XLF. <a data-src='e_q4'></a>",
              "具体数字随 2月7日收盘后的四季度业绩公布，称业绩受事件“重大影响”（每股收益 0.33 美元，调整后 0.69 美元；营收下降 15%）。次日 FAF 下跌 0.8%。从系统隔离前一天（12月19日）收盘到 2月7日，FAF 下跌 8.7%，SPY 上涨 4.9%，XLF 上涨 4.1%。 <a data-src='e_q4'></a>"),
            B("The two largest falls in the window came later and are not part of the incident: −7.7% on 10 April, when Reuters reported stocks down after a hotter inflation reading and the 10-year yield near 4.48% (XLF −1.5%), and −6.1% on 25 April, the day after first-quarter results (XLF −0.6%). Over the whole window, from 22 December to 17 June, FAF lost 15.7%, against +15.9% for SPY and +10.2% for XLF. The gap cannot be assigned to the incident alone. <a data-src='rt_cpi'></a> <a data-src='e_q1'></a>",
              "窗口内最大的两次下跌出现得更晚，与网络事件无关：4月10日下跌 7.7%，当天路透社报道通胀数据高于预期后股市下跌、10 年期收益率升至约 4.48%（XLF −1.5%）；4月25日下跌 6.1%，即一季度业绩发布次日（XLF −0.6%）。整个窗口（12月22日至次年6月17日）FAF 下跌 15.7%，SPY 上涨 15.9%，XLF 上涨 10.2%。这一差距不能单独归因于网络事件。 <a data-src='rt_cpi'></a> <a data-src='e_q1'></a>"),
            B("All moves are computed from daily adjusted closes (Tiingo). Reuters’ −2.8% on 21 December was an intraday figure; the close was −0.6%.",
              "所有涨跌幅均按 Tiingo 的日调整收盘价计算。路透社 12月21日的 −2.8% 是盘中数字，收盘为 −0.6%。"),
        ]),
    sources=[
        ("e_q4", "8-K Ex. 99.1 (Q4 2023 results) · 7 Feb 2024", "8-K 附件 99.1（2023 年四季度业绩）· 2024年2月7日"),
        ("e_q1", "8-K Ex. 99.1 (Q1 2024 results) · 24 Apr 2024", "8-K 附件 99.1（2024 年一季度业绩）· 2024年4月24日"),
        ("rt_faf", "Reuters (via Boursorama, in French) · 21 Dec 2023", "路透社（Boursorama 法文转载）· 2023年12月21日"),
        ("rt_cpi", "Reuters (via Kitco) · 10 Apr 2024", "路透社（Kitco 转载）· 2024年4月10日"),
    ],
)

# ---------------------------------------------------------------- MSFT
CASES["MSFT"] = dict(
    base="2024-01-19", peers=["SPY", "XLK"],
    src={
        "e_q2": SEC + "789019/000095017024008809/msft-ex99_1.htm",
        "e_q3": SEC + "789019/000095017024048268/msft-ex99_1.htm",
    },
    nodes=[
        node("2024-01-19", "sec", "k8_1", "SEC 8-K", B("Item 1.05 8-K (after the close)", "Item 1.05 8-K（收盘后提交）"),
             B("Filed after the close: a nation-state actor reached a small share of corporate email accounts, including senior leaders’. MSFT had closed +1.2% (SPY +1.3%, XLK +2.3%); on 22 January it fell 0.5% (SPY +0.2%, XLK +0.4%).",
               "收盘后提交：国家背景的攻击者进入少量公司邮箱，包括高管邮箱。当日 MSFT 已收涨 1.2%（SPY +1.3%，XLK +2.3%）；1月22日下跌 0.5%（SPY +0.2%，XLK +0.4%）。")),
        node("2024-01-30", "earn", "e_q2", "SEC 8-K Ex. 99.1", B("Q2 FY2024 results", "2024 财年二季度业绩"),
             B("Released after the close; the incident is not mentioned beyond general cyber risk wording. MSFT −2.7% the next day (SPY −1.6%, XLK −2.1%).",
               "收盘后发布；除一般性网络风险表述外未提及该事件。次日 MSFT 下跌 2.7%（SPY −1.6%，XLK −2.1%）。")),
        node("2024-03-08", "sec", "k8_2", "SEC 8-K/A", B("8-K/A: source code accessed", "8-K/A：源代码库被访问"),
             B("Filed before the open: the actor had used information from the emails to reach some source-code repositories and internal systems. MSFT −0.7% (SPY −0.6%, XLK −1.5%).",
               "开盘前提交：攻击者利用邮件中的信息进入部分源代码库和内部系统。当日 MSFT 下跌 0.7%（SPY −0.6%，XLK −1.5%）。")),
        node("2024-04-25", "earn", "e_q3", "SEC 8-K Ex. 99.1", B("Q3 FY2024 results", "2024 财年三季度业绩"),
             B("Released after the close. MSFT +1.8% the next day (SPY +1.0%, XLK +1.1%).", "收盘后发布。次日 MSFT 上涨 1.8%（SPY +1.0%，XLK +1.1%）。")),
    ],
    ex=dict(
        title=B("Microsoft’s moves on the two disclosure days were within a percentage point of the market’s",
                "微软在两次披露日的波动与大盘相差不到 1 个百分点"),
        src=exsrc("19 Jan 2024", "2024年1月19日", "XLK", "SEC EDGAR", "SEC EDGAR", after_close=True)),
    story=dict(
        h=B("Neither filing moved the stock much more than the market; no cost figure was ever disclosed",
            "两份申报引起的波动都与大盘相近；公司始终没有披露成本数字"),
        ps=[
            B("The 8-K was filed after the close on Friday 19 January, so the first reaction came on 22 January: MSFT fell 0.5%, while the S&amp;P 500 ETF rose 0.2% and the technology ETF 0.4%. The 8-K/A of 8 March, filed before the open, added that some source-code repositories and internal systems had been reached; MSFT fell 0.7% that day, against −0.6% for SPY and −1.5% for XLK. <a data-src='k8_1'></a> <a data-src='k8_2'></a>",
              "8-K 于 1月19日（周五）收盘后提交，因此第一个交易日反应在 1月22日：MSFT 下跌 0.5%，标普 500 ETF 上涨 0.2%，科技 ETF 上涨 0.4%。3月8日开盘前提交的 8-K/A 补充说部分源代码库和内部系统被访问；当日 MSFT 下跌 0.7%，SPY 下跌 0.6%，XLK 下跌 1.5%。 <a data-src='k8_1'></a> <a data-src='k8_2'></a>"),
            B("The two earnings releases in the window do not mention the incident beyond general cyber risk wording. MSFT fell 2.7% the day after the January results (SPY −1.6%, XLK −2.1%) and rose 1.8% after the April results. Over the whole window, from 19 January to 12 July, MSFT rose 14.2%, against 16.8% for SPY and 17.2% for XLK. These comparisons are descriptive only. <a data-src='e_q2'></a> <a data-src='e_q3'></a>",
              "窗口内两次业绩发布除一般性网络风险表述外都未提及该事件。1月业绩发布次日 MSFT 下跌 2.7%（SPY −1.6%，XLK −2.1%），4月业绩发布次日上涨 1.8%。整个窗口（1月19日至7月12日）MSFT 上涨 14.2%，SPY 上涨 16.8%，XLK 上涨 17.2%。以上对比仅作描述。 <a data-src='e_q2'></a> <a data-src='e_q3'></a>"),
            B("All moves are computed from daily adjusted closes (Tiingo). I found no Reuters, AP, Bloomberg or CNBC report giving Microsoft’s share move on either disclosure day, so there is no press figure to compare.",
              "所有涨跌幅均按 Tiingo 的日调整收盘价计算。未找到路透社、美联社、彭博或 CNBC 对两次披露日微软股价的报道，因此没有媒体数字可供对照。"),
        ]),
    sources=[
        ("e_q2", "8-K Ex. 99.1 (Q2 FY2024 results) · 30 Jan 2024", "8-K 附件 99.1（2024 财年二季度业绩）· 2024年1月30日"),
        ("e_q3", "8-K Ex. 99.1 (Q3 FY2024 results) · 25 Apr 2024", "8-K 附件 99.1（2024 财年三季度业绩）· 2024年4月25日"),
    ],
)

# ---------------------------------------------------------------- SSB
CASES["SSB"] = dict(
    base="2024-02-09", peers=["SPY", "XLF"],
    src={
        "e_q1": SEC + "764038/000155837024005776/ssb-20240425xex99d1.htm",
        "e_q2": SEC + "764038/000155837024010040/ssb-20240724xex99d1.htm",
        "x_ibtx": SEC + "764038/000155837024008442/ssb-20240517xex99d1.htm",
        "rt_ibtx": "https://www.investing.com/news/stock-market-news/regional-lender-southstate-to-buy-independent-bank-for-about-2-billion-3447822",
        "rt_nycb": "https://investing.com/news/stock-market-news/nycb-shares-drop-as-rate-worries-add-to-cre-exposure-risk-3302145",
    },
    nodes=[
        node("2024-02-09", "sec", "k8_1", "SEC 8-K", B("Item 1.05 8-K (after the close)", "Item 1.05 8-K（收盘后提交）"),
             B("Filed after the close on a Friday; operations continued in all material respects. SSB +1.4% on 12 February (XLF +0.5%).",
               "周五收盘后提交；各项运营在所有重大方面持续进行。2月12日 SSB 上涨 1.4%（XLF +0.5%）。")),
        node("2024-02-13", "conf", "rt_nycb", "Reuters", B("Hot January CPI; regional banks fall", "1 月 CPI 高于预期，地区银行股下跌"),
             B("Reuters reported the KBW Regional Banking index down 3.3% after a hotter inflation reading. SSB −5.5%, XLF −1.4%. Concurrent news, not part of the incident.",
               "路透社报道通胀数据高于预期后 KBW 地区银行指数下跌 3.3%。当日 SSB 下跌 5.5%，XLF 下跌 1.4%。属同期消息，与网络事件无关。")),
        node("2024-03-29", "sec", "k8_2", "SEC 8-K/A", B("8-K/A: contained, not material", "8-K/A：已控制，不重大"),
             B("Filed after the close (Good Friday, market closed): incident contained and not reasonably likely to be material to finances. SSB −2.1% on 1 April (XLF −0.6%).",
               "收盘后提交（耶稣受难日休市）：事件已控制，对财务不太可能产生重大影响。4月1日 SSB 下跌 2.1%（XLF −0.6%）。")),
        node("2024-04-25", "earn", "e_q1", "SEC 8-K Ex. 99.1", B("Q1 results: $4.4m cyber costs", "一季度业绩：网络事件成本 440 万美元"),
             B("Released after the close; a footnote shows $4.4 million of pre-tax cyber incident costs. SSB −1.3% the next day (XLF −0.2%).",
               "收盘后发布；脚注列出税前网络事件成本 440 万美元。次日 SSB 下跌 1.3%（XLF −0.2%）。")),
        node("2024-05-20", "ev", "x_ibtx", "SEC 8-K Ex. 99.1", B("Deal to buy Independent Bank Group", "收购 Independent Bank Group"),
             B("All-stock deal valued at about $2 billion (Reuters). SSB −1.2% that day (XLF −1.4%).",
               "全股票交易，估值约 20 亿美元（路透社）。当日 SSB 下跌 1.2%（XLF −1.4%）。"),
             "rt_ibtx", "Reuters"),
        node("2024-07-24", "earn", "e_q2", "SEC 8-K Ex. 99.1", B("Q2 results: $3.5m more", "二季度业绩：再计 350 万美元"),
             B("Released after the close; $3.5 million of cyber incident costs in the quarter, $7.9 million for the half-year. SSB +6.1% the next day (XLF +0.4%).",
               "收盘后发布；当季网络事件成本 350 万美元，上半年合计 790 万美元。次日 SSB 上涨 6.1%（XLF +0.4%）。")),
    ],
    ex=dict(
        title=B("SouthState barely moved on the 8-K; its larger moves came with inflation data and results",
                "SouthState 在 8-K 后几乎没有波动；更大的波动来自通胀数据和业绩"),
        src=exsrc("9 Feb 2024", "2024年2月9日", "XLF", "SEC EDGAR and Reuters", "SEC EDGAR 和路透社", after_close=True)),
    story=dict(
        h=B("The 8-K drew little reaction; costs arrived in small instalments with the quarterly results",
            "8-K 几乎没有引起反应；成本随季度业绩分次公布"),
        ps=[
            B("The 8-K was filed after the close on Friday 9 February. On 12 February SSB rose 1.4%, while the S&amp;P 500 ETF was flat and the financials ETF rose 0.5%. The next day a hotter inflation reading hit regional lenders: Reuters reported the KBW Regional Banking index down 3.3%, and SSB fell 5.5% (XLF −1.4%). After the 8-K/A of 29 March said the incident was contained and not reasonably likely to be material, SSB fell 2.1% on 1 April (XLF −0.6%). <a data-src='k8_1'></a> <a data-src='rt_nycb'></a> <a data-src='k8_2'></a>",
              "8-K 于 2月9日（周五）收盘后提交。2月12日 SSB 上涨 1.4%，标普 500 ETF 持平，金融 ETF 上涨 0.5%。次日通胀数据高于预期，地区银行股承压：路透社报道 KBW 地区银行指数下跌 3.3%，SSB 下跌 5.5%（XLF −1.4%）。3月29日的 8-K/A 称事件已控制、不太可能产生重大影响，4月1日 SSB 下跌 2.1%（XLF −0.6%）。 <a data-src='k8_1'></a> <a data-src='rt_nycb'></a> <a data-src='k8_2'></a>"),
            B("The costs reached investors in footnotes to the earnings releases: $4.4 million before tax in the first quarter (released 25 April; SSB −1.3% the next day) and $3.5 million in the second ($7.9 million for the half-year; released 24 July; SSB +6.1% the next day, XLF +0.4%). <a data-src='e_q1'></a> <a data-src='e_q2'></a>",
              "成本通过业绩新闻稿的脚注传达给投资者：一季度税前 440 万美元（4月25日发布，次日 SSB 下跌 1.3%），二季度 350 万美元（上半年合计 790 万美元；7月24日发布，次日 SSB 上涨 6.1%，XLF +0.4%）。 <a data-src='e_q1'></a> <a data-src='e_q2'></a>"),
            B("Other news in the window is not part of the incident. On 20 May SouthState agreed to buy Independent Bank Group in an all-stock deal of about $2 billion; SSB fell 1.2% (XLF −1.4%). On 11 July SSB rose 5.6% with no company filing. Over the whole window, from 9 February to 2 August, SSB rose 11.0%, against 7.0% for SPY and 8.5% for XLF. These comparisons are descriptive only. <a data-src='x_ibtx'></a> <a data-src='rt_ibtx'></a>",
              "窗口内的其他消息与网络事件无关：5月20日 SouthState 同意以约 20 亿美元的全股票交易收购 Independent Bank Group，当日 SSB 下跌 1.2%（XLF −1.4%）；7月11日 SSB 上涨 5.6%，当天公司没有申报。整个窗口（2月9日至8月2日）SSB 上涨 11.0%，SPY 上涨 7.0%，XLF 上涨 8.5%。以上对比仅作描述。 <a data-src='x_ibtx'></a> <a data-src='rt_ibtx'></a>"),
            B("All moves are computed from daily adjusted closes (Tiingo). I found no Reuters, AP, Bloomberg or CNBC report giving SouthState’s share move on the 8-K, so there is no press figure to compare.",
              "所有涨跌幅均按 Tiingo 的日调整收盘价计算。未找到路透社、美联社、彭博或 CNBC 对 8-K 后 SouthState 股价的报道，因此没有媒体数字可供对照。"),
        ]),
    sources=[
        ("e_q1", "8-K Ex. 99.1 (Q1 2024 results) · 25 Apr 2024", "8-K 附件 99.1（2024 年一季度业绩）· 2024年4月25日"),
        ("e_q2", "8-K Ex. 99.1 (Q2 2024 results) · 24 Jul 2024", "8-K 附件 99.1（2024 年二季度业绩）· 2024年7月24日"),
        ("x_ibtx", "8-K Ex. 99.1 (Independent Bank Group) · 20 May 2024", "8-K 附件 99.1（收购 Independent Bank Group）· 2024年5月20日"),
        ("rt_ibtx", "Reuters · 20 May 2024", "路透社 · 2024年5月20日"),
        ("rt_nycb", "Reuters · 13 Feb 2024", "路透社 · 2024年2月13日"),
    ],
)


def main():
    for t, c in CASES.items():
        px = json.loads((ROOT / "web/data/prices" / f"{t}.json").read_text(encoding="utf-8"))
        assert px["base"] == c["base"] and px["peers"] == c["peers"], t
        for n in c["nodes"]:
            assert px["win"][0] <= n["d"] <= px["win"][1], (t, n["d"])
        story = {"after": "Outcome", "ex": "price", "nodes": True, "k": B("Share price", "股价"), "h": c["story"]["h"],
                 "ps": c["story"]["ps"], "after_ps": after_ps(any(n["kind"] == "conf" for n in c["nodes"]),
                                                          "C3" if t in WITH_COST else "C2")}
        mod = {"_about": ABOUT.format(t=t), "src": c["src"],
               "price": {"win": px["win"], "base": c["base"], "peers": c["peers"], "nodes": sorted(c["nodes"], key=lambda n: n["d"])},
               "ex": c["ex"], "story": story,
               "sources": [{"src": k, "label": src_label(en, zh)} for k, en, zh in c["sources"]],
               "notes": NOTES}
        (ROOT / "data/cases" / f"price_{t}.json").write_text(json.dumps(mod, ensure_ascii=False, indent=1), encoding="utf-8")
        print(t, len(c["nodes"]), "nodes")


main()
