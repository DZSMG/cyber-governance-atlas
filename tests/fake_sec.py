"""Synthetic SEC and Wikipedia responses for offline tests."""
import json

ARCH = "https://www.sec.gov/Archives/edgar/data"

WIKI = """<html><body><table id="constituents"><tr><th>Symbol</th><th>Security</th><th>GICS Sector</th>
<th>GICS Sub-Industry</th><th>Headquarters Location</th><th>Date added</th><th>CIK</th><th>Founded</th></tr>
<tr><td>AAA</td><td>Alpha Corp</td><td>Information Technology</td><td>Software</td><td>X</td><td>2000-01-01</td><td>1111</td><td>1990</td></tr>
<tr><td>BBB.B</td><td>Beta Inc</td><td>Health Care</td><td>Providers</td><td>Y</td><td>2001-01-01</td><td>2222</td><td>1980</td></tr>
<tr><td>BBB.A</td><td>Beta Inc</td><td>Health Care</td><td>Providers</td><td>Y</td><td>2001-01-01</td><td>2222</td><td>1980</td></tr>
</table></body></html>"""

TICKERS = {"0": {"cik_str": 1111, "ticker": "AAA", "title": "Alpha"},
           "1": {"cik_str": 2222, "ticker": "BBB-B", "title": "Beta"},
           "2": {"cik_str": 2222, "ticker": "BBB-A", "title": "Beta"}}

BODY_1C = """<p>ITEM 1C. CYBERSECURITY</p>
<p>Risk Management and Strategy. We maintain a cybersecurity program aligned with the NIST Cybersecurity Framework
and ISO/IEC 27001. We engage third-party assessors to perform penetration testing and audits of our controls annually.
We conduct tabletop exercises and employee training, and we maintain a third-party risk management program for
vendors. We have an incident response plan. We maintain cyber insurance.</p>
<p>Governance. Our Chief Information Security Officer (CISO), who has over 20 years of experience and holds the CISSP
certification, reports directly to our Chief Information Officer. The Audit Committee of the Board of Directors oversees
cybersecurity risk and receives reports from the CISO on a quarterly basis. To date, risks from cybersecurity threats
have not materially affected the Company, including its business strategy, results of operations or financial
condition. Additional words to make this section long enough for extraction tests to pass the minimum length rule.</p>
"""

def tenk_html(with_xbrl=True):
    ix = ""
    if with_xbrl:
        ix = """<ix:nonNumeric name="cyd:CybersecurityRiskManagementThirdPartyEngagedFlag" contextRef="c1" format="ixt:fixed-true">engage</ix:nonNumeric>
<ix:nonNumeric name="cyd:CybersecurityRiskMateriallyAffectedOrReasonablyLikelyToMateriallyAffectRegistrantFlag" contextRef="c1" format="ixt:fixed-false">not</ix:nonNumeric>
<ix:nonNumeric name="cyd:CybersecurityRiskRoleOfManagementTextBlock" contextRef="c1" continuedAt="k1">Management part one.</ix:nonNumeric>
<ix:continuation id="k1">Management part two.</ix:continuation>"""
    return f"""<html><body>
<div style="display:none"><ix:header><ix:hidden>HIDDEN ITEM 1C CYBERSECURITY</ix:hidden></ix:header></div>
<p>TABLE OF CONTENTS</p><p>Item 1A. Risk Factors 10</p><p>Item 1B. Unresolved Staff Comments 20</p>
<p>Item 1C. Cybersecurity 21</p><p>Item 2. Properties 22</p>
<p>ITEM 1A. RISK FACTORS</p><p>Lots of risk text.</p>
{BODY_1C}{ix}
<p>ITEM 2. PROPERTIES</p><p>We own buildings.</p></body></html>"""

EIGHTK_105 = """<html><body><p>Item 1.05 Material Cybersecurity Incidents.</p><p>On March 1, 2025, the Company detected
a cybersecurity incident involving ransomware deployed by a threat actor. The Company took certain systems offline,
causing disruption to business operations. The Company engaged external cybersecurity experts and notified law
enforcement. The threat actor exfiltrated certain data. The Company has not yet determined whether the incident is
reasonably likely to materially impact its financial condition.</p></body></html>"""

EIGHTK_801_CYBER = """<html><body><p>Item 8.01 Other Events.</p><p>On June 3, 2025, the Company identified unauthorized access
to a third-party vendor's platform used by the Company. The cybersecurity incident did not affect core systems and the Company
has not had a material impact on its operations.</p></body></html>"""

EIGHTK_801_NOISE = """<html><body><p>Item 8.01 Other Events.</p><p>The Company announced a dividend.</p>
<p>Forward-looking statements: results could be affected by cyberattacks, ransomware, data breaches and other risks and
uncertainties.</p></body></html>"""

EIGHTK_701_SHORT = "<html><body><p>Item 7.01 Regulation FD Disclosure. See Exhibit 99.1.</p></body></html>"
EX99_CYBER = """<html><body><p>Beta Inc. today announced that it experienced a cybersecurity incident. An unauthorized third
party accessed certain systems. Operations were disrupted.</p></body></html>"""

EARN = "<html><body>Item 2.02 Results of Operations</body></html>"


def _sub(cik, rows, files=None):
    keys = ["accessionNumber", "filingDate", "reportDate", "acceptanceDateTime", "form", "items",
            "primaryDocument", "primaryDocDescription"]
    block = {k: [r.get(k, "") for r in rows] for k in keys}
    return {"cik": cik, "name": f"Company {cik}", "sic": "7372", "sicDescription": "Software",
            "fiscalYearEnd": "1231", "filings": {"recent": block, "files": files or []}}


def build_routes():
    r = {}
    r["https://en.wikipedia.org/wiki/List_of_S%26P_500_companies"] = WIKI
    r["https://www.sec.gov/files/company_tickers.json"] = json.dumps(TICKERS)
    a_rows = [
        dict(accessionNumber="0001-24-000001", filingDate="2024-02-20", reportDate="2023-12-31", form="10-K", items="", primaryDocument="a10k23.htm"),
        dict(accessionNumber="0001-25-000001", filingDate="2025-02-20", reportDate="2024-12-31", form="10-K", items="", primaryDocument="a10k24.htm"),
        dict(accessionNumber="0001-25-000002", filingDate="2025-03-05", reportDate="2025-03-01", form="8-K", items="1.05,9.01", primaryDocument="a8k105.htm"),
        dict(accessionNumber="0001-25-000003", filingDate="2025-03-01", reportDate="2025-02-28", form="8-K", items="2.02,9.01", primaryDocument="aearn.htm"),
        dict(accessionNumber="0001-25-000004", filingDate="2025-05-01", reportDate="2025-04-28", form="8-K/A", items="1.05", primaryDocument="a8k105a.htm"),
        dict(accessionNumber="0001-25-000005", filingDate="2025-06-10", reportDate="2025-06-09", form="8-K", items="8.01", primaryDocument="anoise.htm"),
        dict(accessionNumber="0001-22-000009", filingDate="2022-06-10", reportDate="2022-06-09", form="8-K", items="1.01", primaryDocument="old.htm"),
    ]
    b_recent = [
        dict(accessionNumber="0002-26-000001", filingDate="2026-02-15", reportDate="2025-12-31", form="10-K", items="", primaryDocument="b10k25.htm"),
        dict(accessionNumber="0002-25-000010", filingDate="2025-06-04", reportDate="2025-06-03", form="8-K", items="8.01", primaryDocument="b801.htm"),
    ]
    b_old = [
        dict(accessionNumber="0002-24-000020", filingDate="2024-09-01", reportDate="2024-08-30", form="8-K", items="7.01,9.01", primaryDocument="b701.htm"),
    ]
    r["https://data.sec.gov/submissions/CIK0000001111.json"] = json.dumps(_sub("0000001111", a_rows))
    files = [{"name": "CIK0000002222-submissions-001.json", "filingFrom": "2020-01-01", "filingTo": "2024-12-31"}]
    r["https://data.sec.gov/submissions/CIK0000002222.json"] = json.dumps(_sub("0000002222", b_recent, files))
    r["https://data.sec.gov/submissions/CIK0000002222-submissions-001.json"] = json.dumps(_sub("0000002222", b_old)["filings"]["recent"])
    r[f"{ARCH}/1111/000124000001/a10k23.htm"] = tenk_html(with_xbrl=False)
    r[f"{ARCH}/1111/000125000001/a10k24.htm"] = tenk_html(with_xbrl=True)
    r[f"{ARCH}/1111/000125000002/a8k105.htm"] = EIGHTK_105
    r[f"{ARCH}/1111/000125000004/a8k105a.htm"] = EIGHTK_105
    r[f"{ARCH}/1111/000125000003/aearn.htm"] = EARN
    r[f"{ARCH}/1111/000125000005/anoise.htm"] = EIGHTK_801_NOISE
    r[f"{ARCH}/2222/000226000001/b10k25.htm"] = tenk_html(with_xbrl=True).replace("Audit Committee", "Risk Committee")
    r[f"{ARCH}/2222/000225000010/b801.htm"] = EIGHTK_801_CYBER
    r[f"{ARCH}/2222/000224000020/b701.htm"] = EIGHTK_701_SHORT
    r[f"{ARCH}/2222/000224000020/index.json"] = json.dumps({"directory": {"item": [{"name": "b701.htm"}, {"name": "ex99-1.htm"}]}})
    r[f"{ARCH}/2222/000224000020/ex99-1.htm"] = EX99_CYBER
    return r


class FakeClient:
    def __init__(self):
        self.routes = build_routes()
        self.n_network = 0
        self.missing = []

    def get_text(self, url, use_cache=True):
        v = self.routes.get(url)
        if v is None:
            self.missing.append(url)
        return v

    def get_json(self, url, use_cache=True):
        v = self.get_text(url)
        return None if v is None else json.loads(v)
