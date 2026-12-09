"""Manual materiality coding of the 35 Item 1.05 incidents (hand-read from the cached 8-K text, 2026-12-07).

Writes data/cases/materiality_manual.csv (new file; events.csv and the pipeline outputs are not touched)
and prints where the manual codes disagree with the pipeline's automatic codes.

Code book (one code per filing; the filing's own words, not a later amendment's):
  material      the company says the incident is material, has had, or is reasonably likely to have a
                material impact (on operations, results, a quarter, or "determined the incident is material")
  not_material  it says the incident has not had and is not reasonably likely to have a material impact
                (or does not expect one) and leaves nothing open
  undetermined  it says materiality / the financial impact has not been determined or is still being assessed
                (even if operations were not materially affected)
  none          no statement on materiality
scope says what the statement covers: determination / operations / financial / quarter / guidance / collections.
Comparison: auto_first vs first_105_code (the pipeline only sees Item 1.05 filings), auto_last vs last_code.
"""
import csv, json, os, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]   # item1c-pipeline
sys.stdout.reconfigure(encoding="utf-8")
META = ROOT / "data" / "cases" / "meta"
# v1 (materiality_manual.csv, no financial columns) is kept as written on 2026-12-07; this script now writes v2
OUT = os.environ.get("MAT_OUT") or str(ROOT / "data" / "cases" / "materiality_manual_v2.csv")
E = "https://www.sec.gov/Archives/edgar/data/"

# case: (first public filing if it was not the first Item 1.05 filing: (date, form, item, code, quote, url) or None,
#        first Item 1.05: (date, form, code, scope, quote, url),
#        last Item 1.05 (None = same filing as first): (date, form, code, scope, quote, url),
#        notes)
R = {
"AHCO": (None,
  ("2026-07-02", "8-K", "material", "determination", "the Company determined that the incident is material, due to the nature and potential volume of the data that is at risk", E+"1725255/000110465926080297/ahco-20260627x8k.htm"),
  None, "operations not materially affected; full financial impact cannot yet be determined"),
"AMGN": (None,
  ("2026-07-31", "8-K", "material", "determination", "the Company determined that this incident is material", E+"318154/000031815426000119/amgn-20260729.htm"),
  None, "also says not reasonably likely to be material to financial condition or results"),
"ASTH": (None,
  ("2026-09-23", "8-K", "material", "determination", "the Company has determined that the incident is material as of September 22, 2026", E+"1083446/000110465926109813/asth-20260922x8k.htm"),
  None, "does not expect a material effect on financial condition and results"),
"BDN": (None,
  ("2024-05-07", "8-K", "not_material", "financial", "the Company does not believe the incident is reasonably likely to materially impact the Company’s financial condition or results of operations", E+"790816/000119312524133132/d824906d8k.htm"),
  ("2024-05-28", "8-K/A", "not_material", "financial", "the cybersecurity incident has not had a material impact on the Company’s financial condition or results of operations", E+"790816/000119312524147625/d774339d8ka.htm"),
  ""),
"BSX": (("2026-08-26", "8-K", "8.01", "undetermined", "the Company has not yet determined whether the incident is reasonably likely to have a material impact on the Company", E+"885725/000088572526000056/bsx-20260826.htm"),
  ("2026-09-08", "8-K", "material", "quarter", "the incident is likely to have a material impact on the Company’s results of operations for the third quarter and full year 2026", E+"885725/000088572526000059/bsx-20260907.htm"),
  None, "first public report was Item 8.01; not material to long-term financial condition"),
"CNDT": (None,
  ("2025-04-14", "8-K", "material", "financial", "the Company has incurred and accrued material non-recurring expenses in the first quarter related to the event", E+"1677703/000167770325000067/cndt-20250409.htm"),
  None, "operations not materially affected; filed 91 days after the disruption"),
"COIN": (None,
  ("2025-05-15", "8-K", "undetermined", "financial", "the full financial impact of the Incident on the Company is still in the process of being assessed", E+"1679788/000167978825000094/coin-20250514.htm"),
  None, "preliminary expense estimate $180-400 million in the same filing; no explicit materiality conclusion"),
"COR": (None,
  ("2024-02-27", "8-K", "undetermined", "financial", "The Company has not yet determined whether the incident is reasonably likely to materially impact the Company’s financial condition or results of operations", E+"1140859/000110465924028288/tm247267d1_8k.htm"),
  ("2024-07-31", "8-K/A", "not_material", "financial", "The Company does not believe the incident is reasonably likely to materially impact the Company’s financial condition or results of operations", E+"1140859/000110465924084351/tm2420501d1_8ka.htm"),
  "the 8-K/A was split off by the pipeline as COR-2"),
"COR-2": (None,
  ("2024-07-31", "8-K/A", "not_material", "financial", "The Company does not believe the incident is reasonably likely to materially impact the Company’s financial condition or results of operations", E+"1140859/000110465924084351/tm2420501d1_8ka.htm"),
  None, "same incident as COR (amendment); not a separate incident"),
"CPNG": (None,
  ("2025-12-16", "8-K", "undetermined", "financial", "at this time we cannot reasonably estimate any amount of losses or range of losses that may result from such penalties", E+"1834584/000183458425000196/cpng-20251215.htm"),
  ("2025-12-29", "8-K/A", "none", "", "", E+"1834584/000183458425000202/cpng-20251215.htm"),
  "operations not materially disrupted; risk of potentially material losses named; 8-K/A gives a $1.2 billion voucher programme but no materiality statement"),
"DBX": (None,
  ("2024-05-01", "8-K", "undetermined", "financial", "We have not determined that the incident is reasonably likely to materially impact our financial condition or results of operations.", E+"1467623/000146762324000024/dbx-20240429.htm"),
  None, "operations: not material"),
"DNUT": (None,
  ("2024-12-11", "8-K", "material", "operations+financial", "the incident has had and is reasonably likely to have a material impact on the Company’s business operations until recovery efforts are completed", E+"1857154/000185715424000123/dnut-20241211.htm"),
  None, ""),
"EGHT": (None,
  ("2026-06-23", "8-K", "not_material", "operations+financial", "the incident is not expected to have a material impact on the Company’s operations or the Company’s financial condition or results of operations", E+"1023731/000102373126000084/eght-20260617.htm"),
  None, "filed because of the nature of the information accessed"),
"FAF": (None,
  ("2023-12-22", "8-K", "undetermined", "financial", "whether it may have a material impact on its financial condition and results of operations, which at this point cannot be determined", E+"1472787/000095017023072513/faf-20231220.htm"),
  ("2024-01-12", "8-K/A", "material", "quarter", "the Company expects the incident to have a material impact on the fourth quarter of 2023 results of operations", E+"1472787/000095017024004247/faf-20231220.htm"),
  "first 8-K/A (2023-12-29) also undetermined"),
"FFIV": (None,
  ("2025-10-15", "8-K", "undetermined", "financial", "the Company is evaluating the impact this incident may reasonably have on its financial condition or results of operations", E+"1048695/000104869525000149/ffiv-20251015.htm"),
  None, "operations: not material"),
"HAL": (("2024-08-23", "8-K", "8.01", "undetermined", "The Company’s ongoing investigation and response include restoration of its systems and assessment of materiality.", E+"45012/000004501224000049/hal-20240821.htm"),
  ("2024-09-03", "8-K", "not_material", "financial", "the incident has not had, and is not reasonably likely to have, a material impact on the Company’s financial condition or results of operations", E+"45012/000004501224000052/hal-20240830.htm"),
  None, "FY2024 10-K later calls it a material event"),
"HPE": (None,
  ("2024-01-24", "8-K", "undetermined", "financial", "the Company has not determined the incident is reasonably likely to materially impact the Company’s financial condition or results of operations", E+"1645590/000164559024000009/hpe-20240119.htm"),
  None, "operations: not material"),
"IRTC": (None,
  ("2026-06-15", "8-K", "material", "determination", "the Company determined that the incident is material in light of the volume of the potentially affected data", E+"1388658/000138865826000055/irtc-20260610.htm"),
  None, "not reasonably likely to be material to financial condition or results"),
"MSFT": (None,
  ("2024-01-19", "8-K", "undetermined", "financial", "The Company has not yet determined whether the incident is reasonably likely to materially impact the Company’s financial condition or results of operations.", E+"789019/000119312524011295/d708866d8k.htm"),
  ("2024-03-08", "8-K/A", "undetermined", "financial", "The Company has not yet determined that the incident is reasonably likely to materially impact the Company’s financial condition or results of operations.", E+"789019/000119312524062997/d808756d8ka.htm"),
  "operations: not material"),
"NPK": (None,
  ("2025-03-06", "8-K", "undetermined", "financial", "the incident could have the potential to have a material impact on the Registrant’s financial condition and results of operations", E+"80172/000143774925006475/npk20250306_8k.htm"),
  None, "possible material impact, never resolved in a later 8-K"),
"NUE": (None,
  ("2025-05-14", "8-K", "undetermined", "", "the Company will continue to monitor the timing and materiality of the incident", E+"73309/000119312525119311/d795264d8k.htm"),
  ("2025-06-20", "8-K/A", "not_material", "operations+financial", "has not had a material impact, and is not reasonably likely to have a material impact, on the Company’s financial condition or results of operations", E+"73309/000119312525143135/d926586d8ka.htm"),
  ""),
"NUTX": (("2026-08-24", "8-K", "8.01", "not_material", "the Company does not believe that the unauthorized access has had, or is reasonably likely to have, a material impact on the Company’s business strategy, operations, financial condition or results of operations", E+"1479681/000162828026058606/nutx-20260824.htm"),
  ("2026-08-31", "8-K", "undetermined", "financial", "the Company is unable to predict the outcome of the litigation or estimate the potential impact of the incident on the Company’s business strategy, operations, financial condition, results of operations", E+"1479681/000162828026059602/nutx-20260831.htm"),
  None, "Item 8.01 said not material; the Item 1.05 filing a week later reopened it"),
"OSUR": (None,
  ("2024-04-12", "8-K", "not_material", "operations+financial", "it does not anticipate that this incident will have a material impact on its financial condition and results of operations moving forward", E+"1116463/000119312524094797/d825009d8k.htm"),
  None, ""),
"PRU": (None,
  ("2024-02-13", "8-K", "undetermined", "financial", "the Company has not determined the incident is reasonably likely to materially impact the Company’s financial condition or results of operations", E+"1137774/000119312524033753/d770643d8k.htm"),
  ("2024-02-21", "8-K/A", "undetermined", "financial", "the Company has not determined the incident is reasonably likely to materially impact the Company’s financial condition or results of operations", E+"1137774/000119312524040749/d766318d8ka.htm"),
  "operations: not material"),
"SAH": (("2024-06-21", "8-K", "8.01", "undetermined", "the Company has not yet determined whether the incident is reasonably likely to have a material impact on the Company’s financial condition or results of operations", E+"1043509/000104350924000059/sah-20240619.htm"),
  ("2024-07-05", "8-K", "material", "quarter", "the Incident is reasonably likely to have a material impact on the Company’s results of operation for the second fiscal quarter ended June 30, 2024", E+"1043509/000104350924000060/sah-20240705.htm"),
  ("2024-08-05", "8-K/A", "material", "quarter", "the Incident had a material impact on the Company’s business during and results of operations for the second fiscal quarter ended June 30, 2024", E+"1043509/000104350924000063/sah-20240705.htm"),
  "8-K/A: not material beyond Q2"),
"SSB": (None,
  ("2024-02-09", "8-K", "undetermined", "financial", "the Company has not determined the incident is reasonably likely to materially impact the Company's financial conditions or results of operations", E+"764038/000095010324002017/dp206600_8k.htm"),
  ("2024-03-29", "8-K/A", "not_material", "financial", "SouthState has determined that the incident is not reasonably likely to have a material impact on its financial conditions or results of operations", E+"764038/000155837024004390/ssb-20240206x8ka.htm"),
  "8-K/A: significant impact on certain business processes"),
"ST": (None,
  ("2025-04-09", "8-K", "not_material", "quarter", "Sensata does not expect this incident to have a material impact on the Company’s financial results and operations for the three months ended June 30, 2025", E+"1477294/000147729425000047/st-20250406.htm"),
  None, "caveat: a future determination could differ"),
"STLN": (("2025-11-06", "8-K", "7.01", "not_material", "this incident is expected to result in a brief immaterial delay in the collection of some claims", E+"1799191/000107997325001666/toi_8k.htm"),
  ("2026-05-22", "8-K", "undetermined", "financial", "the Company is currently evaluating any other material impact, if any, including on its financial condition or results of operations", E+"1799191/000107997326000721/toi_8k.htm"),
  None, "7.01 is outside the pipeline window; operations not material"),
"SYK": (("2026-03-11", "8-K", "8.01", "undetermined", "the Company has not yet determined whether the incident is reasonably likely to have a material impact on the Company", E+"310764/000119312526102460/d76279d8k.htm"),
  ("2026-04-09", "8-K/A", "material", "operations+quarter", "the Company has determined that the incident had a material impact on its operations, with resulting impact to the Company’s financial results for the first quarter of 2026", E+"310764/000119312526149607/d112875d8ka.htm"),
  None, "only Item 1.05 filing is the 8-K/A; not material to full-year guidance; 7.01 updates of 12 and 23 Mar in between"),
"T": (None,
  ("2024-07-12", "8-K", "not_material", "operations+financial", "AT&T does not believe that this incident is reasonably likely to materially impact AT&T’s financial condition or results of operations", E+"732717/000073271724000046/t-20240506.htm"),
  None, "filed after two DOJ delay determinations"),
"UFPT": (None,
  ("2026-02-24", "8-K", "not_material", "operations+financial", "the Company does not believe the incident is reasonably likely to materially impact the Company’s financial condition or results of operations", E+"914156/000162828026011152/ufpt-20260219.htm"),
  None, "FY2025 10-K risk factor calls it a material IT systems incident"),
"UNFI": (("2025-06-09", "8-K", "8.01", "none", "", E+"1020859/000102085925000021/unfi-20250605.htm"),
  ("2025-06-26", "8-K", "material", "quarter", "the incident is reasonably likely to have a material impact on the Company’s net income/(loss) and adjusted EBITDA for the fourth fiscal quarter of 2025", E+"1020859/000102085925000036/unfi-20250621.htm"),
  None, "measured against internal projections; not material to financial condition"),
"UNH": (None,
  ("2024-02-22", "8-K", "undetermined", "financial", "the Company has not determined the incident is reasonably likely to materially impact the Company’s financial condition or results of operations", E+"731766/000073176624000045/unh-20240221.htm"),
  ("2024-04-24", "8-K/A", "none", "", "", E+"731766/000073176624000150/unh-20240221.htm"),
  "8-K/A of 2024-03-08 still undetermined; 2024-04-24 8-K/A has no materiality sentence"),
"VFC": (None,
  ("2023-12-18", "8-K", "material", "operations", "the incident has had and is reasonably likely to continue to have a material impact on the Company’s business operations until recovery efforts are completed", E+"103379/000095012323011228/d659095d8k.htm"),
  ("2024-01-18", "8-K/A", "not_material", "financial", "VF also believes the impacts of the cyber incident are not material and are not reasonably likely to be material to its financial condition and results of operations", E+"103379/000119312524010243/d641969d8ka.htm"),
  "first 8-K: financial effect not yet determined; 8-K/A: material impact limited to operations, no longer ongoing"),
"WST": (None,
  ("2026-05-11", "8-K", "material", "determination", "the Company has experienced a material cybersecurity attack", E+"105770/000010577026000068/wst-20260507.htm"),
  ("2026-05-20", "8-K/A", "not_material", "guidance", "the incident has not had, and is not reasonably likely to have, a material impact on the Company’s 2026 second-quarter and full-year financial guidance", E+"105770/000010577026000077/wst-20260507.htm"),
  "first 8-K: financial impact not determined"),
}
UNH_AUTO = ("undetermined", "none", "INC0008", "UNITEDHEALTH GROUP INC")

# Financial impact (v2, 2026-12-07): what the same first / last Item 1.05 filing says about financial condition or
# results, separately from the Item 1.05 determination. material / not_material / undetermined / no_statement.
# A quote of None means the materiality quote above already is the financial statement.
FIN = {
 "AHCO": (("undetermined", "the Company is unable to determine the full financial impact of the incident"), None),
 "AMGN": (("not_material", "the incident is not reasonably likely to have a material impact on the Company's financial condition or results of operations"), None),
 "ASTH": (("not_material", "the Company currently does not expect that it will have a material effect on the Company’s financial condition and results of operations"), None),
 "BDN": (("not_material", None), ("not_material", None)),
 "BSX": (("material", None), None),
 "CNDT": (("material", None), None),
 "COIN": (("undetermined", None), None),
 "COR": (("undetermined", None), ("not_material", None)),
 "COR-2": (("not_material", None), None),
 "CPNG": (("undetermined", None), ("no_statement", "")),
 "DBX": (("undetermined", None), None),
 "DNUT": (("material", "The expected costs related to the incident … are reasonably likely to have a material impact on the Company’s results of operations and financial condition."), None),
 "EGHT": (("not_material", None), None),
 "FAF": (("undetermined", None), ("material", None)),
 "FFIV": (("undetermined", None), None),
 "HAL": (("not_material", None), None),
 "HPE": (("undetermined", None), None),
 "IRTC": (("not_material", "the incident is not reasonably likely to have a material impact on the Company’s financial condition or results of operations"), None),
 "MSFT": (("undetermined", None), ("undetermined", None)),
 "NPK": (("undetermined", None), None),
 "NUE": (("undetermined", None), ("not_material", None)),
 "NUTX": (("undetermined", None), None),
 "OSUR": (("not_material", None), None),
 "PRU": (("undetermined", None), ("undetermined", None)),
 "SAH": (("material", None), ("material", None)),
 "SSB": (("undetermined", None), ("not_material", None)),
 "ST": (("not_material", None), None),
 "STLN": (("undetermined", None), None),
 "SYK": (("material", None), None),
 "T": (("not_material", None), None),
 "UFPT": (("not_material", None), None),
 "UNFI": (("material", None), None),
 "UNH": (("undetermined", None), ("no_statement", "")),
 "VFC": (("undetermined", "The Company has not yet determined whether the incident is reasonably likely to materially impact the Company’s financial condition or results of operations."), ("not_material", None)),
 "WST": (("undetermined", "The incident’s material impact on the Company’s financial condition and results of operations, if any, has not been determined at the time of filing."), ("not_material", None)),
}
assert set(FIN) == set(R)

COLS = ["case_id", "ticker", "incident_id", "company",
        "first_public_date", "first_public_form", "first_public_item", "first_public_code", "first_public_quote", "first_public_url",
        "first_105_date", "first_105_form", "first_105_code", "first_105_scope", "first_105_quote", "first_105_url",
        "last_date", "last_form", "last_code", "last_scope", "last_quote", "last_url",
        "changed_after_first_105", "auto_first", "auto_last", "agree_first", "agree_last", "notes",
        "financial_first", "financial_first_quote", "financial_last", "financial_last_quote"]
rows = []
for cid, (pub, f, l, note) in R.items():
    if cid == "UNH":
        auto_f, auto_l, inc, co = UNH_AUTO
    else:
        m = json.loads((META / cid / "meta.json").read_text(encoding="utf-8"))
        auto_f, auto_l, inc, co = m["materiality_first"], m["materiality_last"], m["incident_id"], m["company"]
    l = l or f
    if pub is None:
        pub = (f[0], f[1], "1.05", f[2], f[4], f[5])
    r = dict(zip(COLS, [cid, cid.split("-")[0], inc, co, *pub, *f, *l,
                        "yes" if l[2] != f[2] else "no", auto_f, auto_l,
                        "yes" if auto_f == f[2] else "no", "yes" if auto_l == l[2] else "no", note]))
    ff, fl = FIN[cid]
    fl = fl or ff
    r["financial_first"], r["financial_first_quote"] = ff[0], (f[4] if ff[1] is None else ff[1])
    r["financial_last"], r["financial_last_quote"] = fl[0], (l[4] if fl[1] is None else fl[1])
    rows.append(r)
assert len(rows) == 35
with open(OUT, "w", encoding="utf-8-sig", newline="") as fh:
    w = csv.DictWriter(fh, COLS); w.writeheader(); w.writerows(rows)

def tally(k):
    from collections import Counter; return dict(Counter(r[k] for r in rows))
print("wrote", OUT, len(rows), "rows")
print("first public:", tally("first_public_code"))
print("first 1.05: ", tally("first_105_code"))
print("last:       ", tally("last_code"))
print("financial first:", tally("financial_first"), " last:", tally("financial_last"))
bad_f = [r for r in rows if r["agree_first"] == "no"]; bad_l = [r for r in rows if r["agree_last"] == "no"]
print(f"disagree first: {len(bad_f)}; disagree last: {len(bad_l)}; any: {sum(1 for r in rows if 'no' in (r['agree_first'], r['agree_last']))}")
for r in rows:
    if "no" in (r["agree_first"], r["agree_last"]):
        print(f"  {r['case_id']:6} first auto {r['auto_first']:12} -> {r['first_105_code']:12} | last auto {r['auto_last']:12} -> {r['last_code']}")
