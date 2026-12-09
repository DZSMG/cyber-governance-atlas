"""python -I scripts/cases/build_price_batch5.py [ID ...]

Write data/cases/price_<T>.json for batch 5 (OSUR, NPK, ST, UFPT, IRTC, EGHT). Same format and helpers as
build_price_batch2.py; merge with scripts/cases/merge_price.py <T>.
Figures from scripts/cases/price_stats.py (CHECKS for each ticker).
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import build_price_batch2 as b2  # noqa: E402
import build_price_batch4 as b4  # noqa: E402

B, node, exsrc, ROOT = b2.B, b2.node, b2.exsrc, b2.ROOT
short_window = b4.short_window
ABOUT = b2.ABOUT.replace("2026-12-08, batch 2", "2026-12-09, batch 5")

# Cases whose page also carries a cost chart (deep module): price becomes C3.
WITH_COST = {"IRTC"}
CASES = {}

NO_PRESS = B("All moves are computed from daily adjusted closes (Tiingo). No bylined Reuters, AP, WSJ, Bloomberg, CNBC or S&amp;P Global report of the filing was found; the reports found online come from security trade sites, so the chart has no press markers and no press figure to compare with.",
             "所有涨跌幅均按 Tiingo 的日调整收盘价计算。没有找到路透社、美联社、华尔街日报、彭博社、CNBC 或标普全球对这份申报的署名报道；网上能找到的报道都来自安全行业网站，因此图中没有媒体标记，也没有可对照的媒体数字。")

# ---------------------------------------------------------------- OSUR
OS = "https://www.sec.gov/Archives/edgar/data/1116463/"
CASES["OSUR"] = dict(
    base="2024-04-12", peers=["SPY", "XLV"],
    src={
        "e_q1": OS + "000162828024021671/pressreleaseq12024.htm",
        "e_q2": OS + "000111646324000034/pressreleaseq22024.htm",
    },
    nodes=[
        node("2024-04-12", "sec", "k8_1", "SEC 8-K", B("Item 1.05 8-K (after the close)", "Item 1.05 8-K（收盘后提交）"),
             B("Filed after the close, 16 days after the company became aware: files exfiltrated; systems operational; no material impact expected. OSUR had fallen 4.3% during the day (XLV −1.5%) and fell 2.0% on 15 April (XLV −0.2%).",
               "收盘后提交，距发现 16 天：文件被窃取；系统正常运行；预计没有重大影响。OSUR 当天盘中已下跌 4.3%（XLV −1.5%），4月15日 再跌 2.0%（XLV −0.2%）。")),
        node("2024-05-08", "earn", "e_q1", "SEC 8-K Ex. 99.1", B("Q1 2024 results (after the close)", "2024 年一季度业绩（收盘后）"),
             B("Released after the close; the release and the 10-Q filed the next day do not mention the incident. OSUR −5.0% on 9 May (XLV +0.9%).",
               "收盘后发布；新闻稿和次日提交的 10-Q 都没有提到事件。5月9日 OSUR 下跌 5.0%（XLV +0.9%）。")),
        node("2024-08-06", "earn", "e_q2", "SEC 8-K Ex. 99.1", B("Q2 2024 results (after the close)", "2024 年二季度业绩（收盘后）"),
             B("Released after the close. OSUR +0.5% on 7 August (XLV −1.0%).",
               "收盘后发布。8月7日 OSUR 上涨 0.5%（XLV −1.0%）。")),
    ],
    ex=dict(
        title=B("OSUR fell 6.2% over the two days around the after-hours 8-K, against −1.7% for XLV, and lost 26% over the window",
                "收盘后 8-K 前后两天 OSUR 下跌 6.2%（XLV −1.7%），整个窗口下跌 26%"),
        src=exsrc("12 Apr 2024", "2024年4月12日", "XLV", "SEC EDGAR", "SEC EDGAR", after_close=True)),
    story=dict(
        h=B("A fall on the filing day, before the filing", "申报当天的下跌发生在申报之前"),
        ps=[
            B("OraSure filed its 8-K after the close on 12 April 2024. The shares had already fallen 4.3% that day, with the health-care ETF down 1.5%, and fell another 2.0% on 15 April. Over the two days OSUR lost 6.2% against −1.7% for XLV. Between awareness on 27 March and the filing it lost 9.2%. <a data-src='k8_1'></a>",
              "OraSure 于 2024年4月12日 收盘后提交 8-K。当天股价已下跌 4.3%，医疗保健 ETF 下跌 1.5%；4月15日 再跌 2.0%。两天合计 OSUR 下跌 6.2%，XLV 下跌 1.7%。从 3月27日 发现事件到申报，OSUR 下跌 9.2%。 <a data-src='k8_1'></a>"),
            B("The later fall was larger than the filing-day move and came without any further incident disclosure: −5.0% after first-quarter results and −8.1% on both 9 August and 6 September. From the close on 12 April to 3 October 2024 OSUR lost 26.1%, against +11.9% for SPY and +9.9% for XLV. The SEC staff letters about the 8-K (May–December 2024) were not public during the window. <a data-src='e_q1'></a> <a data-src='e_q2'></a>",
              "之后的跌幅大于申报日，而且期间没有再披露事件信息：一季度业绩后下跌 5.0%，8月9日 和 9月6日 各下跌 8.1%。从 4月12日收盘到 2024年10月3日，OSUR 下跌 26.1%，SPY 上涨 11.9%，XLV 上涨 9.9%。SEC 工作人员就 8-K 的函件（2024 年 5 至 12 月）在窗口内尚未公开。 <a data-src='e_q1'></a> <a data-src='e_q2'></a>"),
            NO_PRESS,
        ]),
    sources=[
        ("e_q1", "8-K Ex. 99.1 (Q1 2024 results) · 8 May 2024", "8-K 附件 99.1（2024 年一季度业绩）· 2024年5月8日"),
        ("e_q2", "8-K Ex. 99.1 (Q2 2024 results) · 6 Aug 2024", "8-K 附件 99.1（2024 年二季度业绩）· 2024年8月6日"),
    ],
)

# ---------------------------------------------------------------- NPK
NP = "https://www.sec.gov/Archives/edgar/data/80172/"
CASES["NPK"] = dict(
    base="2025-03-06", peers=["SPY", "XLI"],
    src={
        "e_q1": NP + "000143774925015084/ex_811060.htm",
    },
    nodes=[
        node("2025-03-06", "sec", "k8_1", "SEC 8-K", B("Item 1.05 8-K (after the close)", "Item 1.05 8-K（收盘后提交）"),
             B("Filed after the close, five days after the outage: shipping, receiving and some manufacturing hit; the incident could have a material impact. NPK −3.8% on 7 March (XLI +1.2%).",
               "收盘后提交，距停机五天：发货、收货和部分生产受影响；事件可能产生重大影响。3月7日 NPK 下跌 3.8%（XLI +1.2%）。")),
        node("2025-03-14", "sec", "k250314", "SEC 10-K", B("10-K for 2024 (after the close)", "2024 年 10-K（收盘后）"),
             B("Repeats that the incident could have a material impact and that the forensic investigation continues. NPK −0.3% on 17 March (XLI +1.4%).",
               "重申事件可能产生重大影响，取证调查仍在进行。3月17日 NPK 下跌 0.3%（XLI +1.4%）。")),
        node("2025-05-07", "earn", "e_q1", "SEC 8-K Ex. 99.1", B("Q1 2025 results (during trading)", "2025 年一季度业绩（交易时段内）"),
             B("Released at about 3 p.m. New York time: sales up 35%; the release and the 10-Q do not mention the incident. NPK −0.2% that day and +2.4% on 8 May (XLI +1.4%).",
               "约纽约时间下午 3 点发布：销售额增长 35%；新闻稿和 10-Q 都没有提到事件。当天 NPK 下跌 0.2%，5月8日 上涨 2.4%（XLI +1.4%）。")),
    ],
    ex=dict(
        title=B("NPK fell 6.0% over the two days around the after-hours 8-K while XLI rose 0.3%; it recovered with the market over the window",
                "收盘后 8-K 前后两天 NPK 下跌 6.0%，XLI 上涨 0.3%；之后随大盘回升"),
        src=exsrc("6 Mar 2025", "2025年3月6日", "XLI", "SEC EDGAR", "SEC EDGAR", after_close=True)),
    story=dict(
        h=B("A fall after the filing, then no gap", "申报后下跌，之后差距消失"),
        ps=[
            B("National Presto’s systems went down on Saturday 1 March 2025; the 8-K came after the close on 6 March. From the close before the outage to the filing day NPK lost 8.2%, against −2.7% for the industrials ETF, and it fell 3.8% the day after the filing while XLI rose 1.2%. Over the two days around the filing NPK lost 6.0% against +0.3% for XLI. <a data-src='k8_1'></a>",
              "National Presto 的系统于 2025年3月1日（周六）停机；8-K 于 3月6日 收盘后提交。从停机前收盘到申报当天，NPK 下跌 8.2%，工业 ETF 下跌 2.7%；申报次日 NPK 再跌 3.8%，XLI 上涨 1.2%。申报前后两天 NPK 下跌 6.0%，XLI 上涨 0.3%。 <a data-src='k8_1'></a>"),
            B("No later 8-K or 10-Q mentioned the incident, and the 10-K for 2025, filed a year later, said the investigation found no material impact. From the close on 6 March to 27 August 2025 NPK gained 16.0%, in line with XLI (+16.1%; SPY +13.6%). The largest later moves (+7.9% on 9 June, −7.9% on 28 July) came on days with no NPK filing. <a data-src='e_q1'></a> <a data-src='k260313'></a>",
              "之后的 8-K 和 10-Q 都没有再提到事件，一年后提交的 2025 年 10-K 称调查未发现重大影响。从 3月6日收盘到 2025年8月27日，NPK 上涨 16.0%，与 XLI（+16.1%）持平（SPY +13.6%）。之后最大的波动（6月9日 +7.9%，7月28日 −7.9%）当天 NPK 都没有申报。 <a data-src='e_q1'></a> <a data-src='k260313'></a>"),
            NO_PRESS,
        ]),
    sources=[
        ("e_q1", "8-K Ex. 99.1 (Q1 2025 results) · 7 May 2025", "8-K 附件 99.1（2025 年一季度业绩）· 2025年5月7日"),
    ],
)

# ---------------------------------------------------------------- ST
SN = "https://www.sec.gov/Archives/edgar/data/1477294/"
CASES["ST"] = dict(
    base="2025-04-09", peers=["SPY", "XLI"],
    src={
        "e_q1": SN + "000147729425000065/q125pressrelease.htm",
        "e_q2": SN + "000147729425000118/q225pressrelease.htm",
    },
    nodes=[
        node("2025-04-09", "sec", "k8_1", "SEC 8-K", B("Item 1.05 8-K (after the close)", "Item 1.05 8-K（收盘后提交）"),
             B("Filed after the close, three days after the ransomware attack: devices encrypted, network taken offline, operations disrupted; no material impact expected for the second quarter. The day was the tariff-pause rally (SPY +10.5%); ST −6.9% on 10 April (XLI −2.6%).",
               "勒索软件攻击三天后、收盘后提交：设备被加密，网络下线，运营中断；预计对二季度没有重大影响。当天是关税暂停引发的大涨（SPY +10.5%）；4月10日 ST 下跌 6.9%（XLI −2.6%）。")),
        node("2025-05-08", "earn", "e_q1", "SEC 8-K Ex. 99.1", B("Q1 2025 results; 10-Q says files were taken", "2025 年一季度业绩；10-Q 称文件被窃取"),
             B("Released after the close; the 10-Q filed the same evening says files were taken and that no material impact is expected for the quarter or the year. ST +13.8% on 9 May (XLI +0.1%).",
               "收盘后发布；当晚提交的 10-Q 称文件被窃取，并预计对当季和全年没有重大影响。5月9日 ST 上涨 13.8%（XLI +0.1%）。"),
             "q250508", "SEC 10-Q"),
        node("2025-07-29", "earn", "e_q2", "SEC 8-K Ex. 99.1", B("Q2 2025 results; 10-Q says no material impact", "2025 年二季度业绩；10-Q 称没有重大影响"),
             B("Released after the close; the 10-Q says the incident did not have a material impact on the half-year. ST −3.6% on 30 July (XLI −0.5%).",
               "收盘后发布；10-Q 称事件对上半年没有重大影响。7月30日 ST 下跌 3.6%（XLI −0.5%）。"),
             "q250729", "SEC 10-Q"),
    ],
    ex=dict(
        title=B("The 8-K came on the day of the tariff-pause rally; ST fell 6.9% the next day, but tariff news dominates the chart",
                "8-K 恰逢关税暂停引发的大涨日；次日 ST 下跌 6.9%，但图中主导波动的是关税消息"),
        src=exsrc("9 Apr 2025", "2025年4月9日", "XLI", "SEC EDGAR", "SEC EDGAR", after_close=True)),
    story=dict(
        h=B("A filing lost in the tariff swings", "淹没在关税波动中的申报"),
        ps=[
            B("Sensata was hit by ransomware on Sunday 6 April 2025, in the week of the US tariff announcements: ST had fallen 17.7% on 3 April and 7.6% on 4 April. It rose 1.0% on 7 April and fell 6.4% on 8 April (XLI −0.8%). The 8-K came after the close on 9 April, the day of the tariff pause, when ST rose 18.0% and SPY 10.5%. On 10 April ST fell 6.9% against −2.6% for XLI. <a data-src='k8_1'></a>",
              "Sensata 于 2025年4月6日（周日）遭勒索软件攻击，正值美国宣布关税的那一周：ST 在 4月3日 下跌 17.7%，4月4日 下跌 7.6%。4月7日 上涨 1.0%，4月8日 下跌 6.4%（XLI −0.8%）。8-K 于 4月9日 收盘后提交，当天关税暂停，ST 上涨 18.0%，SPY 上涨 10.5%。4月10日 ST 下跌 6.9%，XLI 下跌 2.6%。 <a data-src='k8_1'></a>"),
            B("The 8-K day was dominated by the tariff pause, so the two-day move (+9.9%, against +6.1% for XLI) says little about the incident. After first-quarter results ST rose 13.8%. From the close on 9 April to 1 October 2025 it gained 47.7%, against +22.5% for SPY and +22.2% for XLI. <a data-src='e_q1'></a> <a data-src='e_q2'></a>",
              "8-K 当天的行情由关税暂停主导，所以两日涨跌（+9.9%，XLI +6.1%）很难反映事件本身。一季度业绩后 ST 上涨 13.8%。从 4月9日收盘到 2025年10月1日，ST 上涨 47.7%，SPY 上涨 22.5%，XLI 上涨 22.2%。 <a data-src='e_q1'></a> <a data-src='e_q2'></a>"),
            NO_PRESS,
        ]),
    sources=[
        ("e_q1", "8-K Ex. 99.1 (Q1 2025 results) · 8 May 2025", "8-K 附件 99.1（2025 年一季度业绩）· 2025年5月8日"),
        ("e_q2", "8-K Ex. 99.1 (Q2 2025 results) · 29 Jul 2025", "8-K 附件 99.1（2025 年二季度业绩）· 2025年7月29日"),
    ],
)

# ---------------------------------------------------------------- UFPT
UF = "https://www.sec.gov/Archives/edgar/data/914156/"
CASES["UFPT"] = dict(
    base="2026-02-24", peers=["SPY", "XLV"],
    src={
        "e_q4": UF + "000162828026011150/ufpt-20260224x8kxexx991.htm",
        "e_q1": UF + "000162828026029906/ufpt-20260504x8kxexx991.htm",
        "e_q2": UF + "000162828026051846/ufpt-20260803x8kxexx991.htm",
    },
    nodes=[
        node("2026-02-24", "sec", "k8_1", "SEC 8-K", B("Item 1.05 8-K with Q4 results (after the close)", "Item 1.05 8-K 与四季度业绩同时提交（收盘后）"),
             B("Filed after the close, one minute after the fourth-quarter results, ten days after detection: data stolen or destroyed; operations continued; costs largely insured. UFPT −0.2% on 25 February (XLV 0.0%) and −10.2% on 26 February, with no UFPT filing that day.",
               "收盘后提交，比四季度业绩晚一分钟，距发现十天：数据被窃取或销毁；运营持续；成本大部分有保险。2月25日 UFPT 下跌 0.2%（XLV 持平），2月26日 下跌 10.2%，当天 UFPT 没有申报。"),
             "e_q4", "SEC 8-K Ex. 99.1"),
        node("2026-05-04", "earn", "e_q1", "SEC 8-K Ex. 99.1", B("Q1 2026 results (after the close)", "2026 年一季度业绩（收盘后）"),
             B("Released after the close; the 10-Q repeats that the incident is not reasonably likely to be material. UFPT +10.3% on 5 May (XLV +0.4%).",
               "收盘后发布；10-Q 重申事件不太可能产生重大影响。5月5日 UFPT 上涨 10.3%（XLV +0.4%）。")),
        node("2026-08-03", "earn", "e_q2", "SEC 8-K Ex. 99.1", B("Q2 2026 results (after the close)", "2026 年二季度业绩（收盘后）"),
             B("Released after the close: sales up 15%. UFPT +25.2% on 4 August (XLV −0.1%).",
               "收盘后发布：销售额增长 15%。8月4日 UFPT 上涨 25.2%（XLV −0.1%）。")),
    ],
    ex=dict(
        title=B("The 8-K came with fourth-quarter results and left UFPT almost flat; the larger falls came on days with no filing",
                "8-K 与四季度业绩同时发布，UFPT 几乎没动；更大的跌幅出现在没有申报的日子"),
        src=exsrc("24 Feb 2026", "2026年2月24日", "XLV", "SEC EDGAR", "SEC EDGAR", after_close=True)),
    story=dict(
        h=B("Filed with the results", "与业绩一起提交"),
        ps=[
            B("UFP Technologies detected the intrusion on Saturday 14 February 2026 and filed the 8-K after the close on 24 February, a minute after its fourth-quarter results, so the next day’s move mixes both. UFPT fell 0.2% on 25 February, with XLV flat; over the two days it lost 0.7% against −0.4% for XLV. <a data-src='k8_1'></a> <a data-src='e_q4'></a>",
              "UFP Technologies 于 2026年2月14日（周六）发现入侵，2月24日 收盘后提交 8-K，比四季度业绩晚一分钟，所以次日的波动同时反映了两者。2月25日 UFPT 下跌 0.2%，XLV 持平；两天合计下跌 0.7%，XLV 下跌 0.4%。 <a data-src='k8_1'></a> <a data-src='e_q4'></a>"),
            B("The two largest falls around the filing came on days with no UFPT filing: −9.4% on 19 February, before the 8-K, and −10.2% on 26 February. Later results drove large rises (+10.3% on 5 May, +25.2% on 4 August). From the close on 24 February to 17 August 2026 UFPT gained 33.6%, against +13.0% for SPY and +6.7% for XLV. <a data-src='e_q1'></a> <a data-src='e_q2'></a>",
              "申报前后两次最大的跌幅当天 UFPT 都没有申报：8-K 之前的 2月19日 −9.4%，以及 2月26日 −10.2%。之后的业绩带来大幅上涨（5月5日 +10.3%，8月4日 +25.2%）。从 2月24日收盘到 2026年8月17日，UFPT 上涨 33.6%，SPY 上涨 13.0%，XLV 上涨 6.7%。 <a data-src='e_q1'></a> <a data-src='e_q2'></a>"),
            NO_PRESS,
        ]),
    sources=[
        ("e_q4", "8-K Ex. 99.1 (Q4 2025 results) · 24 Feb 2026", "8-K 附件 99.1（2025 年四季度业绩）· 2026年2月24日"),
        ("e_q1", "8-K Ex. 99.1 (Q1 2026 results) · 4 May 2026", "8-K 附件 99.1（2026 年一季度业绩）· 2026年5月4日"),
        ("e_q2", "8-K Ex. 99.1 (Q2 2026 results) · 3 Aug 2026", "8-K 附件 99.1（2026 年二季度业绩）· 2026年8月3日"),
    ],
)

# ---------------------------------------------------------------- IRTC
IR = "https://www.sec.gov/Archives/edgar/data/1388658/"
CASES["IRTC"] = dict(
    base="2026-06-15", peers=["SPY", "XLV"],
    src={
        "e_q2": IR + "000138865826000070/irtcq22026ex991pressrelease.htm",
        "e_q3": IR + "000138865826000093/irtcq32026ex991pressrelease.htm",
    },
    nodes=[
        node("2026-06-15", "sec", "k8_1", "SEC 8-K", B("Item 1.05 8-K (after the close)", "Item 1.05 8-K（收盘后提交）"),
             B("Filed after the close, seven days after the activity was identified: an extortion demand, patient data taken, the incident declared material on 10 June because of the volume of data. IRTC −4.3% on 16 June (XLV 0.0%) and −6.5% on 17 June (XLV −1.5%).",
               "收盘后提交，距发现七天：攻击者勒索，患者数据被窃取，公司于 6月10日 因数据量认定事件重大。6月16日 IRTC 下跌 4.3%（XLV 持平），6月17日 再跌 6.5%（XLV −1.5%）。")),
        node("2026-08-06", "earn", "e_q2", "SEC 8-K Ex. 99.1", B("Q2 2026 results (after the close)", "2026 年二季度业绩（收盘后）"),
             B("Released after the close; the 10-Q reports $0.7 million of incident costs and three class actions. IRTC −0.2% on 7 August (XLV +0.8%).",
               "收盘后发布；10-Q 披露事件成本 70 万美元和三起集体诉讼。8月7日 IRTC 下跌 0.2%（XLV +0.8%）。"),
             "q260806", "SEC 10-Q"),
        node("2026-11-05", "earn", "e_q3", "SEC 8-K Ex. 99.1", B("Q3 2026 results (after the close)", "2026 年三季度业绩（收盘后）"),
             B("Released after the close: guidance raised; $49.8 million of litigation settlements in the quarter; incident costs $0.1 million. IRTC −30.7% on 6 November (XLV −0.1%).",
               "收盘后发布：上调全年指引；当季诉讼和解费用 4,980 万美元；事件成本 10 万美元。11月6日 IRTC 下跌 30.7%（XLV −0.1%）。"),
             "q261105", "SEC 10-Q"),
    ],
    ex=dict(
        title=B("IRTC fell 4.3% the day after the 8-K and 6.5% the day after that; its largest fall came five months later, with third-quarter results",
                "8-K 次日 IRTC 下跌 4.3%，再下一日下跌 6.5%；最大跌幅出现在五个月后的三季度业绩"),
        src=exsrc("15 Jun 2026", "2026年6月15日", "XLV", "SEC EDGAR", "SEC EDGAR", after_close=True)),
    story=dict(
        h=B("A fall after the filing, not before it", "下跌在申报之后，而不是之前"),
        ps=[
            B("iRhythm identified the activity on 8 June 2026, received an extortion message on 9 June and decided on 10 June that the incident was material; the 8-K came after the close on 15 June. Before the filing IRTC rose 5.2% (XLV −0.1%), including +6.1% on 9 June. After it, IRTC fell 4.3% on 16 June and 6.5% on 17 June; over the two days around the filing it lost 4.2% against −0.6% for XLV. <a data-src='k8_1'></a>",
              "iRhythm 于 2026年6月8日 发现异常活动，6月9日 收到勒索信息，6月10日 认定事件重大；8-K 于 6月15日 收盘后提交。申报前 IRTC 上涨 5.2%（XLV −0.1%），其中 6月9日 上涨 6.1%。申报后 6月16日 下跌 4.3%，6月17日 下跌 6.5%；申报前后两天下跌 4.2%，XLV 下跌 0.6%。 <a data-src='k8_1'></a>"),
            B("The largest move in the window came after third-quarter results on 5 November: −30.7%, although the release raised guidance and gave only $0.1 million of incident costs for the quarter; the quarter also carried $49.8 million of litigation settlements. No filing links that fall to the incident. From the close on 15 June to 4 December 2026 IRTC lost 11.2%, against −3.1% for SPY and +22.2% for XLV. <a data-src='e_q2'></a> <a data-src='e_q3'></a>",
              "窗口内最大的波动出现在 11月5日 三季度业绩之后：−30.7%，尽管新闻稿上调了指引，当季事件成本只有 10 万美元；当季还有 4,980 万美元的诉讼和解费用。没有任何申报把这次下跌与事件联系起来。从 6月15日收盘到 2026年12月4日，IRTC 下跌 11.2%，SPY 下跌 3.1%，XLV 上涨 22.2%。 <a data-src='e_q2'></a> <a data-src='e_q3'></a>"),
            NO_PRESS,
        ]),
    sources=[
        ("e_q2", "8-K Ex. 99.1 (Q2 2026 results) · 6 Aug 2026", "8-K 附件 99.1（2026 年二季度业绩）· 2026年8月6日"),
        ("e_q3", "8-K Ex. 99.1 (Q3 2026 results) · 5 Nov 2026", "8-K 附件 99.1（2026 年三季度业绩）· 2026年11月5日"),
    ],
)

# ---------------------------------------------------------------- EGHT
EG = "https://www.sec.gov/Archives/edgar/data/1023731/"
CASES["EGHT"] = dict(
    base="2026-06-23", peers=["SPY", "XLK"],
    src={
        "e_q1": EG + "000102373126000107/fy27_q1x8-kexhibitx991.htm",
        "e_q2": EG + "000102373126000166/q2278-kexhibit991.htm",
    },
    nodes=[
        node("2026-06-23", "sec", "k8_1", "SEC 8-K", B("Item 1.05 8-K (after the close)", "Item 1.05 8-K（收盘后提交）"),
             B("Filed after the close, ten days after notice: data taken from Salesforce through the Klue integration; reportable because of the information, not expected to be material. EGHT +3.6% on 24 June (XLK −0.6%).",
               "收盘后提交，距接到通知十天：数据经 Klue 集成从 Salesforce 被窃取；因信息性质而申报，预计不会产生重大影响。6月24日 EGHT 上涨 3.6%（XLK −0.6%）。")),
        node("2026-08-04", "earn", "e_q1", "SEC 8-K Ex. 99.1", B("Q1 fiscal 2027 results (after the close)", "2027 财年一季度业绩（收盘后）"),
             B("Released after the close; neither the release nor the 10-Q mentions the incident. EGHT +3.1% on 5 August (XLK −0.5%).",
               "收盘后发布；新闻稿和 10-Q 都没有提到事件。8月5日 EGHT 上涨 3.1%（XLK −0.5%）。")),
        node("2026-11-04", "earn", "e_q2", "SEC 8-K Ex. 99.1", B("Q2 fiscal 2027 results (after the close)", "2027 财年二季度业绩（收盘后）"),
             B("Released after the close. EGHT −0.4% on 5 November, a day when XLK fell 8.0%.",
               "收盘后发布。11月5日 EGHT 下跌 0.4%，当天 XLK 下跌 8.0%。")),
    ],
    ex=dict(
        title=B("EGHT rose 3.6% the day after the 8-K; it had fallen 6.7% between notice and filing",
                "8-K 次日 EGHT 上涨 3.6%；从接到通知到申报下跌 6.7%"),
        src=short_window(exsrc("23 Jun 2026", "2026年6月23日", "XLK", "SEC EDGAR", "SEC EDGAR", after_close=True), 117)),
    story=dict(
        h=B("A rise after the filing", "申报后上涨"),
        ps=[
            B("8x8 was told of the intrusion on Saturday 13 June 2026 and filed the 8-K after the close on 23 June. Between notice and filing EGHT lost 6.7% while the technology ETF was flat (−0.2%), including −3.5% on the filing day. The next day EGHT rose 3.6% against −0.6% for XLK, so the two days around the filing were flat for EGHT (0.0%) against −4.7% for XLK. <a data-src='k8_1'></a>",
              "8x8 于 2026年6月13日（周六）获知入侵，6月23日 收盘后提交 8-K。从接到通知到申报，EGHT 下跌 6.7%，科技 ETF 基本持平（−0.2%），其中申报当天下跌 3.5%。次日 EGHT 上涨 3.6%，XLK 下跌 0.6%，因此申报前后两天 EGHT 持平（0.0%），XLK 下跌 4.7%。 <a data-src='k8_1'></a>"),
            B("Neither later 10-Q mentions the incident. The largest later moves came on days with no 8x8 filing (−9.2% on 15 July, −9.8% on 22 July, +15.1% on 23 September). From the close on 23 June to 8 December 2026 EGHT gained 24.1%, against −1.0% for SPY and −13.3% for XLK. <a data-src='e_q1'></a> <a data-src='e_q2'></a>",
              "之后的两份 10-Q 都没有提到事件。之后最大的波动当天 8x8 都没有申报（7月15日 −9.2%，7月22日 −9.8%，9月23日 +15.1%）。从 6月23日收盘到 2026年12月8日，EGHT 上涨 24.1%，SPY 下跌 1.0%，XLK 下跌 13.3%。 <a data-src='e_q1'></a> <a data-src='e_q2'></a>"),
            B("All moves are computed from daily adjusted closes (Tiingo). No bylined Reuters, AP, WSJ, Bloomberg, CNBC or S&amp;P Global report of the filing was found; the reports found online come from security trade sites, so the chart has no press markers and no press figure to compare with. The window is incomplete: prices end on 8 December 2026, about 117 trading days after the 8-K rather than 120.",
              "所有涨跌幅均按 Tiingo 的日调整收盘价计算。没有找到路透社、美联社、华尔街日报、彭博社、CNBC 或标普全球对这份申报的署名报道；网上能找到的报道都来自安全行业网站，因此图中没有媒体标记，也没有可对照的媒体数字。窗口未满：股价数据截至 2026年12月8日，为 8-K 后约 117 个交易日，而不是 120 个。"),
        ]),
    sources=[
        ("e_q1", "8-K Ex. 99.1 (Q1 fiscal 2027 results) · 4 Aug 2026", "8-K 附件 99.1（2027 财年一季度业绩）· 2026年8月4日"),
        ("e_q2", "8-K Ex. 99.1 (Q2 fiscal 2027 results) · 4 Nov 2026", "8-K 附件 99.1（2027 财年二季度业绩）· 2026年11月4日"),
    ],
)


def main(ids):
    b2.CASES.update(CASES)
    b2.WITH_COST.update(WITH_COST)
    b2.ABOUT = ABOUT
    b2.main(ids or list(CASES))


if __name__ == "__main__":
    main(sys.argv[1:])
