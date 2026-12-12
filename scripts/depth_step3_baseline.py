#!/usr/bin/env python
"""Step 3 (B4): freeze the baseline for the next-year re-measurement of the recommendation register.
Read-only on inputs; writes data/output/russell3000/retest_baseline_v3.csv. Descriptive: a later change only
counts as 'moved' under the rule in the decision_rule column. No forecasts, no causal reading.
    python scripts/depth_step3_baseline.py
"""
import datetime
import hashlib
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "data" / "output" / "russell3000"
CUR = ROOT / "data" / "curated" / "russell3000_v3"

MOVE = ("moved only if the 95% interval of the change excludes 0 and the change exceeds the flip rate of "
        "near-identical texts (change_vs_noise_v3.csv, 0-1.2%)")


def wilson(k, n, z=1.96):
    p = k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * np.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return round((c - h) * 100, 1), round((c + h) * 100, 1)


def main():
    unc = pd.read_csv(OUT / "uncertainty_v3.csv")
    gap = pd.read_csv(OUT / "adjusted_gaps_v3.csv")
    mech = pd.read_csv(OUT / "mechanical_checks_v3.csv")
    ev = pd.read_csv(OUT / "events_descriptive_v3.csv")
    disc = pd.read_csv(CUR / "disclosures.csv", low_memory=False)
    latest = disc[disc.is_latest.astype(str).eq("True") & disc.text_usable.astype(str).eq("True")]
    h = hashlib.sha256((ROOT / "src" / "features_v3.py").read_bytes()).hexdigest()
    today = datetime.date.today().isoformat()
    rows = []

    def add(rid, metric, group, value, lo, hi, source, rule=MOVE):
        rows.append({"rec_id": rid, "metric": metric, "group": group, "baseline": value, "lo": lo, "hi": hi,
                     "source": source, "decision_rule": rule, "frozen_on": today, "rules_sha256": h,
                     "sample": "latest usable 10-K per company, Russell 3000 holdings of 2026-12-04, FY cohort Y3"})

    def u(rid, feat, group, col="raw_pct", lo="raw_lo", hi="raw_hi"):
        r = unc[(unc.feature == feat) & (unc.group == group)].iloc[0]
        add(rid, f"{feat} share (%)", group, r[col], r[lo], r[hi], "uncertainty_v3.csv")

    def g(rid, feat, contrast, model):
        r = gap[(gap.feature == feat) & gap.contrast.str.startswith(contrast) & (gap.model == model)].iloc[0]
        add(rid, f"{feat}: {contrast} minus {'not regulated' if contrast == 'regulated' else 'Small'}, pp ({model})", "latest usable", r.diff_pp, r.lo, r.hi, "adjusted_gaps_v3.csv",
            "gap counts as closed if the 95% interval of the next-year adjusted gap includes 0")

    u("R1", "reports_to_disclosed", "Small (1001+)"); u("R1", "reports_to_disclosed", "All latest-year filings")
    g("R1", "reports_to_disclosed", "Large", "size + sector FE")
    for grp, lab in ((latest, "All latest-year filings"), (latest[latest.size_bucket == "Small (1001+)"], "Small (1001+)")):
        for k in ("periodic_unspecified", "quarterly_or_more"):
            n = len(grp); kk = int((grp.board_reporting_freq == k).sum())
            lo, hi = wilson(kk, n)
            add("R2", f"board_reporting_freq = {k} (%)", lab, round(kk / n * 100, 1), lo, hi, "disclosures.csv")
    for f in ("has_ciso", "discloses_leader_experience"):
        u("R3", f, "Small (1001+)"); g("R3", f, "Large", "size + sector FE")
    u("R4", "tabletop", "Small (1001+)"); g("R4", "tabletop", "Large", "size + sector FE")
    for f in ("employee_training", "incident_response_plan", "board_audit_committee"):
        g("R5", f, "Large", "size + sector FE")
    for _, r in mech[mech.metric.str.contains("same size-tercile")].iterrows():
        add("R6", r.metric, "latest usable", r.value, "", "", "mechanical_checks_v3.csv",
            "re-run depth_step1.py; alternative-score tercile agreement stays within +-5 points = no new evidence")
    g("R7", "board_risk_committee", "regulated", "regulated + size + sector FE")
    x = pd.read_csv(CUR / "xbrl_text_consistency.csv")
    for _, r in x.iterrows():
        lo, hi = wilson(round(r.xbrl_true_share * r.n), int(r.n))
        add("R8", f"XBRL flag true share (%): {r.xbrl_flag}", "filings with the flag", round(r.xbrl_true_share * 100, 1), lo, hi,
            "xbrl_text_consistency.csv", "flag still discriminates only if its share of true is below 95% next year")
    add("R9", "third_party_assessor specificity (not reported)", "150 labelled filings", 0.429, "", "", "uncertainty_v3.csv",
        "re-estimate on a fresh labelled sample of 50 filings; reported again only if specificity >= 0.80")
    r = ev[(ev.section == "materiality_first (manual)") & (ev.key == "undetermined")].iloc[0]
    add("R10", "first Item 1.05 filing: materiality 'undetermined' (%)", "35 incidents (1.05 only)", r.pct, r.lo, r.hi,
        "events_descriptive_v3.csv", "observation only; new 1.05 filings are few, report counts with exact intervals")
    for key in ("10-Ks filed before the first Item 1.05", "10-Ks filed after"):
        r = ev[(ev.section == "prior_incident_mentioned (lower bound)") & (ev.key == key)].iloc[0]
        add("R11", f"prior_incident_mentioned (%), {key}", "event companies", r.pct, r.lo, r.hi, "events_descriptive_v3.csv",
            "observation only; no action recommended")
    pd.DataFrame(rows).to_csv(OUT / "retest_baseline_v3.csv", index=False, encoding="utf-8-sig")
    print(f"retest baseline: {len(rows)} rows, rules sha256 {h[:12]}")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
