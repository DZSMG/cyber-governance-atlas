"""Day and period moves for a case from the cached daily adjusted closes (no network).

    python scripts/cases/price_stats.py UNH
    python scripts/cases/price_stats.py CNDT --top 6     # also list the largest daily moves in the window

Writes data/cases/price_stats_<T>.json and prints the table. Peers and the window come from
web/data/prices/<T>.json; all cached files of a symbol are merged (windows of different cases overlap).
"""
import argparse
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
CACHE = ROOT / "data" / "raw" / "prices_cache" / "tiingo"

# (label, start-of-move close date or None for "previous trading day", end date)
CHECKS = {
    "UNH": [
        ("8-K day (22 Feb)", None, "2024-02-22"),
        ("WSJ antitrust report (27 Feb)", None, "2024-02-27"),
        ("Day after CMS final rates (2 Apr)", None, "2024-04-02"),
        ("Q1 results day (16 Apr)", None, "2024-04-16"),
        ("Q2 results day (16 Jul)", None, "2024-07-16"),
        ("Cumulative: close 20 Feb -> close 15 Apr", "2024-02-20", "2024-04-15"),
        ("Cumulative: close 21 Feb -> close 15 Apr", "2024-02-21", "2024-04-15"),
        ("Whole window: close 22 Feb -> close 14 Aug", "2024-02-22", "2024-08-14"),
    ],
    # batch 1 (2026-12-08). Filing times from EDGAR acceptance timestamps (UTC):
    # CNDT, MSFT and SSB filed after the close, so the first market reaction is the next trading day.
    "CNDT": [
        ("Window start to 8-K: 3 Mar -> 14 Apr", "2025-03-03", "2025-04-14"),
        ("Tariff-pause rally (9 Apr)", None, "2025-04-09"),
        ("8-K filing day (14 Apr, filed after the close)", None, "2025-04-14"),
        ("First trading day after the 8-K (15 Apr)", None, "2025-04-15"),
        ("Q1 results day (7 May, before the open)", None, "2025-05-07"),
        ("Day after Q1 results (8 May)", None, "2025-05-08"),
        ("23 May (no company filing)", None, "2025-05-23"),
        ("New board chair (26 Jun)", None, "2025-06-26"),
        ("Day after credit amendment (28 Aug)", None, "2025-08-28"),
        ("Q2 results day (6 Aug)", None, "2025-08-06"),
        ("Powell at Jackson Hole (22 Aug)", None, "2025-08-22"),
        ("Whole window: close 14 Apr -> close 6 Oct", "2025-04-14", "2025-10-06"),
    ],
    "T": [
        ("8-K day (12 Jul, filed before the open)", None, "2024-07-12"),
        ("Next trading day (15 Jul)", None, "2024-07-15"),
        ("Verizon results day (22 Jul)", None, "2024-07-22"),
        ("8-K to eve of Q2 results: 11 Jul -> 23 Jul", "2024-07-11", "2024-07-23"),
        ("Q2 results day (24 Jul)", None, "2024-07-24"),
        ("Day after the Q2 10-Q (26 Jul)", None, "2024-07-26"),
        ("Q3 results day (23 Oct)", None, "2024-10-23"),
        ("Analyst & Investor Day (3 Dec)", None, "2024-12-03"),
        ("Whole window: close 12 Jul -> close 2 Jan", "2024-07-12", "2025-01-02"),
    ],
    "VFC": [
        ("8-K day (18 Dec, filed before the open)", None, "2023-12-18"),
        ("Day after the 8-K/A (19 Jan)", None, "2024-01-19"),
        ("8-K to eve of Q3 results: 15 Dec -> 6 Feb", "2023-12-15", "2024-02-06"),
        ("Day after Q3 results (7 Feb)", None, "2024-02-07"),
        ("Reuters report on Engaged Capital (12 Feb)", None, "2024-02-12"),
        ("Day after Q4 results (23 May)", None, "2024-05-23"),
        ("Whole window: close 18 Dec -> close 11 Jun", "2023-12-18", "2024-06-11"),
    ],
    "FAF": [
        ("Company statement day (21 Dec)", None, "2023-12-21"),
        ("8-K day (22 Dec, filed during trading)", None, "2023-12-22"),
        ("Isolation to eve of Q4 results: 19 Dec -> 7 Feb", "2023-12-19", "2024-02-07"),
        ("First trading day after 8-K/A no. 1 (2 Jan)", None, "2024-01-02"),
        ("First trading day after 8-K/A no. 2 (16 Jan)", None, "2024-01-16"),
        ("Day after Q4 results (8 Feb)", None, "2024-02-08"),
        ("Hot CPI day (10 Apr)", None, "2024-04-10"),
        ("Day after Q1 results (25 Apr)", None, "2024-04-25"),
        ("Whole window: close 22 Dec -> close 17 Jun", "2023-12-22", "2024-06-17"),
    ],
    "MSFT": [
        ("8-K day (19 Jan, filed after the close)", None, "2024-01-19"),
        ("First trading day after the 8-K (22 Jan)", None, "2024-01-22"),
        ("Day after Q2 FY24 results (31 Jan)", None, "2024-01-31"),
        ("8-K/A day (8 Mar, filed before the open)", None, "2024-03-08"),
        ("Day after Q3 FY24 results (26 Apr)", None, "2024-04-26"),
        ("Whole window: close 19 Jan -> close 12 Jul", "2024-01-19", "2024-07-12"),
    ],
    "SSB": [
        ("First trading day after the 8-K (12 Feb)", None, "2024-02-12"),
        ("Hot CPI day (13 Feb)", None, "2024-02-13"),
        ("First trading day after the 8-K/A (1 Apr)", None, "2024-04-01"),
        ("Day after Q1 results (26 Apr)", None, "2024-04-26"),
        ("Independent Bank Group deal (20 May)", None, "2024-05-20"),
        ("Soft CPI day (11 Jul)", None, "2024-07-11"),
        ("Day after Q2 results (25 Jul)", None, "2024-07-25"),
        ("Whole window: close 9 Feb -> close 2 Aug", "2024-02-09", "2024-08-02"),
    ],
    # COR: 8-K 2024-02-27 22:15 UTC and 8-K/A 2024-07-31 20:12 UTC, both after the close; results 8-Ks before the open.
    "COR": [
        ("Q1 FY24 results, before the open (31 Jan)", None, "2024-01-31"),
        ("Change Healthcare: UNH 8-K day (22 Feb)", None, "2024-02-22"),
        ("8-K day, filed after the close (27 Feb)", None, "2024-02-27"),
        ("First trading day after the 8-K (28 Feb)", None, "2024-02-28"),
        ("CEO succession announced (12 Mar)", None, "2024-03-12"),
        ("Q2 FY24 results, before the open (1 May)", None, "2024-05-01"),
        ("Q3 FY24 results, before the open (31 Jul)", None, "2024-07-31"),
        ("First trading day after the 8-K/A (1 Aug)", None, "2024-08-01"),
        ("Learned of theft to 8-K: close 20 Feb -> close 27 Feb", "2024-02-20", "2024-02-27"),
        ("Whole window: close 27 Feb -> close 19 Aug", "2024-02-27", "2024-08-19"),
    ],
    # DBX: 8-K 2024-05-01 20:36 UTC (after the close); results 8-Ks and the 10-Q also after the close.
    "DBX": [
        ("Became aware, not yet public (24 Apr)", None, "2024-04-24"),
        ("Undisclosed period, market down (30 Apr)", None, "2024-04-30"),
        ("8-K day, filed after the close (1 May)", None, "2024-05-01"),
        ("First trading day after the 8-K (2 May)", None, "2024-05-02"),
        ("Day after Q1 results (10 May)", None, "2024-05-10"),
        ("Day after the 10-Q (13 May)", None, "2024-05-13"),
        ("Day after Q2 results (9 Aug)", None, "2024-08-09"),
        ("Aware to 8-K: close 23 Apr -> close 1 May", "2024-04-23", "2024-05-01"),
        ("Whole window: close 1 May -> close 22 Oct", "2024-05-01", "2024-10-22"),
    ],
    # BDN: 8-K 2024-05-07 20:18 UTC (after the close); 8-K/A 2024-05-28 11:42 UTC (before the open);
    # results 8-Ks after the close (17 Apr, 23 Jul, 22 Oct); 10-Q Q2 2024-08-09 15:39 UTC (in trading).
    "BDN": [
        ("Day after Q1 results (18 Apr)", None, "2024-04-18"),
        ("Detection day, not yet public (1 May)", None, "2024-05-01"),
        ("8-K day, filed after the close (7 May)", None, "2024-05-07"),
        ("First trading day after the 8-K (8 May)", None, "2024-05-08"),
        ("8-K/A before the open (28 May)", None, "2024-05-28"),
        ("Day after Q2 results (24 Jul)", None, "2024-07-24"),
        ("10-Q in trading (9 Aug)", None, "2024-08-09"),
        ("Day after Q3 results (23 Oct)", None, "2024-10-23"),
        ("Detection to 8-K: close 30 Apr -> close 7 May", "2024-04-30", "2024-05-07"),
        ("8-K to eve of 8-K/A: close 7 May -> close 24 May", "2024-05-07", "2024-05-24"),
        ("Whole window: close 7 May -> close 28 Oct", "2024-05-07", "2024-10-28"),
    ],
    # SAH: CDK outage 19 Jun 2024 (market holiday); 8.01 8-K 2024-06-21 20:01 UTC and 1.05 8-K 2024-07-05 20:00 UTC
    # (both after the close); Q2 results 2024-08-05 before the open, 8-K/A that day 20:03 UTC (after the close);
    # 10-Q 2024-08-08 after the close; Q3 results 2024-10-24 before the open.
    "SAH": [
        ("First trading day after CDK outage (20 Jun)", None, "2024-06-20"),
        ("8.01 8-K day, filed after the close (21 Jun)", None, "2024-06-21"),
        ("First trading day after the 8.01 8-K (24 Jun)", None, "2024-06-24"),
        ("1.05 8-K day, filed after the close (5 Jul)", None, "2024-07-05"),
        ("First trading day after the 1.05 8-K (8 Jul)", None, "2024-07-08"),
        ("Q2 results before the open; 8-K/A after the close (5 Aug)", None, "2024-08-05"),
        ("First trading day after the 8-K/A (6 Aug)", None, "2024-08-06"),
        ("Day after the 10-Q (9 Aug)", None, "2024-08-09"),
        ("Q3 results before the open (24 Oct)", None, "2024-10-24"),
        ("Outage to 1.05 8-K: close 18 Jun -> close 5 Jul", "2024-06-18", "2024-07-05"),
        ("Whole window: close 5 Jul -> close 24 Dec", "2024-07-05", "2024-12-24"),
    ],
    # HAL: aware 21 Aug 2024; 8.01 8-K 2024-08-22 22:57 UTC (after the close); 1.05 8-K 2024-09-03 10:01 UTC (before
    # the open); Q3 results 2024-11-07 12:08 UTC (before the open); Q4 results 2025-01-22 12:01 UTC (before the open).
    "HAL": [
        ("Aware, not yet public (21 Aug)", None, "2024-08-21"),
        ("8.01 8-K day, filed after the close (22 Aug)", None, "2024-08-22"),
        ("First trading day after the 8.01 8-K (23 Aug)", None, "2024-08-23"),
        ("1.05 8-K before the open (3 Sep)", None, "2024-09-03"),
        ("Q3 results before the open (7 Nov)", None, "2024-11-07"),
        ("Q4 results before the open (22 Jan)", None, "2025-01-22"),
        ("Aware to 1.05 8-K: close 20 Aug -> close 3 Sep", "2024-08-20", "2024-09-03"),
        ("Whole window: close 3 Sep -> close 26 Feb", "2024-09-03", "2025-02-26"),
    ],
    "DNUT": [
        ("Q3 results before the open (7 Nov)", None, "2024-11-07"),
        ("Notified, Black Friday half day (29 Nov)", None, "2024-11-29"),
        ("First trading day after notice (2 Dec)", None, "2024-12-02"),
        ("1.05 8-K before the open (11 Dec)", None, "2024-12-11"),
        ("Day after the 8-K (12 Dec)", None, "2024-12-12"),
        ("Q4 results before the open (25 Feb)", None, "2025-02-25"),
        ("Day after the 10-K (28 Feb)", None, "2025-02-28"),
        ("8.01 8-K before the open (23 Apr)", None, "2025-04-23"),
        ("Q1 results before the open (8 May)", None, "2025-05-08"),
        ("Notice to eve of 8-K: close 27 Nov -> close 10 Dec", "2024-11-27", "2024-12-10"),
        ("8-K to Q4 results eve: close 10 Dec -> close 24 Feb", "2024-12-10", "2025-02-24"),
        ("Whole window: close 11 Dec -> close 6 Jun", "2024-12-11", "2025-06-06"),
    ],
    "NUE": [
        ("Day after Q1 results (29 Apr)", None, "2025-04-29"),
        ("1.05 8-K before the open (14 May)", None, "2025-05-14"),
        ("Day after the 8-K (15 May)", None, "2025-05-15"),
        ("Tariff increase announced 30 May; first trading day (2 Jun)", None, "2025-06-02"),
        ("8-K/A before the open (20 Jun)", None, "2025-06-20"),
        ("Day after Q2 results (29 Jul)", None, "2025-07-29"),
        ("8-K to eve of 8-K/A: close 13 May -> close 18 Jun", "2025-05-13", "2025-06-18"),
        ("Two days around the 8-K: close 13 May -> close 15 May", "2025-05-13", "2025-05-15"),
        ("Whole window: close 14 May -> close 4 Nov", "2025-05-14", "2025-11-04"),
    ],
    "COIN": [
        ("Day after Q1 results (9 May)", None, "2025-05-09"),
        ("Day after S&P 500 notice (13 May)", None, "2025-05-13"),
        ("1.05 8-K before the open; NYT SEC report (15 May)", None, "2025-05-15"),
        ("Day after the 8-K (16 May)", None, "2025-05-16"),
        ("Joins S&P 500 (19 May)", None, "2025-05-19"),
        ("Day after Q2 results (1 Aug)", None, "2025-08-01"),
        ("Day after Q3 results (31 Oct)", None, "2025-10-31"),
        ("Email to eve of 8-K: close 9 May -> close 14 May", "2025-05-09", "2025-05-14"),
        ("8-K to Q2 results eve: close 14 May -> close 31 Jul", "2025-05-14", "2025-07-31"),
        ("Whole window: close 15 May -> close 5 Nov", "2025-05-15", "2025-11-05"),
    ],
    "UNFI": [
        ("Aware (Thu 5 Jun)", None, "2025-06-05"),
        ("8.01 8-K before the open (9 Jun)", None, "2025-06-09"),
        ("Q3 results before the open (10 Jun)", None, "2025-06-10"),
        ("Day after the 1.05 8-K, filed after the close (27 Jun)", None, "2025-06-27"),
        ("Outlook update before the open (16 Jul)", None, "2025-07-16"),
        ("Q4 results before the open (30 Sep)", None, "2025-09-30"),
        ("Q1 FY26 results before the open (2 Dec)", None, "2025-12-02"),
        ("Aware to eve of 8.01: close 4 Jun -> close 6 Jun", "2025-06-04", "2025-06-06"),
        ("Outage weeks: close 6 Jun -> close 26 Jun", "2025-06-06", "2025-06-26"),
        ("Whole window: close 26 Jun -> close 16 Dec", "2025-06-26", "2025-12-16"),
        ("From the 8.01: close 6 Jun -> close 16 Dec", "2025-06-06", "2025-12-16"),
    ],
    "FFIV": [
        ("1.05 8-K before the open (15 Oct)", None, "2025-10-15"),
        ("Day after the 8-K (16 Oct)", None, "2025-10-16"),
        ("Day after Q4 FY25 results (28 Oct)", None, "2025-10-28"),
        ("Day after the 10-K (26 Nov)", None, "2025-11-26"),
        ("Day after Q1 FY26 results (28 Jan)", None, "2026-01-28"),
        ("Two days around the 8-K: close 14 Oct -> close 16 Oct", "2025-10-14", "2025-10-16"),
        ("8-K to results eve: close 14 Oct -> close 27 Oct", "2025-10-14", "2025-10-27"),
        ("DOJ delay to eve of 8-K: close 12 Sep -> close 14 Oct", "2025-09-12", "2025-10-14"),
        ("Whole window: close 15 Oct -> close 9 Apr", "2025-10-15", "2026-04-09"),
    ],
    "CPNG": [
        ("Q3 results reaction (5 Nov)", None, "2025-11-05"),
        ("Korea news, first US session (1 Dec)", None, "2025-12-01"),
        ("Korea news, second session (2 Dec)", None, "2025-12-02"),
        ("CEO resignation day (10 Dec)", None, "2025-12-10"),
        ("Day after the 1.05 8-K (17 Dec)", None, "2025-12-17"),
        ("Day after the 8-K/A (30 Dec)", None, "2025-12-30"),
        ("Day after Q4 results/10-K (27 Feb)", None, "2026-02-27"),
        ("Day after Q1 results (6 May)", None, "2026-05-06"),
        ("Korea news to eve of 8-K: close 28 Nov -> close 16 Dec", "2025-11-28", "2025-12-16"),
        ("8-K to 8-K/A: close 16 Dec -> close 29 Dec", "2025-12-16", "2025-12-29"),
        ("Whole window: close 16 Dec -> close 10 Jun", "2025-12-16", "2026-06-10"),
    ],
    "PRU": [
        ("Detection day (5 Feb)", None, "2024-02-05"),
        ("Day after Q4 results (7 Feb)", None, "2024-02-07"),
        ("Hot CPI day, 8-K filed after close (13 Feb)", None, "2024-02-13"),
        ("First trading day after the 8-K (14 Feb)", None, "2024-02-14"),
        ("8-K/A before the open; 10-K in trading (21 Feb)", None, "2024-02-21"),
        ("Day after Q1 results (1 May)", None, "2024-05-01"),
        ("Day after Q2 results (2 Aug)", None, "2024-08-02"),
        ("Detection to eve of 8-K: close 2 Feb -> close 13 Feb", "2024-02-02", "2024-02-13"),
        ("Whole window: close 13 Feb -> close 6 Aug", "2024-02-13", "2024-08-06"),
    ],
    # batch 4 (2026-12-09). EDGAR acceptance times in UTC; US close = 20:00 UTC in EDT, 21:00 UTC in EST.
    "SYK": [
        ("8.01 day, filed after the close (11 Mar)", None, "2026-03-11"),
        ("Day after the 8.01 8-K (12 Mar)", None, "2026-03-12"),
        ("Day after the 12 Mar 7.01, filed after the close (13 Mar)", None, "2026-03-13"),
        ("7.01 update before the open (23 Mar)", None, "2026-03-23"),
        ("Day after the 8-K/A, filed after the close (10 Apr)", None, "2026-04-10"),
        ("Day after Q1 results (1 May)", None, "2026-05-01"),
        ("Day after Q2 results (31 Jul)", None, "2026-07-31"),
        ("Outage weeks: close 11 Mar -> close 9 Apr", "2026-03-11", "2026-04-09"),
        ("Whole window: close 9 Apr -> close 30 Sep", "2026-04-09", "2026-09-30"),
        ("From the 8.01: close 11 Mar -> close 30 Sep", "2026-03-11", "2026-09-30"),
    ],
    "WST": [
        ("Q1 results before the open (23 Apr)", None, "2026-04-23"),
        ("Intrusion detected (Mon 4 May)", None, "2026-05-04"),
        ("5 May", None, "2026-05-05"),
        ("6 May", None, "2026-05-06"),
        ("7 May (determined material)", None, "2026-05-07"),
        ("8 May", None, "2026-05-08"),
        ("8-K day, filed after the close (11 May)", None, "2026-05-11"),
        ("Day after the 8-K (12 May)", None, "2026-05-12"),
        ("Day after the 8-K/A, filed after the close (21 May)", None, "2026-05-21"),
        ("Q2 results before the open (23 Jul)", None, "2026-07-23"),
        ("Q3 results before the open (29 Oct)", None, "2026-10-29"),
        ("Detection to 8-K: close 1 May -> close 11 May", "2026-05-01", "2026-05-11"),
        ("Whole window: close 11 May -> close 30 Oct", "2026-05-11", "2026-10-30"),
    ],
    "STLN": [
        ("Day after Q1 results (8 May)", None, "2026-05-08"),
        ("Notice from vendor's administrator (Wed 20 May)", None, "2026-05-20"),
        ("8-K day, filed after the close (Fri 22 May)", None, "2026-05-22"),
        ("First trading day after the 8-K (Tue 26 May)", None, "2026-05-26"),
        ("27 May", None, "2026-05-27"),
        ("Financing 8-K after the close (7 Jul) -> 8 Jul", None, "2026-07-08"),
        ("Rename to Starling, before the open (3 Aug)", None, "2026-08-03"),
        ("Day after Q2 results (7 Aug)", None, "2026-08-07"),
        ("Day after Q3 results (6 Nov)", None, "2026-11-06"),
        ("Two days: close 22 May -> close 27 May", "2026-05-22", "2026-05-27"),
        ("Whole window: close 22 May -> close 12 Nov", "2026-05-22", "2026-11-12"),
    ],
    "NUTX": [
        ("Day after Q2 results (7 Aug)", None, "2026-08-07"),
        ("Fifth Circuit No Surprises Act ruling (11 Aug)", None, "2026-08-11"),
        ("12 Aug", None, "2026-08-12"),
        ("8.01 day, filed after the close (24 Aug)", None, "2026-08-24"),
        ("Day after the 8.01 8-K (25 Aug)", None, "2026-08-25"),
        ("26 Aug", None, "2026-08-26"),
        ("1.05 day, filed after the close (31 Aug)", None, "2026-08-31"),
        ("Day after the 1.05 8-K (1 Sep)", None, "2026-09-01"),
        ("Data-publication update (10 Sep)", None, "2026-09-10"),
        ("11 Sep", None, "2026-09-11"),
        ("Day after Q3 results (6 Nov)", None, "2026-11-06"),
        ("Special dividend, before the open (17 Nov)", None, "2026-11-17"),
        ("8.01 to 1.05: close 24 Aug -> close 31 Aug", "2026-08-24", "2026-08-31"),
        ("Two days after 8.01: close 24 Aug -> close 26 Aug", "2026-08-24", "2026-08-26"),
        ("Whole window: close 31 Aug -> close 8 Dec", "2026-08-31", "2026-12-08"),
    ],
    "BSX": [
        ("Q2 results before the open (29 Jul)", None, "2026-07-29"),
        ("Incident identified (Tue 25 Aug)", None, "2026-08-25"),
        ("8.01 8-K before the open (26 Aug)", None, "2026-08-26"),
        ("27 Aug", None, "2026-08-27"),
        ("1.05 8-K before the open (Tue 8 Sep)", None, "2026-09-08"),
        ("9 Sep", None, "2026-09-09"),
        ("Q3 results before the open (28 Oct)", None, "2026-10-28"),
        ("Outage weeks: close 24 Aug -> close 4 Sep", "2026-08-24", "2026-09-04"),
        ("8.01 to eve of 1.05: close 25 Aug -> close 4 Sep", "2026-08-25", "2026-09-04"),
        ("Whole window: close 8 Sep -> close 8 Dec", "2026-09-08", "2026-12-08"),
        ("From the 8.01: close 25 Aug -> close 8 Dec", "2026-08-25", "2026-12-08"),
    ],
    "HPE": [
        ("Notified (12 Dec 2023)", None, "2023-12-12"),
        ("Juniper deal reported (9 Jan)", None, "2024-01-09"),
        ("Juniper 8-K, before the open (10 Jan)", None, "2024-01-10"),
        ("Microsoft 8-K on Midnight Blizzard (19 Jan, after the close) -> 22 Jan", None, "2024-01-22"),
        ("8-K day, filed after the close (24 Jan)", None, "2024-01-24"),
        ("Day after the 8-K (25 Jan)", None, "2024-01-25"),
        ("Day after Q1 results (1 Mar)", None, "2024-03-01"),
        ("Day after Q2 results (5 Jun)", None, "2024-06-05"),
        ("Notice to eve of 8-K: close 11 Dec -> close 24 Jan", "2023-12-11", "2024-01-24"),
        ("Two days: close 24 Jan -> close 26 Jan", "2024-01-24", "2024-01-26"),
        ("Whole window: close 24 Jan -> close 17 Jul", "2024-01-24", "2024-07-17"),
    ],
    "OSUR": [
        ("Aware (27 Mar 2024)", None, "2024-03-27"),
        ("8-K day, filed after the close (12 Apr)", None, "2024-04-12"),
        ("Day after the 8-K (15 Apr)", None, "2024-04-15"),
        ("Day after Q1 results (9 May)", None, "2024-05-09"),
        ("Day after Q2 results (7 Aug)", None, "2024-08-07"),
        ("Aware to eve of 8-K: close 26 Mar -> close 12 Apr", "2024-03-26", "2024-04-12"),
        ("Two days: close 11 Apr -> close 15 Apr", "2024-04-11", "2024-04-15"),
        ("Whole window: close 12 Apr -> close 3 Oct", "2024-04-12", "2024-10-03"),
    ],
    "NPK": [
        ("First session after the outage (3 Mar 2025)", None, "2025-03-03"),
        ("8-K day, filed after the close (6 Mar)", None, "2025-03-06"),
        ("Day after the 8-K (7 Mar)", None, "2025-03-07"),
        ("Day after the 10-K (17 Mar)", None, "2025-03-17"),
        ("Q1 results, released during trading (7 May)", None, "2025-05-07"),
        ("Day after (8 May)", None, "2025-05-08"),
        ("Outage to eve of 8-K: close 28 Feb -> close 6 Mar", "2025-02-28", "2025-03-06"),
        ("Two days: close 5 Mar -> close 7 Mar", "2025-03-05", "2025-03-07"),
        ("Whole window: close 6 Mar -> close 27 Aug", "2025-03-06", "2025-08-27"),
    ],
    "ST": [
        ("First session after the attack (7 Apr 2025)", None, "2025-04-07"),
        ("8 Apr", None, "2025-04-08"),
        ("8-K day, filed after the close (9 Apr, tariff pause)", None, "2025-04-09"),
        ("Day after the 8-K (10 Apr)", None, "2025-04-10"),
        ("Day after Q1 results (9 May)", None, "2025-05-09"),
        ("Day after Q2 results (30 Jul)", None, "2025-07-30"),
        ("Attack to eve of 8-K: close 4 Apr -> close 9 Apr", "2025-04-04", "2025-04-09"),
        ("Two days: close 8 Apr -> close 10 Apr", "2025-04-08", "2025-04-10"),
        ("Whole window: close 9 Apr -> close 1 Oct", "2025-04-09", "2025-10-01"),
    ],
    "UFPT": [
        ("Detected (Sat 14 Feb 2026) -> 17 Feb", None, "2026-02-17"),
        ("8-K and Q4 results, after the close (24 Feb)", None, "2026-02-24"),
        ("Day after (25 Feb)", None, "2026-02-25"),
        ("Day after Q1 results (5 May)", None, "2026-05-05"),
        ("Day after Q2 results (4 Aug)", None, "2026-08-04"),
        ("Detection to eve of 8-K: close 13 Feb -> close 24 Feb", "2026-02-13", "2026-02-24"),
        ("Two days: close 23 Feb -> close 25 Feb", "2026-02-23", "2026-02-25"),
        ("Whole window: close 24 Feb -> close 17 Aug", "2026-02-24", "2026-08-17"),
    ],
    "IRTC": [
        ("Identified (8 Jun 2026)", None, "2026-06-08"),
        ("Extortion message (9 Jun)", None, "2026-06-09"),
        ("Declared material (10 Jun)", None, "2026-06-10"),
        ("8-K day, filed after the close (15 Jun)", None, "2026-06-15"),
        ("Day after the 8-K (16 Jun)", None, "2026-06-16"),
        ("Day after Q2 results (7 Aug)", None, "2026-08-07"),
        ("Day after Q3 results (6 Nov)", None, "2026-11-06"),
        ("Identification to eve of 8-K: close 5 Jun -> close 15 Jun", "2026-06-05", "2026-06-15"),
        ("Two days: close 12 Jun -> close 16 Jun", "2026-06-12", "2026-06-16"),
        ("Whole window: close 15 Jun -> close 4 Dec", "2026-06-15", "2026-12-04"),
    ],
    "EGHT": [
        ("Informed (Sat 13 Jun 2026) -> 15 Jun", None, "2026-06-15"),
        ("8-K day, filed after the close (23 Jun)", None, "2026-06-23"),
        ("Day after the 8-K (24 Jun)", None, "2026-06-24"),
        ("Day after Q1 FY27 results (5 Aug)", None, "2026-08-05"),
        ("Day after Q2 FY27 results (5 Nov)", None, "2026-11-05"),
        ("Notice to eve of 8-K: close 12 Jun -> close 23 Jun", "2026-06-12", "2026-06-23"),
        ("Two days: close 22 Jun -> close 24 Jun", "2026-06-22", "2026-06-24"),
        ("Whole window: close 23 Jun -> close 8 Dec", "2026-06-23", "2026-12-08"),
    ],
    "AHCO": [
        ("Threat actor's message (15 Jun 2026)", None, "2026-06-15"),
        ("Declared material (Sat 27 Jun) -> 29 Jun", None, "2026-06-29"),
        ("8-K day, filed after the close (2 Jul)", None, "2026-07-02"),
        ("Next session after the 8-K (6 Jul; 3 Jul closed)", None, "2026-07-06"),
        ("Q2 results, before the open (4 Aug)", None, "2026-08-04"),
        ("Day after CFO-appointment 8-K (9 Sep)", None, "2026-09-09"),
        ("Q3 results, before the open (3 Nov)", None, "2026-11-03"),
        ("Message to eve of 8-K: close 12 Jun -> close 2 Jul", "2026-06-12", "2026-07-02"),
        ("Two days: close 1 Jul -> close 6 Jul", "2026-07-01", "2026-07-06"),
        ("Whole window: close 2 Jul -> close 8 Dec", "2026-07-02", "2026-12-08"),
    ],
    "AMGN": [
        ("Declared material (29 Jul 2026)", None, "2026-07-29"),
        ("8-K day, filed after the close (31 Jul)", None, "2026-07-31"),
        ("Day after the 8-K (3 Aug)", None, "2026-08-03"),
        ("Day after Q2 results (5 Aug)", None, "2026-08-05"),
        ("Day after Q3 results (4 Nov)", None, "2026-11-04"),
        ("Two days: close 30 Jul -> close 3 Aug", "2026-07-30", "2026-08-03"),
        ("Whole window: close 31 Jul -> close 8 Dec", "2026-07-31", "2026-12-08"),
    ],
    "ASTH": [
        ("Investor slides (15 Sep 2026)", None, "2026-09-15"),
        ("Declared material (22 Sep)", None, "2026-09-22"),
        ("8-K day, filed before the open (23 Sep)", None, "2026-09-23"),
        ("Day after the 8-K (24 Sep)", None, "2026-09-24"),
        ("Day after Q2 results (7 Aug)", None, "2026-08-07"),
        ("Day after Q3 results (6 Nov)", None, "2026-11-06"),
        ("Two days: close 22 Sep -> close 24 Sep", "2026-09-22", "2026-09-24"),
        ("Whole window: close 22 Sep -> close 8 Dec", "2026-09-22", "2026-12-08"),
        ("Whole window from chart base: close 23 Sep -> close 8 Dec", "2026-09-23", "2026-12-08"),
        ("No filing: 16 -> 17 Sep", None, "2026-09-17"),
    ],
}


def rows(sym):
    merged = {}
    for f in sorted(CACHE.glob(f"{sym}_*.json")):
        for d, c in json.loads(f.read_text(encoding="utf-8")):
            merged[d] = c
    return sorted(merged.items())


def move(r, a, b):
    days = [d for d, _ in r]
    c = dict(r)
    if b not in c:
        raise KeyError(b)
    if a is None:
        a = days[days.index(b) - 1]
    return a, round(100 * (c[b] / c[a] - 1), 2)


def case_meta(tk):
    f = ROOT / "web" / "data" / "prices" / f"{tk}.json"
    if f.exists():
        p = json.loads(f.read_text(encoding="utf-8"))
        return [s for s in p["peers"] if s != tk], p["win"], p["base"]
    return ["SPY", "XLV"], None, None


def main(tk="UNH", top=0, checks=None):
    peers, win, base = case_meta(tk)
    R = {s: rows(s) for s in [tk] + peers}
    checks = list(checks if checks is not None else CHECKS.get(tk, []))
    if not checks and base:
        checks = [("First-disclosure day", None, base), ("Whole window: base -> end", base, win[1])]
    out = []

    def add(label, a, b):
        a0, m = move(R[tk], a, b)
        row = {"label": label, "from": a0, "to": b, tk: m}
        for p in peers:
            row[p] = move(R[p], a0, b)[1]
            row[f"{tk}-{p}"] = round(m - row[p], 2)
        out.append(row)
        print(f"{label:45} {a0}->{b}  " + "  ".join(f"{k} {v:+.2f}" for k, v in row.items() if k not in ("label", "from", "to")))

    for label, a, b in checks:
        add(label, a, b)
    if top and win:
        days = [d for d, _ in R[tk] if win[0] < d <= win[1]]
        moves = sorted(((abs(move(R[tk], None, d)[1]), d) for d in days), reverse=True)[:top]
        for _, d in sorted(moves, key=lambda x: x[1]):
            add(f"Top daily move ({d})", None, d)
    (ROOT / "data" / "cases" / f"price_stats_{tk}.json").write_text(
        json.dumps({"source": "Tiingo adjClose (cache)", "peers": peers, "rows": out}, indent=1), encoding="utf-8")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("case", nargs="?", default="UNH")
    ap.add_argument("--top", type=int, default=0, help="also list the N largest absolute daily moves in the window")
    a = ap.parse_args()
    main(a.case, a.top)
