"""python -I scripts/cases/build_price_batch2.py [ID ...]

Write data/cases/price_<T>.json for batch 2 (one case per round: PRU first; COR, DBX, BDN, SAH, HAL follow after
approval). Figures from data/cases/price_stats_<T>.json (scripts/cases/price_stats.py). Same format as
build_price_batch1.py; merge with scripts/cases/merge_price.py <T>.
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SEC = "https://www.sec.gov/Archives/edgar/data/"
ABOUT = ("Share-price module content for the {t} case page (2026-12-08, batch 2). Merged into web/data/cases/{t}.json by "
         "scripts/cases/merge_price.py. Moves computed from Tiingo daily adjusted closes (scripts/cases/price_stats.py -> "
         "data/cases/price_stats_{t}.json); filing times from EDGAR acceptance timestamps. Concurrent news is kind=conf and is "
         "not attributed to the incident; press figures are quoted only from the linked sources, differences noted.")
SECTOR = {"XLI": ("industrials ETF", "工业 ETF"), "XLC": ("communication-services ETF", "通信服务 ETF"),
          "XLY": ("consumer-discretionary ETF", "可选消费 ETF"), "XLF": ("financials ETF", "金融 ETF"),
          "XLK": ("technology ETF", "科技 ETF"), "XLV": ("health-care ETF", "医疗保健 ETF"),
          "XLE": ("energy ETF", "能源 ETF"), "XLRE": ("real-estate ETF", "房地产 ETF")}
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
    if not has_conf:
        return [B(f"Dated events in Exhibit {ex} (numbers match the chart):", f"图表 {ex} 中的事件（编号与图中一致）：")]
    return [B(f"Dated events in Exhibit {ex} (numbers match the chart; grey rings are concurrent news):",
              f"图表 {ex} 中的事件（编号与图中一致；灰色空心圈为同期其他消息）：")]


# Cases whose page also carries a cost chart (deep module): price becomes C3.
WITH_COST = set()

CASES = {}

# ---------------------------------------------------------------- PRU
P = SEC + "1137774/"
CASES["PRU"] = dict(
    base="2024-02-13", peers=["SPY", "XLF"],
    src={
        "e_q4": P + "000113777424000007/exhibit991-4q23earningspre.htm",
        "e_q1": P + "000113777424000064/exhibit991-1q24earningspre.htm",
        "e_q2": P + "000113777424000147/exhibit991-2q24earningspre.htm",
        "x_cfo": P + "000119312524025336/d92706d8k.htm",
        "bl_pru": "https://news.bloomberglaw.com/insurance/prudential-says-hackers-gained-access-to-its-computer-systems",
        "rt_cpi": "https://www.kitco.com/news/off-the-wire/2024-02-14/wall-st-ends-sharply-lower-hot-inflation-sparks-sell",
        "rt_jobs": "https://www.kitco.com/news/off-the-wire/2024-08-02/us-jobs-data-fuels-stock-selloff-investors-turn-safe-haven-bonds",
    },
    nodes=[
        node("2024-02-06", "earn", "e_q4", "SEC 8-K Ex. 99.1", B("Q4 2023 results", "2023 年四季度业绩"),
             B("Released after the close, the day after detection; the release does not mention the incident. PRU rose 5.6% on 7 February (SPY +0.8%, XLF +0.8%).",
               "收盘后发布，即发现入侵的次日；新闻稿未提及网络事件。2月7日 PRU 上涨 5.6%（SPY +0.8%，XLF +0.8%）。")),
        node("2024-02-06", "ev", "x_cfo", "SEC 8-K", B("New CFO named", "任命新首席财务官"),
             B("Item 5.02 8-K filed the same evening: Yanela Frias to become chief financial officer from 15 March 2024. Not part of the incident.",
               "同晚提交的 Item 5.02 8-K：Yanela Frias 自 2024年3月15日 起任首席财务官。与网络事件无关。")),
        node("2024-02-13", "conf", "rt_cpi", "Reuters", B("Hot inflation: market sell-off", "通胀超预期：大盘下跌"),
             B("Reuters reported Wall Street ending sharply lower after hotter-than-expected consumer prices. PRU closed −1.9%, SPY −1.4%, XLF −1.4%, all before the 8-K. Concurrent news, not part of the incident.",
               "路透社报道消费者物价高于预期后美股大幅收低。当日 PRU 收跌 1.9%，SPY 和 XLF 均收跌 1.4%，均发生在 8-K 提交之前。属同期消息，与网络事件无关。")),
        node("2024-02-13", "sec", "k8_1", "SEC 8-K", B("Item 1.05 8-K (after the close)", "Item 1.05 8-K（收盘后提交）"),
             B("Filed after the close: unauthorized access detected on 5 February; no material impact on operations so far and not determined to be reasonably likely to be material to results. Bloomberg Law reported the filing the same evening. PRU +1.1% on 14 February (SPY +0.9%, XLF +1.0%).",
               "收盘后提交：2月5日发现未经授权的访问；迄今对运营没有重大影响，尚未认定可能对经营成果产生重大影响。彭博法律当晚报道了这份申报。2月14日 PRU 上涨 1.1%（SPY +0.9%，XLF +1.0%）。"),
             "bl_pru", "Bloomberg Law"),
        node("2024-02-21", "sec", "k8_2", "SEC 8-K/A", B("8-K/A before the open: client data taken", "8-K/A（开盘前）：客户数据被窃"),
             B("Filed before the open: limited data including some client information and personal data was exfiltrated; the materiality sentence is unchanged. PRU +0.3% that day (SPY +0.1%, XLF +0.3%).",
               "开盘前提交：包括部分客户信息和个人数据在内的少量数据被窃取；重大性表述不变。当日 PRU 上涨 0.3%（SPY +0.1%，XLF +0.3%）。")),
        node("2024-02-21", "sec", "k240221", "SEC 10-K", B("10-K FY2023 (during trading)", "2023 财年 10-K（交易时段提交）"),
             B("Filed during trading the same day. Its first Item 1C refers to the incident and repeats the materiality sentence; no cost figure.",
               "同日交易时段提交。其首份 Item 1C 提及此次事件并重复重大性表述；没有成本数字。")),
        node("2024-04-30", "earn", "e_q1", "SEC 8-K Ex. 99.1", B("Q1 2024 results", "2024 年一季度业绩"),
             B("Released after the close; no mention of the incident. PRU +1.7% on 1 May (SPY −0.3%, XLF 0.0%).",
               "收盘后发布；未提及网络事件。5月1日 PRU 上涨 1.7%（SPY −0.3%，XLF 0.0%）。")),
        node("2024-08-01", "earn", "e_q2", "SEC 8-K Ex. 99.1", B("Q2 2024 results", "2024 年二季度业绩"),
             B("Released after the close; no mention of the incident. PRU fell 10.0% on 2 August (SPY −1.9%, XLF −2.5%), the largest daily move in the window.",
               "收盘后发布；未提及网络事件。8月2日 PRU 下跌 10.0%（SPY −1.9%，XLF −2.5%），为窗口内最大单日波动。")),
        node("2024-08-02", "conf", "rt_jobs", "Reuters", B("Weak jobs data: market sell-off", "就业数据疲弱：大盘下跌"),
             B("Reuters reported July jobs data fuelling a stock sell-off and a move into bonds. SPY −1.9%, XLF −2.5% that day. Concurrent news, not part of the incident.",
               "路透社报道 7 月就业数据引发股市抛售、资金转向债券。当日 SPY 下跌 1.9%，XLF 下跌 2.5%。属同期消息，与网络事件无关。")),
    ],
    ex=dict(
        title=B("PRU moved about as much as the market on the filing days; its large moves came the days after results",
                "申报日 PRU 的波动与大盘相近；大幅波动出现在业绩发布次日"),
        src=exsrc("13 Feb 2024", "2024年2月13日", "XLF", "SEC EDGAR, Bloomberg Law and Reuters", "SEC EDGAR、彭博法律和路透社",
                  after_close=True)),
    story=dict(
        h=B("The filing days moved with the market; results days moved more",
            "申报日随大盘波动；业绩日波动更大"),
        ps=[
            B("The 8-K came out after the close on 13 February, a day on which hotter-than-expected inflation data had already pulled the market down: PRU closed −1.9%, SPY −1.4% and XLF −1.4%. On 14 February, the first trading day after the 8-K, PRU rose 1.1% (SPY +0.9%, XLF +1.0%). The amendment that disclosed client data, filed before the open on 21 February, came on a +0.3% day (XLF +0.3%). <a data-src='k8_1'></a> <a data-src='rt_cpi'></a> <a data-src='k8_2'></a>",
              "8-K 于 2月13日收盘后发布。当天通胀数据高于预期，大盘已经下跌：PRU 收跌 1.9%，SPY 和 XLF 均收跌 1.4%。8-K 后的首个交易日 2月14日，PRU 上涨 1.1%（SPY +0.9%，XLF +1.0%）。2月21日开盘前提交、披露客户数据被窃的修订当天，PRU 上涨 0.3%（XLF +0.3%）。 <a data-src='k8_1'></a> <a data-src='rt_cpi'></a> <a data-src='k8_2'></a>"),
            B("Between detection and the filing, the fourth-quarter results came out after the close on 6 February, without a mention of the incident, together with the appointment of a new CFO. PRU rose 5.6% the next day (SPY +0.8%, XLF +0.8%). From the close on 2 February, before detection, to the close on 13 February, before the 8-K, PRU gained 2.0% while SPY was flat (−0.1%) and XLF fell 0.6%. <a data-src='e_q4'></a> <a data-src='x_cfo'></a>",
              "在发现入侵与提交 8-K 之间，2月6日收盘后发布了四季度业绩（未提及网络事件），同时宣布任命新首席财务官。次日 PRU 上涨 5.6%（SPY +0.8%，XLF +0.8%）。从发现前的 2月2日收盘到 8-K 之前的 2月13日收盘，PRU 上涨 2.0%，SPY 基本持平（−0.1%），XLF 下跌 0.6%。 <a data-src='e_q4'></a> <a data-src='x_cfo'></a>"),
            B("The largest move in the window was a 10.0% fall on 2 August, the day after second-quarter results and the day of weak US jobs data (SPY −1.9%, XLF −2.5%); no report found gives a reason tied to the incident, and the release does not mention it. Over the whole window, from the close on 13 February to 6 August, PRU gained 4.1%, against +6.4% for SPY and +8.0% for XLF. <a data-src='e_q2'></a> <a data-src='rt_jobs'></a>",
              "窗口内最大的波动是 8月2日下跌 10.0%，即二季度业绩发布次日，也是美国就业数据疲弱的当天（SPY −1.9%，XLF −2.5%）；没有找到把这次下跌与网络事件联系起来的报道，新闻稿也未提及事件。整个窗口（2月13日收盘至 8月6日）PRU 上涨 4.1%，SPY 上涨 6.4%，XLF 上涨 8.0%。 <a data-src='e_q2'></a> <a data-src='rt_jobs'></a>"),
            B("All moves are computed from daily adjusted closes (Tiingo). The two press reports are dated summaries of market-wide days and give no figure for Prudential.",
              "所有涨跌幅均按 Tiingo 的日调整收盘价计算。两篇路透社报道是对大盘行情的当日综述，没有给出保德信的数字。"),
        ]),
    sources=[
        ("e_q4", "8-K Ex. 99.1 (Q4 2023 results) · 6 Feb 2024", "8-K 附件 99.1（2023 年四季度业绩）· 2024年2月6日"),
        ("x_cfo", "8-K (Item 5.02) · 6 Feb 2024", "8-K（Item 5.02）· 2024年2月6日"),
        ("e_q1", "8-K Ex. 99.1 (Q1 2024 results) · 30 Apr 2024", "8-K 附件 99.1（2024 年一季度业绩）· 2024年4月30日"),
        ("e_q2", "8-K Ex. 99.1 (Q2 2024 results) · 1 Aug 2024", "8-K 附件 99.1（2024 年二季度业绩）· 2024年8月1日"),
        ("bl_pru", "Bloomberg Law · 13 Feb 2024", "彭博法律 · 2024年2月13日"),
        ("rt_cpi", "Reuters · 13 Feb 2024", "路透社 · 2024年2月13日"),
        ("rt_jobs", "Reuters · 2 Aug 2024", "路透社 · 2024年8月2日"),
    ],
)


# ---------------------------------------------------------------- COR
C = SEC + "1140859/"
CASES["COR"] = dict(
    base="2024-02-27", peers=["SPY", "XLV"],
    src={
        "e_q1": C + "000114085924000017/exhibit991-q12024.htm",
        "e_q2": C + "000114085924000070/exhibit991-q22024.htm",
        "e_q3": C + "000114085924000117/exhibit991-q32024.htm",
        "x_ceo": C + "000110465924033278/tm248543d1_ex99-1.htm",
        "x_unh": SEC + "731766/000073176624000045/unh-20240221.htm",
        "rt_cor": "https://finance.yahoo.com/news/1-cencora-discloses-data-breach-232146371.html",
        "rt_cor2": "https://finance.yahoo.com/news/cencora-says-additional-data-stolen-221404262.html",
    },
    nodes=[
        node("2024-01-31", "earn", "e_q1", "SEC 8-K Ex. 99.1", B("Q1 FY2024 results (before the open)", "2024 财年一季度业绩（开盘前）"),
             B("Released before the open, three weeks before the incident; full-year adjusted EPS guidance raised. COR closed +5.5% (SPY −1.6%, XLV −0.1%), the largest daily move in the window.",
               "开盘前发布，早于事件三周；上调全年调整后每股收益指引。当日 COR 收涨 5.5%（SPY −1.6%，XLV −0.1%），为窗口内最大单日波动。")),
        node("2024-02-22", "conf", "x_unh", "SEC 8-K (UnitedHealth)", B("Change Healthcare attack disclosed", "Change Healthcare 遭攻击披露"),
             B("UnitedHealth’s 8-K disclosed the attack on its Change Healthcare unit, a separate incident detected on 21 February. Cencora’s 10-Q later attributed about $600 million of delayed customer collections to it. COR +0.4% that day (XLV +1.2%). Concurrent news, not part of Cencora’s incident.",
               "联合健康集团提交 8-K，披露其 Change Healthcare 子公司遭攻击；这是另一起事件，2月21日被发现。Cencora 之后的 10-Q 把约 6 亿美元客户回款延迟归因于它。当日 COR 上涨 0.4%（XLV +1.2%）。属同期消息，不是 Cencora 自身的事件。")),
        node("2024-02-27", "sec", "k8_1", "SEC 8-K", B("Item 1.05 8-K (after the close)", "Item 1.05 8-K（收盘后提交）"),
             B("Filed after the close: data exfiltrated, learned on 21 February; operations not materially affected; materiality not yet determined. Reuters reported the filing (dateline 27 February). COR −0.2% on 28 February (SPY −0.1%, XLV −0.5%).",
               "收盘后提交：数据被窃取，2月21日得知；运营未受重大影响；重大性尚未确定。路透社报道了这份申报（电头日期 2月27日）。2月28日 COR 下跌 0.2%（SPY −0.1%，XLV −0.5%）。"),
             "rt_cor", "Reuters"),
        node("2024-03-12", "ev", "x_ceo", "SEC 8-K Ex. 99.1", B("CEO succession announced", "宣布首席执行官继任"),
             B("Before the open: CEO Steven Collis to retire and Robert Mauch to succeed him on 1 October 2024; guidance reaffirmed. COR −0.1% (XLV +0.5%). Not part of the incident.",
               "开盘前宣布：首席执行官 Steven Collis 将退休，Robert Mauch 于 2024年10月1日 接任；重申业绩指引。当日 COR 下跌 0.1%（XLV +0.5%）。与网络事件无关。")),
        node("2024-05-01", "earn", "e_q2", "SEC 8-K Ex. 99.1", B("Q2 FY2024 results (before the open)", "2024 财年二季度业绩（开盘前）"),
             B("Released before the open; the low end of guidance raised; the release does not mention the incident. COR −4.1% (SPY −0.3%, XLV +0.2%). The 10-Q filed that evening put incident costs in “Other, net”.",
               "开盘前发布；上调指引下限；新闻稿未提及网络事件。当日 COR 下跌 4.1%（SPY −0.3%，XLV +0.2%）。当晚提交的 10-Q 把事件成本计入“其他净额”。")),
        node("2024-07-31", "earn", "e_q3", "SEC 8-K Ex. 99.1", B("Q3 FY2024 results (before the open)", "2024 财年三季度业绩（开盘前）"),
             B("Released before the open; full-year guidance raised; no mention of the incident. COR +3.0% (SPY +1.6%, XLV −0.4%).",
               "开盘前发布；上调全年指引；未提及网络事件。当日 COR 上涨 3.0%（SPY +1.6%，XLV −0.4%）。")),
        node("2024-07-31", "sec", "x8_1", "SEC 8-K/A", B("8-K/A after the close: more data taken", "8-K/A（收盘后）：被窃数据更多"),
             B("Filed after the close: more data exfiltrated than first identified, mostly patient data held by a patient-support subsidiary; not reasonably likely to be material. Reuters reported it. COR +2.8% on 1 August (SPY −1.4%, XLV +1.0%).",
               "收盘后提交：被窃数据比最初识别的更多，大部分是一家患者支持子公司保存的患者数据；不太可能产生重大影响。路透社作了报道。8月1日 COR 上涨 2.8%（SPY −1.4%，XLV +1.0%）。"),
             "rt_cor2", "Reuters"),
    ],
    ex=dict(
        title=B("COR fell 0.2% after the 8-K and rose 2.8% after the 8-K/A; its larger moves came on results days",
                "8-K 后 COR 下跌 0.2%，8-K/A 后上涨 2.8%；更大的波动出现在业绩发布日"),
        src=exsrc("27 Feb 2024", "2024年2月27日", "XLV", "SEC EDGAR and Reuters", "SEC EDGAR 和路透社", after_close=True)),
    story=dict(
        h=B("The 8-K barely moved the shares; results days moved them more",
            "8-K 对股价几乎没有影响；业绩日的波动更大"),
        ps=[
            B("The 8-K came out after the close on 27 February. On 28 February COR slipped 0.2%, while SPY fell 0.1% and the health-care ETF 0.5%. The amendment, filed after the close on 31 July, the day of third-quarter results, was followed by a 2.8% rise on 1 August, a day when SPY fell 1.4% and XLV rose 1.0%. Reuters reported both filings without a share-price figure. <a data-src='k8_1'></a> <a data-src='rt_cor'></a> <a data-src='x8_1'></a> <a data-src='rt_cor2'></a>",
              "8-K 于 2月27日收盘后发布。2月28日 COR 下跌 0.2%，SPY 下跌 0.1%，医疗保健 ETF 下跌 0.5%。修订于 7月31日（三季度业绩发布当天）收盘后提交，8月1日 COR 上涨 2.8%，当天 SPY 下跌 1.4%，XLV 上涨 1.0%。路透社报道了两份申报，均未给出股价数字。 <a data-src='k8_1'></a> <a data-src='rt_cor'></a> <a data-src='x8_1'></a> <a data-src='rt_cor2'></a>"),
            B("Cencora learned of the theft on 21 February, the same day the separate attack on UnitedHealth’s Change Healthcare unit was detected; UnitedHealth disclosed that one on 22 February. Cencora’s 10-Q for the March quarter attributes about $600 million of delayed customer collections to the Change Healthcare attack, not to its own incident. From the close on 20 February to the close on 27 February, before the 8-K, COR rose 1.8% (SPY +2.1%, XLV +1.1%). <a data-src='x_unh'></a> <a data-src='q240501'></a>",
              "Cencora 于 2月21日得知数据被窃，同一天联合健康集团旗下 Change Healthcare 遭另一起攻击被发现，联合健康于 2月22日披露。Cencora 三月季度的 10-Q 把约 6 亿美元客户回款延迟归因于 Change Healthcare 攻击，而不是自身事件。从 2月20日收盘到 8-K 之前的 2月27日收盘，COR 上涨 1.8%（SPY +2.1%，XLV +1.1%）。 <a data-src='x_unh'></a> <a data-src='q240501'></a>"),
            B("The larger moves came on results days, all released before the open: +5.5% on 31 January, before the incident; −4.1% on 1 May; +3.0% on 31 July. None of the releases mentions the incident. Over the whole window, from the close on 27 February to 19 August, COR gained 1.4%, against +11.1% for SPY and +5.6% for XLV. <a data-src='e_q1'></a> <a data-src='e_q2'></a> <a data-src='e_q3'></a>",
              "更大的波动出现在业绩日（均在开盘前发布）：1月31日（事件之前）上涨 5.5%；5月1日下跌 4.1%；7月31日上涨 3.0%。各份业绩新闻稿都未提及网络事件。整个窗口（2月27日收盘至 8月19日）COR 上涨 1.4%，SPY 上涨 11.1%，XLV 上涨 5.6%。 <a data-src='e_q1'></a> <a data-src='e_q2'></a> <a data-src='e_q3'></a>"),
            B("All moves are computed from daily adjusted closes (Tiingo). The two Reuters reports give no share-price figure to compare with.",
              "所有涨跌幅均按 Tiingo 的日调整收盘价计算。两篇路透社报道都没有给出可对照的股价数字。"),
        ]),
    sources=[
        ("e_q1", "8-K Ex. 99.1 (Q1 FY2024 results) · 31 Jan 2024", "8-K 附件 99.1（2024 财年一季度业绩）· 2024年1月31日"),
        ("x_unh", "UnitedHealth 8-K (Change Healthcare) · 22 Feb 2024", "联合健康集团 8-K（Change Healthcare）· 2024年2月22日"),
        ("x_ceo", "8-K Ex. 99.1 (CEO succession) · 12 Mar 2024", "8-K 附件 99.1（首席执行官继任）· 2024年3月12日"),
        ("e_q2", "8-K Ex. 99.1 (Q2 FY2024 results) · 1 May 2024", "8-K 附件 99.1（2024 财年二季度业绩）· 2024年5月1日"),
        ("e_q3", "8-K Ex. 99.1 (Q3 FY2024 results) · 31 Jul 2024", "8-K 附件 99.1（2024 财年三季度业绩）· 2024年7月31日"),
        ("rt_cor", "Reuters · 27 Feb 2024", "路透社 · 2024年2月27日"),
        ("rt_cor2", "Reuters · 31 Jul 2024", "路透社 · 2024年7月31日"),
    ],
)


# ---------------------------------------------------------------- DBX
D_ = SEC + "1467623/"
CASES["DBX"] = dict(
    base="2024-05-01", peers=["SPY", "XLK"],
    src={
        "e_q1": D_ + "000146762324000027/q12024er-exhibit991q1only.htm",
        "e_q2": D_ + "000146762324000039/q22024er-exhibit991q2xq4.htm",
    },
    nodes=[
        node("2024-05-01", "sec", "k8_1", "SEC 8-K", B("Item 1.05 8-K (after the close)", "Item 1.05 8-K（收盘后提交）"),
             B("Filed after the close: unauthorised access to Dropbox Sign, found on 24 April; not material to overall operations; financial effect not determined. DBX +0.4% on 2 May (SPY +0.9%, XLK +1.4%).",
               "收盘后提交：4月24日发现 Dropbox Sign 遭未经授权访问；对整体运营不重大；财务影响尚未确定。5月2日 DBX 上涨 0.4%（SPY +0.9%，XLK +1.4%）。")),
        node("2024-05-09", "earn", "e_q1", "SEC 8-K Ex. 99.1", B("Q1 2024 results (after the close)", "2024 年一季度业绩（收盘后）"),
             B("Released after the close; revenue up 3.3% year on year; the release does not mention the incident. DBX −0.0% on 10 May (XLK +0.4%).",
               "收盘后发布；营收同比增长 3.3%；新闻稿未提及网络事件。5月10日 DBX 基本持平（−0.0%，XLK +0.4%）。")),
        node("2024-05-10", "sec", "q240510", "SEC 10-Q", B("10-Q (after the close): investigation ongoing", "10-Q（收盘后）：调查仍在进行"),
             B("Filed after the close: the investigation is ongoing and new impacts could still affect operations, financial condition or results; no cost figure. DBX +2.9% on 13 May (SPY +0.0%, XLK +0.5%).",
               "收盘后提交：调查仍在进行，可能发现新的影响，进而影响运营、财务状况或经营成果；没有成本数字。5月13日 DBX 上涨 2.9%（SPY +0.0%，XLK +0.5%）。")),
        node("2024-08-08", "earn", "e_q2", "SEC 8-K Ex. 99.1", B("Q2 2024 results (after the close)", "2024 年二季度业绩（收盘后）"),
             B("Released after the close; revenue up 1.9% year on year; no mention of the incident. DBX +3.3% on 9 August (SPY +0.4%, XLK +0.5%).",
               "收盘后发布；营收同比增长 1.9%；未提及网络事件。8月9日 DBX 上涨 3.3%（SPY +0.4%，XLK +0.5%）。")),
    ],
    ex=dict(
        title=B("DBX rose 0.4% after the 8-K while the tech ETF rose 1.4%; over the window it lagged both ETFs",
                "8-K 后 DBX 上涨 0.4%，科技 ETF 上涨 1.4%；整个窗口内 DBX 落后于两只 ETF"),
        src=exsrc("1 May 2024", "2024年5月1日", "XLK", "SEC EDGAR", "SEC EDGAR", after_close=True)),
    story=dict(
        h=B("No visible reaction to the filing; the shares trailed the market over the window",
            "申报没有引起明显反应；整个窗口内股价落后于大盘"),
        ps=[
            B("The 8-K came out after the close on 1 May. On 2 May DBX rose 0.4%, less than SPY (+0.9%) and the technology ETF (+1.4%). From the close on 23 April, the day before Dropbox became aware of the access, to the close on 1 May, DBX was flat (+0.1%) while SPY fell 1.0% and XLK 1.5%. The largest fall in that week, −4.3% on 30 April, came on a day when SPY fell 1.6% and XLK 2.2%, before anything was public. <a data-src='k8_1'></a>",
              "8-K 于 5月1日收盘后发布。5月2日 DBX 上涨 0.4%，低于 SPY（+0.9%）和科技 ETF（+1.4%）。从 Dropbox 得知遭访问前一天的 4月23日收盘到 5月1日收盘，DBX 基本持平（+0.1%），SPY 下跌 1.0%，XLK 下跌 1.5%。这一周最大的跌幅是 4月30日的 −4.3%，当天 SPY 下跌 1.6%，XLK 下跌 2.2%，那时事件尚未公开。 <a data-src='k8_1'></a>"),
            B("Neither results release mentions the incident. DBX was flat the day after first-quarter results and rose 2.9% on 13 May, after the 10-Q said the investigation was ongoing; it rose 3.3% the day after second-quarter results. Over the whole window, from the close on 1 May to 22 October, DBX gained 11.9%, against +17.3% for SPY and +19.7% for XLK. <a data-src='e_q1'></a> <a data-src='q240510'></a> <a data-src='e_q2'></a>",
              "两份业绩新闻稿都没有提到网络事件。一季度业绩次日 DBX 基本持平；10-Q 称调查仍在进行，之后的 5月13日 DBX 上涨 2.9%；二季度业绩次日上涨 3.3%。整个窗口（5月1日收盘至 10月22日）DBX 上涨 11.9%，SPY 上涨 17.3%，XLK 上涨 19.7%。 <a data-src='e_q1'></a> <a data-src='q240510'></a> <a data-src='e_q2'></a>"),
            B("All moves are computed from daily adjusted closes (Tiingo). No Reuters, AP, WSJ, CNBC or verifiable Bloomberg report of the filing was found, so the chart has no press markers and no press figure to compare with.",
              "所有涨跌幅均按 Tiingo 的日调整收盘价计算。没有找到路透社、美联社、华尔街日报、CNBC 或可核实的彭博社对这份申报的报道，因此图中没有媒体标记，也没有可对照的媒体数字。"),
        ]),
    sources=[
        ("e_q1", "8-K Ex. 99.1 (Q1 2024 results) · 9 May 2024", "8-K 附件 99.1（2024 年一季度业绩）· 2024年5月9日"),
        ("e_q2", "8-K Ex. 99.1 (Q2 2024 results) · 8 Aug 2024", "8-K 附件 99.1（2024 年二季度业绩）· 2024年8月8日"),
    ],
)


BD_ = "https://www.sec.gov/Archives/edgar/data/790816/"
CASES["BDN"] = dict(
    base="2024-05-07", peers=["SPY", "XLRE"],
    src={
        "e_q1": BD_ + "000079081624000017/bdnearningsrelease-ex991q1.htm",
        "e_q2": BD_ + "000079081624000033/bdnearningsrelease-ex991q2.htm",
        "e_q3": BD_ + "000079081624000044/bdnearningsrelease-ex991q3.htm",
    },
    nodes=[
        node("2024-04-17", "earn", "e_q1", "SEC 8-K Ex. 99.1", B("Q1 2024 results (after the close)", "2024 年一季度业绩（收盘后）"),
             B("Released after the close, two weeks before the incident; 2024 guidance narrowed. BDN −0.7% on 18 April (XLRE +0.0%).",
               "收盘后发布，在事件前两周；收窄 2024 年指引。4月18日 BDN 下跌 0.7%（XLRE +0.0%）。")),
        node("2024-05-07", "sec", "k8_1", "SEC 8-K", B("Item 1.05 8-K (after the close)", "Item 1.05 8-K（收盘后提交）"),
             B("Filed after the close: encryption deployed on internal systems found on 1 May, files taken, reporting systems disrupted; not reasonably likely to be material. BDN −1.7% on 7 May before the filing (XLRE +1.1%) and −0.2% on 8 May (XLRE −0.9%).",
               "收盘后提交：5月1日发现内部系统被部署加密，文件被窃取，报告系统受到干扰；认为不太可能产生重大影响。申报前的 5月7日 BDN 下跌 1.7%（XLRE +1.1%），5月8日 下跌 0.2%（XLRE −0.9%）。")),
        node("2024-05-28", "sec", "k8_2", "SEC 8-K/A", B("8-K/A (before the open)", "8-K/A（开盘前提交）"),
             B("Filed before the open: intruder removed, data restored and checked; files with personal information taken; insurance expected to cover a substantial portion of direct costs. BDN −1.3% on 28 May (SPY +0.1%, XLRE −0.6%).",
               "开盘前提交：入侵者已清除，数据已恢复并核验；被窃文件含个人信息；预计保险将覆盖大部分直接成本。5月28日 BDN 下跌 1.3%（SPY +0.1%，XLRE −0.6%）。")),
        node("2024-07-23", "earn", "e_q2", "SEC 8-K Ex. 99.1", B("Q2 2024 results", "2024 年二季度业绩"),
             B("Released on 23 July (8-K filed the next morning); guidance narrowed; the release does not mention the incident. BDN −3.7% on 24 July (SPY −2.3%, XLRE −1.4%).",
               "7月23日发布（8-K 次日上午提交）；收窄指引；新闻稿未提及网络事件。7月24日 BDN 下跌 3.7%（SPY −2.3%，XLRE −1.4%）。")),
        node("2024-08-09", "sec", "q240809", "SEC 10-Q", B("10-Q (in trading): risk factor names the incident", "10-Q（交易时段）：风险因素点名事件"),
             B("Filed during trading; a risk factor describes the encryption and file theft; no cost figure. BDN −0.4% on 9 August (XLRE +0.5%).",
               "交易时段提交；一条风险因素描述了加密和文件被窃；没有成本数字。8月9日 BDN 下跌 0.4%（XLRE +0.5%）。")),
        node("2024-10-22", "earn", "e_q3", "SEC 8-K Ex. 99.1", B("Q3 2024 results (after the close)", "2024 年三季度业绩（收盘后）"),
             B("Released after the close with $161.4 million of non-cash impairment charges and adjusted guidance; no mention of the incident. BDN −13.6% on 23 October (XLRE +1.0%).",
               "收盘后发布，含 1.614 亿美元非现金减值，并调整指引；未提及网络事件。10月23日 BDN 下跌 13.6%（XLRE +1.0%）。")),
    ],
    ex=dict(
        title=B("BDN fell 1.7% on the day of the 8-K, before it was filed, and 0.2% after it; its largest fall came with third-quarter impairments",
                "8-K 当天、提交前 BDN 下跌 1.7%，提交后下跌 0.2%；最大跌幅出现在三季度计提减值时"),
        src=exsrc("7 May 2024", "2024年5月7日", "XLRE", "SEC EDGAR", "SEC EDGAR", after_close=True)),
    story=dict(
        h=B("Small moves around both filings; the shares were driven by results and impairments",
            "两份申报前后波动很小；股价主要受业绩和减值驱动"),
        ps=[
            B("The 8-K came out after the close on 7 May. BDN had fallen 1.7% that day while the real estate ETF rose 1.1%, before anything was public; on 8 May it fell 0.2% while XLRE fell 0.9%. From the close on 30 April, the day before detection, to the close on 7 May, BDN rose 2.4%, less than SPY (+3.0%) and XLRE (+3.4%). The 8-K/A came before the open on 28 May; BDN fell 1.3% that day, against −0.6% for XLRE. <a data-src='k8_1'></a> <a data-src='k8_2'></a>",
              "8-K 于 5月7日收盘后发布。当天事件尚未公开，BDN 下跌 1.7%，房地产 ETF 上涨 1.1%；5月8日 BDN 下跌 0.2%，XLRE 下跌 0.9%。从发现前一天的 4月30日收盘到 5月7日收盘，BDN 上涨 2.4%，低于 SPY（+3.0%）和 XLRE（+3.4%）。8-K/A 于 5月28日开盘前提交，当天 BDN 下跌 1.3%，XLRE 下跌 0.6%。 <a data-src='k8_1'></a> <a data-src='k8_2'></a>"),
            B("None of the results releases mentions the incident. The largest move in the window, −13.6% on 23 October, followed third-quarter results with $161.4 million of non-cash impairment charges, while XLRE rose 1.0%. Over the whole window, from the close on 7 May to 28 October, BDN gained 21.5%, against +13.0% for SPY and +20.2% for XLRE. <a data-src='e_q2'></a> <a data-src='e_q3'></a>",
              "各季业绩新闻稿都没有提到网络事件。窗口内最大的波动是 10月23日 的 −13.6%，发生在三季度业绩公布 1.614 亿美元非现金减值之后，当天 XLRE 上涨 1.0%。整个窗口（5月7日收盘至 10月28日）BDN 上涨 21.5%，SPY 上涨 13.0%，XLRE 上涨 20.2%。 <a data-src='e_q2'></a> <a data-src='e_q3'></a>"),
            B("All moves are computed from daily adjusted closes (Tiingo). No Reuters, AP, WSJ, Bloomberg, CNBC or S&amp;P Global report of the filing was found, so the chart has no press markers and no press figure to compare with.",
              "所有涨跌幅均按 Tiingo 的日调整收盘价计算。没有找到路透社、美联社、华尔街日报、彭博社、CNBC 或标普全球对这份申报的报道，因此图中没有媒体标记，也没有可对照的媒体数字。"),
        ]),
    sources=[
        ("e_q1", "8-K Ex. 99.1 (Q1 2024 results) · 17 Apr 2024", "8-K 附件 99.1（2024 年一季度业绩）· 2024年4月17日"),
        ("e_q2", "8-K Ex. 99.1 (Q2 2024 results) · 23 Jul 2024", "8-K 附件 99.1（2024 年二季度业绩）· 2024年7月23日"),
        ("e_q3", "8-K Ex. 99.1 (Q3 2024 results) · 22 Oct 2024", "8-K 附件 99.1（2024 年三季度业绩）· 2024年10月22日"),
    ],
)


WITH_COST.add("SAH")
SH_ = "https://www.sec.gov/Archives/edgar/data/1043509/"
CASES["SAH"] = dict(
    base="2024-07-05", peers=["SPY", "XLY"],
    src={
        "e_q2": SH_ + "000104350924000062/q220248kexhibit991.htm",
        "e_q3": SH_ + "000104350924000069/q320248kexhibit991.htm",
    },
    nodes=[
        node("2024-06-21", "sec", "x8_1", "SEC 8-K", B("Item 8.01 8-K (after the close)", "Item 8.01 8-K（收盘后提交）"),
             B("Filed after the close: CDK suspended systems on 19 June; dealerships open on workarounds; materiality not yet determined. SAH −2.8% on 20 June, the first trading day after the outage (XLY +0.1%); −1.3% on 21 June and +1.2% on 24 June (XLY −0.4%).",
               "收盘后提交：CDK 于 6月19日暂停系统；经销店靠替代方案营业；重大性尚未确定。停机后首个交易日 6月20日 SAH 下跌 2.8%（XLY +0.1%）；6月21日 下跌 1.3%，6月24日 上涨 1.2%（XLY −0.4%）。")),
        node("2024-07-05", "sec", "k8_1", "SEC 8-K", B("Item 1.05 8-K (after the close)", "Item 1.05 8-K（收盘后提交）"),
             B("Filed after the close: reasonably likely to be material to second-quarter results because vehicle sales slowed. SAH −2.8% on 5 July before the filing (XLY +0.8%) and +1.0% on 8 July (XLY +0.1%).",
               "收盘后提交：由于汽车销售放缓，事件很可能对二季度业绩产生重大影响。申报前的 7月5日 SAH 下跌 2.8%（XLY +0.8%），7月8日 上涨 1.0%（XLY +0.1%）。")),
        node("2024-08-05", "earn", "e_q2", "SEC 8-K Ex. 99.1", B("Q2 2024 results (before the open)", "2024 年二季度业绩（开盘前）"),
             B("Released before the open: the outage cut second-quarter pre-tax income by about $30.0 million, or $0.64 a share. SAH +3.4% on 5 August while SPY fell 2.9% and XLY 2.8%.",
               "开盘前发布：停机使二季度税前利润减少约 3,000 万美元，即每股 0.64 美元。8月5日 SAH 上涨 3.4%，SPY 下跌 2.9%，XLY 下跌 2.8%。")),
        node("2024-08-05", "sec", "k8_2", "SEC 8-K/A", B("8-K/A (after the close)", "8-K/A（收盘后提交）"),
             B("Filed after the close: material to the second quarter, about $0.64 of $1.18 diluted EPS; not reasonably likely to be material beyond that. SAH −0.4% on 6 August (XLY +1.1%).",
               "收盘后提交：对二季度重大，影响约 0.64 美元（稀释每股收益 1.18 美元）；此外不太可能重大。8月6日 SAH 下跌 0.4%（XLY +1.1%）。")),
        node("2024-08-08", "sec", "q240808", "SEC 10-Q", B("10-Q (after the close)", "10-Q（收盘后提交）"),
             B("Filed after the close: $30.0 million estimate, including about $11.6 million of extra compensation; no material impact expected beyond the quarter. SAH −0.1% on 9 August (XLY +0.3%).",
               "收盘后提交：估计 3,000 万美元，其中约 1,160 万美元为额外薪酬；预计季度之后不会有重大影响。8月9日 SAH 下跌 0.1%（XLY +0.3%）。")),
        node("2024-10-24", "earn", "e_q3", "SEC 8-K Ex. 99.1", B("Q3 2024 results (before the open)", "2024 年三季度业绩（开盘前）"),
             B("Released before the open: CDK-related disruption through July hurt the franchised dealerships; the 10-Q that evening put the third-quarter effect at about $17.2 million. SAH +3.6% on 24 October (XLY +3.2%).",
               "开盘前发布：7 月持续的 CDK 相关干扰拖累了特许经销店；当晚的 10-Q 估计三季度影响约 1,720 万美元。10月24日 SAH 上涨 3.6%（XLY +3.2%）。")),
    ],
    ex=dict(
        title=B("SAH fell 8.4% between the CDK outage and the Item 1.05 8-K while the consumer ETF rose 4.9%; the filings themselves moved it little",
                "从 CDK 停机到 Item 1.05 8-K，SAH 下跌 8.4%，可选消费 ETF 上涨 4.9%；申报本身对股价影响很小"),
        src=exsrc("5 Jul 2024", "2024年7月5日", "XLY", "SEC EDGAR", "SEC EDGAR", after_close=True)),
    story=dict(
        h=B("The fall came with the outage, before the filings; the results day went the other way",
            "下跌发生在停机时、申报之前；业绩日则反向上涨"),
        ps=[
            B("CDK suspended its systems on 19 June, a market holiday. On 20 June SAH fell 2.8% while the consumer-discretionary ETF was flat (+0.1%). From the close on 18 June to the close on 5 July, when the Item 1.05 8-K came out after the close, SAH fell 8.4% while SPY rose 1.5% and XLY 4.9%. On the first trading days after the two 8-Ks it rose 1.2% and 1.0%. <a data-src='x8_1'></a> <a data-src='k8_1'></a>",
              "CDK 于 6月19日（美股休市日）暂停系统。6月20日 SAH 下跌 2.8%，可选消费 ETF 基本持平（+0.1%）。从 6月18日收盘到 7月5日收盘（Item 1.05 8-K 当天收盘后提交），SAH 下跌 8.4%，SPY 上涨 1.5%，XLY 上涨 4.9%。两份 8-K 之后的首个交易日，SAH 分别上涨 1.2% 和 1.0%。 <a data-src='x8_1'></a> <a data-src='k8_1'></a>"),
            B("Second-quarter results came before the open on 5 August with the $30.0 million estimate; SAH rose 3.4% on a day when SPY fell 2.9%. The 8-K/A followed after the close, and SAH fell 0.4% the next day. Over the whole window, from the close on 5 July to 24 December, SAH gained 24.2%, against +9.1% for SPY and +24.4% for XLY; its largest one-day move, +10.6% on 6 November, came the day after the US election. <a data-src='e_q2'></a> <a data-src='k8_2'></a> <a data-src='e_q3'></a>",
              "二季度业绩于 8月5日开盘前发布，给出 3,000 万美元的估计；当天 SPY 下跌 2.9%，SAH 上涨 3.4%。8-K/A 于当天收盘后提交，次日 SAH 下跌 0.4%。整个窗口（7月5日收盘至 12月24日）SAH 上涨 24.2%，SPY 上涨 9.1%，XLY 上涨 24.4%；最大的单日波动是美国大选次日 11月6日 的 +10.6%。 <a data-src='e_q2'></a> <a data-src='k8_2'></a> <a data-src='e_q3'></a>"),
            B("All moves are computed from daily adjusted closes (Tiingo). No Reuters, AP, WSJ, Bloomberg, CNBC or S&amp;P Global report of Sonic’s filings could be verified with a byline, so the chart has no press markers and no press figure to compare with.",
              "所有涨跌幅均按 Tiingo 的日调整收盘价计算。没有找到能核实署名的路透社、美联社、华尔街日报、彭博社、CNBC 或标普全球对 Sonic 申报的报道，因此图中没有媒体标记，也没有可对照的媒体数字。"),
        ]),
    sources=[
        ("e_q2", "8-K Ex. 99.1 (Q2 2024 results) · 5 Aug 2024", "8-K 附件 99.1（2024 年二季度业绩）· 2024年8月5日"),
        ("e_q3", "8-K Ex. 99.1 (Q3 2024 results) · 24 Oct 2024", "8-K 附件 99.1（2024 年三季度业绩）· 2024年10月24日"),
    ],
)


HL_ = "https://www.sec.gov/Archives/edgar/data/45012/"
CASES["HAL"] = dict(
    base="2024-09-03", peers=["SPY", "XLE"],
    src={
        "e_q3": HL_ + "000004501224000061/hal_09302024-erex99.htm",
        "e_q4": HL_ + "000004501225000007/hal_12312024-erex99.htm",
        "rt_hal": "https://www.thestar.com.my/tech/tech-news/2024/08/22/top-us-oilfield-firm-halliburton-hit-by-cyberattack-source-says",
        "bb_hal": "https://worldoil.com/news/2024/8/23/halliburton-alerts-oil-clients-after-cybersecurity-breach-activates-response-plan/",
    },
    nodes=[
        node("2024-08-22", "sec", "x8_1", "SEC 8-K", B("Item 8.01 8-K (after the close)", "Item 8.01 8-K（收盘后提交）"),
             B("Filed after the close: unauthorised access found on 21 August; some systems taken offline; materiality being assessed. Reuters had reported the attack, citing a source, on the evening of 21 August; HAL −0.2% on 22 August. HAL +2.0% on 23 August (SPY +1.1%, XLE +1.5%); Bloomberg reported the shares up 1.96% at 12:38 p.m. that day.",
               "收盘后提交：8月21日发现未经授权访问；部分系统下线；正在评估重大性。路透社已于 8月21日 晚间援引消息人士报道攻击；8月22日 HAL 下跌 0.2%。8月23日 HAL 上涨 2.0%（SPY +1.1%，XLE +1.5%）；彭博社报道当天中午 12:38 股价上涨 1.96%。"),
             "bb_hal", "Bloomberg"),
        node("2024-09-03", "sec", "k8_1", "SEC 8-K", B("Item 1.05 8-K (before the open)", "Item 1.05 8-K（开盘前提交）"),
             B("Filed before the open: data exfiltrated, business applications disrupted; not reasonably likely to have a material impact on financial condition or results. HAL −4.0% on 3 September, when SPY fell 2.1% and XLE 2.5%.",
               "开盘前提交：数据被窃取，业务应用受干扰；认为不太可能对财务状况或经营成果产生重大影响。9月3日 HAL 下跌 4.0%，当天 SPY 下跌 2.1%，XLE 下跌 2.5%。")),
        node("2024-11-07", "earn", "e_q3", "SEC 8-K Ex. 99.1", B("Q3 2024 results (before the open)", "2024 年三季度业绩（开盘前）"),
             B("Released before the open: a $35 million pre-tax charge for the incident within $116 million of impairments and other charges; lost or delayed revenue from the incident and Gulf of Mexico storms cut adjusted EPS by $0.02. HAL −3.1% on 7 November (SPY +0.8%, XLE −0.5%).",
               "开盘前发布：1.16 亿美元减值及其他费用中有 3,500 万美元税前费用与事件相关；事件和墨西哥湾风暴造成的收入损失或延迟使调整后每股收益减少 0.02 美元。11月7日 HAL 下跌 3.1%（SPY +0.8%，XLE −0.5%）。")),
        node("2025-01-22", "earn", "e_q4", "SEC 8-K Ex. 99.1", B("Q4 2024 results (before the open)", "2024 年四季度业绩（开盘前）"),
             B("Released before the open; no new incident charge in the fourth quarter. HAL −3.6% on 22 January (SPY +0.6%, XLE −1.8%).",
               "开盘前发布；四季度没有新的事件费用。1月22日 HAL 下跌 3.6%（SPY +0.6%，XLE −1.8%）。")),
    ],
    ex=dict(
        title=B("HAL fell 4.0% on the day of the Item 1.05 8-K, with the energy ETF down 2.5%; over the window it lagged the ETF by 14 points",
                "Item 1.05 8-K 当天 HAL 下跌 4.0%，能源 ETF 下跌 2.5%；整个窗口内落后该 ETF 14 个百分点"),
        src=exsrc("3 Sep 2024", "2024年9月3日", "XLE", "SEC EDGAR, Reuters, Bloomberg", "SEC EDGAR、路透社、彭博社")),
    story=dict(
        h=B("The news came out first through Reuters; the Item 1.05 day fell with the sector",
            "消息先由路透社报道；Item 1.05 申报当天随板块下跌"),
        ps=[
            B("Reuters reported the attack on 21 August, citing a source, before any filing; HAL moved little the next day (−0.2%). The Item 8.01 8-K came after the close on 22 August, and HAL rose 2.0% on 23 August with the market; Bloomberg reported a 1.96% rise at midday. The Item 1.05 8-K came before the open on 3 September; HAL fell 4.0% that day, against −2.1% for SPY and −2.5% for the energy ETF. From the close on 20 August to the close on 3 September, HAL fell 4.0% while XLE rose 0.4%. <a data-src='rt_hal'></a> <a data-src='x8_1'></a> <a data-src='bb_hal'></a> <a data-src='k8_1'></a>",
              "8月21日 路透社援引消息人士报道了这次攻击，早于任何申报；次日 HAL 波动很小（−0.2%）。Item 8.01 8-K 于 8月22日收盘后提交，8月23日 HAL 随大盘上涨 2.0%；彭博社报道当天中午上涨 1.96%。Item 1.05 8-K 于 9月3日开盘前提交，当天 HAL 下跌 4.0%，SPY 下跌 2.1%，能源 ETF 下跌 2.5%。从 8月20日收盘到 9月3日收盘，HAL 下跌 4.0%，XLE 上涨 0.4%。 <a data-src='rt_hal'></a> <a data-src='x8_1'></a> <a data-src='bb_hal'></a> <a data-src='k8_1'></a>"),
            B("Third-quarter results on 7 November carried the $35 million charge; HAL fell 3.1% that day. Over the whole window, from the close on 3 September to 26 February 2025, HAL lost 12.2%, against +8.4% for SPY and +1.8% for XLE. <a data-src='e_q3'></a> <a data-src='e_q4'></a>",
              "11月7日 的三季度业绩计入 3,500 万美元费用，当天 HAL 下跌 3.1%。整个窗口（9月3日收盘至 2025年2月26日）HAL 下跌 12.2%，SPY 上涨 8.4%，XLE 上涨 1.8%。 <a data-src='e_q3'></a> <a data-src='e_q4'></a>"),
            B("All moves are computed from daily adjusted closes (Tiingo). Bloomberg’s 1.96% was an intraday figure at 12:38 p.m.; the close-to-close move that day was also 2.0%. A Reuters report on the results day gave a late-morning fall of 5.3%, but the repost found shows no byline, so it is not used.",
              "所有涨跌幅均按 Tiingo 的日调整收盘价计算。彭博社的 1.96% 是中午 12:38 的盘中数字；当天收盘对收盘的涨幅也是 2.0%。一篇路透社业绩日报道称上午晚些时候下跌 5.3%，但找到的转载没有署名，因此不采用。"),
        ]),
    sources=[
        ("rt_hal", "Reuters (Liz Hampton), repost by The Star · 21 Aug 2024", "路透社（Liz Hampton），The Star 转载 · 2024年8月21日"),
        ("bb_hal", "Bloomberg (David Wethe, Katrina Manson), repost by World Oil · 23 Aug 2024", "彭博社（David Wethe、Katrina Manson），World Oil 转载 · 2024年8月23日"),
        ("e_q3", "8-K Ex. 99.1 (Q3 2024 results) · 7 Nov 2024", "8-K 附件 99.1（2024 年三季度业绩）· 2024年11月7日"),
        ("e_q4", "8-K Ex. 99.1 (Q4 2024 results) · 22 Jan 2025", "8-K 附件 99.1（2024 年四季度业绩）· 2025年1月22日"),
    ],
)


def main(ids):
    for t in ids or list(CASES):
        c = CASES[t]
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
               "sources": [{"src": k, "label": B(en, zh)} for k, en, zh in c["sources"]],
               "notes": NOTES}
        (ROOT / "data/cases" / f"price_{t}.json").write_text(json.dumps(mod, ensure_ascii=False, indent=1), encoding="utf-8")
        print(t, len(c["nodes"]), "nodes")


if __name__ == "__main__":
    main(sys.argv[1:])
