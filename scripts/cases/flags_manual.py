"""Manual review of event feature flags flagged as suspect on the case pages (2026-12-07).
v1 (flags_manual.csv) is kept as first written. This script writes flags_manual_v2.csv, which adds the keys the
pipeline override needs (incident_id / accession, level) and a basis column, and records BDN ransomware = True
(decision 2026-12-07: inferred from the description; the company does not use the word "ransomware").
Pipeline outputs are not changed; src/overrides.py applies this file on top of them."""
import csv, json, os, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]   # item1c-pipeline
sys.stdout.reconfigure(encoding="utf-8")
OUT = os.environ.get("FLAGS_OUT") or str(ROOT / "data" / "cases" / "flags_manual_v2.csv")
META = ROOT / "data" / "cases" / "meta"
E = "https://www.sec.gov/Archives/edgar/data/"
inc = lambda cid: json.loads((META / cid / "meta.json").read_text(encoding="utf-8"))["incident_id"]
COLS = ["case_id", "incident_id", "accession", "level", "field", "source", "auto_value", "manual_value", "basis", "verdict", "evidence", "url"]
# level: event (one row in events) / disclosure (one 10-K row, keyed by accession)
# basis: stated_in_filing / negated_in_filing / inferred_from_description
R = [
 ("PRU", "", "event", "mentions_ransomware", "8-K/A 2024-02-21", "True", "False", "negated_in_filing", "false positive (negation)",
  "we have not found any evidence of malware, ransomware, data destruction or alteration", E+"1137774/000119312524040749/d766318d8ka.htm"),
 ("BDN", "", "event", "mentions_ransomware", "8-K 2024-05-07", "False", "True", "inferred_from_description",
  "inferred: encryption deployed by a third party; the company does not use the word ransomware",
  "unauthorized access and deployment of encryption by a third party to a portion of the Company’s internal corporate IT systems", E+"790816/000119312524133132/d824906d8k.htm"),
 ("SAH", "", "event", "third_party_involved", "8-K 2024-07-05", "False", "True", "stated_in_filing", "missed: incident at vendor CDK Global",
  "information systems provided to the Company by CDK Global (“CDK”) due to a cybersecurity incident experienced by CDK", E+"1043509/000104350924000060/sah-20240705.htm"),
 ("T", "", "event", "third_party_involved", "8-K 2024-07-12", "False", "True", "stated_in_filing", "missed: data taken from a third-party cloud platform",
  "threat actors unlawfully accessed an AT&T workspace on a third-party cloud platform", E+"732717/000073271724000046/t-20240506.htm"),
 ("UNFI", "", "event", "law_enforcement_notified", "8-K 8.01 2025-06-09", "False", "True", "stated_in_filing", "missed: stated in the Item 8.01 filing the pipeline does not read",
  "has notified law enforcement", E+"1020859/000102085925000021/unfi-20250605.htm"),
 ("UNFI", "", "event", "external_experts_engaged", "8-K 8.01 2025-06-09", "False", "True", "stated_in_filing", "missed: stated in the Item 8.01 filing the pipeline does not read",
  "with the assistance of third-party cybersecurity professionals", E+"1020859/000102085925000021/unfi-20250605.htm"),
 ("FAF", "0000950170-24-017418", "disclosure", "prior_incident_mentioned", "10-K FY2023 Item 1C", "False", "True", "stated_in_filing", "missed",
  "Included in this 36 cent shortfall was $11 million of direct expenses related to the incident in our corporate segment", ""),
 ("NPK", "0001437749-25-007735", "disclosure", "prior_incident_mentioned", "10-K FY2024 Item 1C", "False", "True", "stated_in_filing", "missed",
  "the incident could have the potential to have a material impact on the Company's financial condition and results of operations", ""),
 ("NPK", "0001437749-26-008214", "disclosure", "prior_incident_mentioned", "10-K FY2025 Item 1C", "False", "True", "stated_in_filing", "missed",
  "Upon discovery, the Company activated its incident response team, comprised of internal personnel and external cybersecurity experts retained to assist in addressing the incident.", ""),
 ("UFPT", "0001628280-26-012816", "disclosure", "prior_incident_mentioned", "10-K FY2025 Item 1C", "False", "True", "stated_in_filing", "missed",
  "on or about February 14, 2026, the Company detected the Cyber Incident", ""),
]
# v3 (2026-12-08, user decision on DBX): keep operational_disruption = True but record that it is limited to Dropbox Sign.
# Written to flags_manual_v3.csv (FLAGS_VERSION=3); v2 stays as first written. The value is unchanged, so nothing that
# reads v2 changes; the case page shows the scope note (scripts/cases/build_deep_batch2.py, patch_dbx).
if os.environ.get("FLAGS_VERSION") == "3":
    OUT = os.environ.get("FLAGS_OUT") or str(ROOT / "data" / "cases" / "flags_manual_v3.csv")
    R.append(("DBX", "", "event", "operational_disruption", "8-K 2024-05-01; CORRESP 2024-06-14", "True", "True", "scope_limited_to_dropbox_sign",
              "kept: disruption limited to the Dropbox Sign business; the filings say operations outside it were not affected",
              "the unauthorized access did not impact our operations or the operations of our users outside of Dropbox Sign",
              E + "1467623/000146762324000036/filename1.htm"))
    # 2026-12-09, user decision on DNUT: keep data_exfiltration = False. The flag follows the SEC filings, which do not
    # say data was taken; the company's later breach notice (16 Jun 2025, sample filed with the California AG) says
    # personal information was "impacted". The case page carries the note (scripts/cases/build_deep_batch3.py).
    R.append(("DNUT", "", "event", "data_exfiltration", "8-K 2024-12-11; 10-Q 2025-08-08; notice 2025-06-16", "False", "False", "sec_filings_only",
              "kept: the SEC filings do not say data was taken; the June 2025 breach notice says personal information of certain individuals was impacted",
              "On May 22, 2025, we determined that certain of your personal information was impacted by this incident.",
              "https://oag.ca.gov/system/files/Krispy%20Kreme%20-%20Sample%20Individual%20Notice%20-%20Confidential.pdf"))
with open(OUT, "w", encoding="utf-8-sig", newline="") as fh:
    w = csv.writer(fh); w.writerow(COLS)
    for r in R:
        cid, acc, *rest = r
        w.writerow([cid, inc(cid), acc, *rest])
print("wrote", OUT, len(R), "rows")
