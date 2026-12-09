"""python -I scripts/cases/build_price_batch6.py [ID ...]

Write data/cases/price_<T>.json for batch 6 (AHCO, AMGN, ASTH). Same format and helpers as
build_price_batch2.py; merge with scripts/cases/merge_price.py <T>.
Figures from scripts/cases/price_stats.py (CHECKS for each ticker). All three windows are incomplete
(prices end on 8 Dec 2026), and each note and story says so.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import build_price_batch2 as b2  # noqa: E402
import build_price_batch4 as b4  # noqa: E402
import build_price_batch5 as b5  # noqa: E402

B, node, exsrc, ROOT = b2.B, b2.node, b2.exsrc, b2.ROOT
short_window = b4.short_window
ABOUT = b2.ABOUT.replace("2026-12-08, batch 2", "2026-12-09, batch 6")
WITH_COST = set()
CASES = {}


def press(n_after):
    p = b5.NO_PRESS
    return B(p["en"] + f" The window is incomplete: prices end on 8 December 2026, about {n_after} trading days after the 8-K rather than 120.",
             p["zh"] + f"窗口未满：股价数据截至 2026年12月8日，为 8-K 后约 {n_after} 个交易日，而不是 120 个。")


def before_open(src):
    """The 8-K was filed before the open on the base day, so the base close already reflects it."""
    src["en"] = src["en"].replace("; SPY = S&amp;P 500 ETF", " (the 8-K was filed before that day’s open); SPY = S&amp;P 500 ETF", 1)
    src["zh"] = src["zh"].replace("收盘为 100；", "收盘为 100（8-K 在当日开盘前提交）；", 1)
    assert "before that day" in src["en"] and "开盘前" in src["zh"], src
    return src


# ---------------------------------------------------------------- AHCO
AH = "https://www.sec.gov/Archives/edgar/data/1725255/"
CASES["AHCO"] = dict(
    base="2026-07-02", peers=["SPY", "XLV"],
    src={
        "e_q2": AH + "000162828026052149/ahco-20260804x8k_ex991.htm",
        "e_q3": AH + "000162828026069116/ahco-20261103x8k_ex991.htm",
    },
    nodes=[
        node("2026-07-02", "sec", "k8_1", "SEC 8-K", B("Item 1.05 8-K (after the close)", "Item 1.05 8-K（收盘后提交）"),
             B("Filed after the close, 17 days after the threat actor’s message: patient data and a billing password file taken; declared material on 27 June because of the data. The market was closed on 3 July; AHCO −4.6% on 6 July (XLV −1.1%).",
               "收盘后提交，距攻击者发来信息 17 天：患者数据和一个账单密码文件被窃取；6月27日 因数据认定重大。7月3日 休市；7月6日 AHCO 下跌 4.6%（XLV −1.1%）。")),
        node("2026-08-04", "earn", "e_q2", "SEC 8-K Ex. 99.1", B("Q2 2026 results; full-year outlook cut (before the open)", "2026 年二季度业绩；下调全年展望（开盘前）"),
             B("Released before the open: full-year guidance lowered, citing a capitated contract, a manufacturer price increase and a discontinued business; the release does not mention the incident. AHCO −38.0% that day (XLV −0.1%).",
               "开盘前发布：下调全年指引，原因是一份按人头付费合同、一家制造商提价和一项终止经营业务；新闻稿没有提到事件。当天 AHCO 下跌 38.0%（XLV −0.1%）。"),
             "q260804", "SEC 10-Q"),
        node("2026-11-03", "earn", "e_q3", "SEC 8-K Ex. 99.1", B("Q3 2026 results (before the open)", "2026 年三季度业绩（开盘前）"),
             B("Released before the open: results above guidance, revenue and adjusted EBITDA guidance raised. AHCO +6.3% that day and +16.4% on 4 November (XLV −0.3% and +3.1%).",
               "开盘前发布：业绩高于指引，上调收入和调整后 EBITDA 指引。当天 AHCO 上涨 6.3%，11月4日 再涨 16.4%（XLV 分别 −0.3% 和 +3.1%）。"),
             "q261103", "SEC 10-Q"),
    ],
    ex=dict(
        title=B("AHCO fell 4.6% in the first session after the 8-K; a 38% fall a month later came with a guidance cut that did not mention the incident",
                "8-K 后第一个交易日 AHCO 下跌 4.6%；一个月后下跌 38%，源于下调指引，与事件无关"),
        src=short_window(exsrc("2 Jul 2026", "2026年7月2日", "XLV", "SEC EDGAR", "SEC EDGAR", after_close=True), 110)),
    story=dict(
        h=B("A small fall after the filing, a large one after results", "申报后小跌，业绩后大跌"),
        ps=[
            B("AdaptHealth received the threat actor’s message on 15 June 2026, decided on 27 June that the incident was material and filed the 8-K after the close on 2 July. Between the message and the filing AHCO rose 5.9%, close to the health-care ETF (+6.9%). The market was closed on 3 July; on 6 July AHCO fell 4.6% against −1.1% for XLV, and over the two sessions around the filing it lost 3.1% against +1.5% for XLV. <a data-src='k8_1'></a>",
              "AdaptHealth 于 2026年6月15日 收到攻击者的信息，6月27日 认定事件重大，7月2日 收盘后提交 8-K。从收到信息到申报，AHCO 上涨 5.9%，与医疗保健 ETF（+6.9%）接近。7月3日 休市；7月6日 AHCO 下跌 4.6%，XLV 下跌 1.1%；申报前后两个交易日 AHCO 下跌 3.1%，XLV 上涨 1.5%。 <a data-src='k8_1'></a>"),
            B("The largest move in the window came on 4 August, when second-quarter results cut the full-year outlook and AHCO fell 38.0%; the release gives other reasons and does not mention the incident, and the 10-Q says the incident is not reasonably likely to be material to results. AHCO also fell 7.9% on 9 September, the day after a new finance chief was announced, and rose after third-quarter results. From the close on 2 July to 8 December 2026 it lost 28.9%, against −2.5% for SPY and +13.5% for XLV. <a data-src='e_q2'></a> <a data-src='q260804'></a> <a data-src='e_q3'></a>",
              "窗口内最大的波动出现在 8月4日：二季度业绩下调全年展望，AHCO 下跌 38.0%；新闻稿给出的是其他原因，没有提到事件，10-Q 称事件不太可能对经营成果产生重大影响。9月9日（宣布新任首席财务官的次日）AHCO 下跌 7.9%，三季度业绩后上涨。从 7月2日收盘到 2026年12月8日，AHCO 下跌 28.9%，SPY 下跌 2.5%，XLV 上涨 13.5%。 <a data-src='e_q2'></a> <a data-src='q260804'></a> <a data-src='e_q3'></a>"),
            press(110),
        ]),
    sources=[
        ("e_q2", "8-K Ex. 99.1 (Q2 2026 results) · 4 Aug 2026", "8-K 附件 99.1（2026 年二季度业绩）· 2026年8月4日"),
        ("e_q3", "8-K Ex. 99.1 (Q3 2026 results) · 3 Nov 2026", "8-K 附件 99.1（2026 年三季度业绩）· 2026年11月3日"),
    ],
)

# ---------------------------------------------------------------- AMGN
AM = "https://www.sec.gov/Archives/edgar/data/318154/"
CASES["AMGN"] = dict(
    base="2026-07-31", peers=["SPY", "XLV"],
    src={
        "e_q2": AM + "000031815426000124/amgn-20260630earningsrelea.htm",
        "e_q3": AM + "000031815426000153/amgn-20260930earningsrelea.htm",
    },
    nodes=[
        node("2026-07-31", "sec", "k8_1", "SEC 8-K", B("Item 1.05 8-K (after the close)", "Item 1.05 8-K（收盘后提交）"),
             B("Filed after the close on a Friday, two days after the materiality decision: data, including patients’ protected health information, taken from third-party cloud environments; no material financial impact expected. AMGN −1.6% on 3 August (XLV −0.2%).",
               "周五收盘后提交，距认定重大两天：数据（包括患者受保护的健康信息）从第三方云环境被窃取；预计没有重大财务影响。8月3日 AMGN 下跌 1.6%（XLV −0.2%）。")),
        node("2026-08-04", "earn", "e_q2", "SEC 8-K Ex. 99.1", B("Q2 2026 results (after the close)", "2026 年二季度业绩（收盘后）"),
             B("Released after the close; the release does not mention the incident, and the 10-Q filed the next evening cites it in a risk factor on cloud security. AMGN +4.6% on 5 August (XLV +1.3%).",
               "收盘后发布；新闻稿没有提到事件，次日晚间提交的 10-Q 在云安全风险因素中以它为例。8月5日 AMGN 上涨 4.6%（XLV +1.3%）。"),
             "q260805", "SEC 10-Q"),
        node("2026-11-03", "earn", "e_q3", "SEC 8-K Ex. 99.1", B("Q3 2026 results (after the close)", "2026 年三季度业绩（收盘后）"),
             B("Released after the close; neither the release nor the 10-Q mentions the incident. AMGN +3.7% on 4 November (XLV +3.1%).",
               "收盘后发布；新闻稿和 10-Q 都没有提到事件。11月4日 AMGN 上涨 3.7%（XLV +3.1%）。")),
    ],
    ex=dict(
        title=B("AMGN slipped 1.6% after the Friday-evening 8-K and rose 26% over the rest of the window",
                "周五晚间 8-K 后 AMGN 下跌 1.6%，之后整个窗口上涨 26%"),
        src=short_window(exsrc("31 Jul 2026", "2026年7月31日", "XLV", "SEC EDGAR", "SEC EDGAR", after_close=True), 90)),
    story=dict(
        h=B("A small fall, then a long rise", "小幅下跌，之后持续上涨"),
        ps=[
            B("Amgen decided on 29 July 2026 that the incident was material and filed the 8-K after the close on Friday 31 July. AMGN fell 1.6% on 3 August against −0.2% for the health-care ETF; over the two days around the filing it lost 2.3% against −0.8% for XLV, while SPY rose 2.2%. <a data-src='k8_1'></a>",
              "Amgen 于 2026年7月29日 认定事件重大，7月31日（周五）收盘后提交 8-K。8月3日 AMGN 下跌 1.6%，医疗保健 ETF 下跌 0.2%；申报前后两天 AMGN 下跌 2.3%，XLV 下跌 0.8%，SPY 上涨 2.2%。 <a data-src='k8_1'></a>"),
            B("Second-quarter results came after the close on 4 August, and AMGN rose 4.6% on 5 August. The largest move in the window, −10.1% on 8 September, came on a day with no Amgen filing. From the close on 31 July to 8 December 2026 AMGN gained 26.4%, against −2.8% for SPY and +14.3% for XLV. <a data-src='e_q2'></a> <a data-src='e_q3'></a>",
              "8月4日 收盘后发布二季度业绩，8月5日 AMGN 上涨 4.6%。窗口内最大的波动是 9月8日 的 −10.1%，当天 Amgen 没有申报。从 7月31日收盘到 2026年12月8日，AMGN 上涨 26.4%，SPY 下跌 2.8%，XLV 上涨 14.3%。 <a data-src='e_q2'></a> <a data-src='e_q3'></a>"),
            press(90),
        ]),
    sources=[
        ("e_q2", "8-K Ex. 99.1 (Q2 2026 results) · 4 Aug 2026", "8-K 附件 99.1（2026 年二季度业绩）· 2026年8月4日"),
        ("e_q3", "8-K Ex. 99.1 (Q3 2026 results) · 3 Nov 2026", "8-K 附件 99.1（2026 年三季度业绩）· 2026年11月3日"),
    ],
)

# ---------------------------------------------------------------- ASTH
AS = "https://www.sec.gov/Archives/edgar/data/1083446/"
CASES["ASTH"] = dict(
    base="2026-09-23", peers=["SPY", "XLV"],
    src={
        "s_0923": AS + "000110465926109822/tm2625986d1_ex99-1.htm",
        "e_q3": AS + "000110465926123331/tm2629047d1_ex99-1.htm",
    },
    nodes=[
        node("2026-09-23", "sec", "k8_1", "SEC 8-K", B("Item 1.05 8-K (before the open)", "Item 1.05 8-K（开盘前提交）"),
             B("Filed before the open, the day after the materiality decision: phone-based social engineering; confidential data accessed or acquired; no material financial effect expected. Updated investor slides followed the same morning. ASTH −2.2% that day (XLV −0.6%) and +0.3% on 24 September.",
               "开盘前提交，距认定重大一天：电话社会工程攻击；机密数据被访问或获取；预计没有重大财务影响。当天上午又提交了更新的投资者演示材料。当天 ASTH 下跌 2.2%（XLV −0.6%），9月24日 上涨 0.3%。")),
        node("2026-11-05", "earn", "e_q3", "SEC 8-K Ex. 99.1", B("Q3 2026 results; 10-Q reports class actions (after the close)", "2026 年三季度业绩；10-Q 披露集体诉讼（收盘后）"),
             B("Released after the close: full-year guidance narrowed; the release does not mention the incident. The 10-Q filed the next morning reports several putative class actions and no loss provision. ASTH −11.6% on 6 November (XLV −0.1%).",
               "收盘后发布：收窄全年指引；新闻稿没有提到事件。次日上午提交的 10-Q 披露多起集体诉讼，未计提损失准备。11月6日 ASTH 下跌 11.6%（XLV −0.1%）。"),
             "q261106", "SEC 10-Q"),
    ],
    ex=dict(
        title=B("ASTH fell 2.2% on the day of the pre-open 8-K; its larger falls came on 17 September and after third-quarter results",
                "开盘前 8-K 当天 ASTH 下跌 2.2%；更大的跌幅出现在 9月17日 和三季度业绩之后"),
        src=short_window(before_open(exsrc("23 Sep 2026", "2026年9月23日", "XLV", "SEC EDGAR", "SEC EDGAR")), 53)),
    story=dict(
        h=B("A filing before the open, a small fall", "开盘前申报，小幅下跌"),
        ps=[
            B("Astrana decided on 22 September 2026 that the incident was material; ASTH rose 4.7% that day. The 8-K came before the open on 23 September, and ASTH fell 2.2% against −0.6% for the health-care ETF; over the two days from the close on 22 September it lost 1.9% while XLV was flat. Because the filing preceded the open, the chart is rebased at the close on 23 September, after the first reaction. <a data-src='k8_1'></a>",
              "Astrana 于 2026年9月22日 认定事件重大，当天 ASTH 上涨 4.7%。8-K 于 9月23日 开盘前提交，当天 ASTH 下跌 2.2%，医疗保健 ETF 下跌 0.6%；从 9月22日收盘起两天合计下跌 1.9%，XLV 持平。由于申报在开盘前，图表以 9月23日 收盘为基准，已在第一次反应之后。 <a data-src='k8_1'></a>"),
            B("The 8-K was the second unusual day that month: ASTH had fallen 9.0% on 17 September, with no Astrana filing. After third-quarter results it fell 11.6%; the release narrowed guidance and does not mention the incident, while the 10-Q filed the next morning reported several class actions over it. From the close on 23 September to 8 December 2026 ASTH lost 12.3%, against −5.7% for SPY and +9.7% for XLV. <a data-src='s_0923'></a> <a data-src='e_q3'></a> <a data-src='q261106'></a>",
              "这份 8-K 是当月第二个异常交易日：9月17日 ASTH 已下跌 9.0%，当天 Astrana 没有申报。三季度业绩后下跌 11.6%；新闻稿收窄了指引，没有提到事件，次日上午提交的 10-Q 披露了与事件相关的多起集体诉讼。从 9月23日收盘到 2026年12月8日，ASTH 下跌 12.3%，SPY 下跌 5.7%，XLV 上涨 9.7%。 <a data-src='s_0923'></a> <a data-src='e_q3'></a> <a data-src='q261106'></a>"),
            press(53),
        ]),
    sources=[
        ("s_0923", "8-K Ex. 99.1 (investor presentation) · 23 Sep 2026", "8-K 附件 99.1（投资者演示材料）· 2026年9月23日"),
        ("e_q3", "8-K Ex. 99.1 (Q3 2026 results) · 5 Nov 2026", "8-K 附件 99.1（2026 年三季度业绩）· 2026年11月5日"),
    ],
)


def main(ids):
    b2.CASES.update(CASES)
    b2.WITH_COST.update(WITH_COST)
    b2.ABOUT = ABOUT
    b2.main(ids or list(CASES))


if __name__ == "__main__":
    main(sys.argv[1:])
