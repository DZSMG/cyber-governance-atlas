#!/usr/bin/env python
"""Step 2 (A5): descriptive event-side figures with exact-style intervals. Read-only inputs; writes
data/output/russell3000/events_descriptive_v3.csv. The 35 incidents are Item 1.05 filings only (8.01/7.01 recall is
5/344, task B3). Hypothesis-generating description, not a test; no causal reading.  python scripts/depth_step2.py
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
CUR = ROOT / "data" / "curated" / "russell3000_v3"
OUT = ROOT / "data" / "output" / "russell3000"
SIZE = ["Large (top 200)", "Mid (201-1000)", "Small (1001+)"]
rng = np.random.default_rng(20261212)


def truthy(s):
    return s.astype(str).str.lower().isin(["true", "1"]).to_numpy().astype(float)


def wilson(k, n, z=1.96):
    if n == 0:
        return np.nan, np.nan
    p = k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * np.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return (c - h) * 100, (c + h) * 100


def main():
    ev = pd.read_csv(CUR / "events_v2.csv", dtype={"cik": str})
    disc = pd.read_csv(CUR / "disclosures.csv", low_memory=False, dtype={"cik": str})
    for c in ("is_latest", "text_usable"):
        disc[c] = disc[c].astype(str).str.lower().eq("true")
    rows = []

    def add(section, key, k, n, note=""):
        lo, hi = wilson(k, n)
        rows.append({"section": section, "key": key, "k": k, "n": n, "pct": round(k / n * 100, 1) if n else np.nan,
                     "lo": round(lo, 1), "hi": round(hi, 1), "note": note})

    latest = disc[disc.is_latest & disc.text_usable].copy()
    ev_ciks = set(ev.cik)
    latest["is_event_co"] = latest.cik.isin(ev_ciks)
    add("scope", "companies with >=1 Item 1.05 incident, latest usable sample", int(latest.is_event_co.sum()), len(latest),
        f"{len(ev)} incidents / {ev.cik.nunique()} companies in events_v2; Item 1.05 only")
    for s in SIZE:
        g = latest[latest.size_bucket == s]
        add("incidence by size", s, int(g.is_event_co.sum()), len(g))
    for s, g in latest.groupby("gics_sector"):
        add("incidence by sector", s, int(g.is_event_co.sum()), len(g))
    for lab, m in (("in S&P 500", latest.in_sp500.astype(str).str.lower().eq("true")),
                   ("not in S&P 500", ~latest.in_sp500.astype(str).str.lower().eq("true"))):
        add("incidence by index", lab, int(latest[m].is_event_co.sum()), int(m.sum()))
    # size-stratified comparison of latest governance disclosure, event vs other companies
    feats = ["has_ciso", "reports_to_disclosed", "tabletop", "freq_quarterly", "discloses_leader_experience"]
    for f in feats:
        latest[f + "_x"] = truthy(latest[f])
        diffs = []
        for s in SIZE:
            g = latest[latest.size_bucket == s]
            a, b = g[g.is_event_co][f + "_x"].to_numpy(), g[~g.is_event_co][f + "_x"].to_numpy()
            if len(a) >= 2:
                diffs.append((s, len(a), a.mean() * 100, b.mean() * 100))
        # standardised difference: weight each size band by event-company count
        w = np.array([d[1] for d in diffs], float)
        est = float(np.sum(w * np.array([d[2] - d[3] for d in diffs])) / w.sum())
        bs = []
        for _ in range(2000):
            tot = 0.0
            for s, n_e, _, _ in diffs:
                g = latest[latest.size_bucket == s]
                a, b = g[g.is_event_co][f + "_x"].to_numpy(), g[~g.is_event_co][f + "_x"].to_numpy()
                tot += n_e * (rng.choice(a, len(a)).mean() - rng.choice(b, len(b)).mean()) * 100
            bs.append(tot / w.sum())
        lo, hi = np.percentile(bs, [2.5, 97.5])
        rows.append({"section": "event vs other companies, size-standardised (pp)", "key": f, "k": int(w.sum()),
                     "n": int((~latest.is_event_co).sum()), "pct": round(est, 1), "lo": round(lo, 1), "hi": round(hi, 1),
                     "note": "diff = event minus other, weights = event companies per size band; latest 10-K is often AFTER the incident"})
    # pre / post incident 10-Ks (prior_incident_mentioned is a lower bound; recall 0.69)
    first = ev.groupby("cik").first_filing_date.min()
    d = disc[disc.text_usable & disc.cik.isin(ev_ciks)].copy()
    d["first_inc"] = pd.to_datetime(d.cik.map(first))
    d["filing_date"] = pd.to_datetime(d.filing_date)
    d["post"] = d.filing_date > d.first_inc
    d["pim"] = truthy(d.prior_incident_mentioned)
    for lab, g in (("10-Ks filed before the first Item 1.05", d[~d.post]), ("10-Ks filed after", d[d.post])):
        add("prior_incident_mentioned (lower bound)", lab, int(g.pim.sum()), len(g), f"{g.cik.nunique()} companies")
    comp = d.groupby(["cik", "post"]).pim.max().unstack()
    both = comp.dropna()
    n_up = int(((both[False] == 0) & (both[True] == 1)).sum()); n_down = int(((both[False] == 1) & (both[True] == 0)).sum())
    rows.append({"section": "prior_incident_mentioned paired by company", "key": "companies with both pre and post 10-K", "k": n_up,
                 "n": len(both), "pct": np.nan, "lo": np.nan, "hi": np.nan,
                 "note": f"0->1: {n_up}; 1->0: {n_down}; same: {len(both) - n_up - n_down}"})
    # materiality bases (manual coding of the first Item 1.05 filing)
    for col in ("materiality_first", "financial_first"):
        vc = ev[col].value_counts()
        for k, v in vc.items():
            add(f"{col} (manual)", k, int(v), len(ev), "first Item 1.05 filing of each of the 35 incidents")
    add("8-K/A follow-up", "incidents with an amendment", int(ev.has_amendment.astype(str).str.lower().eq("true").sum()), len(ev))
    pd.DataFrame(rows).to_csv(OUT / "events_descriptive_v3.csv", index=False, encoding="utf-8-sig")
    print(pd.DataFrame(rows).to_string(index=False))


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
