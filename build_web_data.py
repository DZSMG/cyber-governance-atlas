"""Export compact JSON for the web prototype from data/curated/<scope>/.

Usage: python build_web_data.py [--scope russell3000] [--rules v3|v2]
Writes web/data/companies.json (one record per company, latest usable disclosure)
and web/data/site.json (aggregates: panel changes, XBRL check, events, summary).

--rules v3 (default) reads data/curated/<scope>_v3/ (build_curated.py --rules v3) and adds site.json "rules":
the rule version plus, per page feature, the test-set precision / recall / F1 and the reliability tier from
data/labels/feature_tiers_v3_rev1.csv. --rules v2 reads data/curated/<scope>/ as before.
"""
import argparse
import json
import math

import pandas as pd

from src import config, depth_web, overrides

FEATURES = [  # key in disclosures -> label on the page
    ("has_ciso", "Names a CISO"),
    ("board_audit_committee", "Audit committee oversees"),
    ("board_risk_committee", "Risk committee oversees"),
    ("board_tech_committee", "Technology committee oversees"),
    ("quarterly", "Board briefed quarterly or more"),
    ("reports_to_disclosed", "States the reporting line"),
    ("fw_nist", "Cites NIST"),
    ("fw_iso27001", "Cites ISO 27001"),
    ("pen_testing", "Penetration testing"),
    ("tabletop", "Tabletop exercises"),
    ("incident_response_plan", "Incident response plan"),
    ("vendor_risk_program", "Vendor risk program"),
    ("cyber_insurance", "Cyber insurance"),
    ("cert_cissp_cism", "CISSP / CISM credentials"),
    ("discloses_leader_experience", "Leader's years of experience"),
]
LEAD = ["CISO", "CSO", "CIO", "CTO", "CDO", "Security VP/Director", "IT VP/Director", "Other/Unspecified"]
REPORTS = ["CEO", "CIO", "CFO", "CRO", "Legal", "COO", "CTO", "CSO", "CDO", "Other executive", "Board", "Unspecified"]
FREQ = ["quarterly_or_more", "annual", "periodic_unspecified", "not_mentioned"]
SIZE = ["Large (top 200)", "Mid (201-1000)", "Small (1001+)"]
DTYPE = ["specific", "standard", "boilerplate", "changing", "minimal", "extraction_suspect", "not_found"]


RULES_VERSION = "rules-v3 750621f"


def _ops_scope():
    """Tickers whose "operations disrupted" flag is kept but limited in scope (data/cases/flags_manual_v3.csv,
    basis scope_limited_*; user decision 2026-12-08 for DBX). Shown as ob on the event; the value is not changed."""
    import csv
    f = config.ROOT / "data" / "cases" / "flags_manual_v3.csv"
    if not f.exists():
        return {}
    with open(f, encoding="utf-8-sig") as fh:
        return {r["case_id"]: r["basis"] for r in csv.DictReader(fh)
                if r["field"] == "operational_disruption" and r["basis"].startswith("scope_limited")}


OPS_SCOPE = _ops_scope()
# page key -> labelled feature whose test score and tier it carries
TIER_SOURCE = {"quarterly": "freq_quarterly", "reports_to_disclosed": "reports_to", "lead_role": "lead_role",
               "prior_incident_mentioned": "prior_incident_mentioned", "no_material_effect_statement": "no_material_effect_statement"}


def num(x, nd=1):
    return None if x is None or (isinstance(x, float) and math.isnan(x)) else round(float(x), nd)


def rule_meta():
    """Test-set scores (rules v3, scored once) and tiers for the features the page shows."""
    lab = config.DATA / "labels"
    tiers = pd.read_csv(lab / "feature_tiers_v3_rev1.csv").set_index("feature")
    sc = pd.read_csv(lab / "label_scores_test_v3.csv")
    sc = sc[(sc.rules == "v3") & (sc.part == "test")].set_index("feature")
    out = {}
    for key in [k for k, _ in FEATURES] + ["lead_role", "prior_incident_mentioned", "no_material_effect_statement"]:
        f = TIER_SOURCE.get(key, key)
        if f not in tiers.index:
            out[key] = {"tier": "unvalidated"}
            continue
        tr, s = tiers.loc[f], (sc.loc[f] if f in sc.index else None)
        rec = {"tier": {"结论": "conclusive", "谨慎": "caution", "移除": "removed"}[tr.tier_final],
               "metric": {"F1": "f1", "accuracy": "accuracy"}.get(str(tr.metric), "precision"),
               "basis": "rare_sample" if "补样" in str(tr.metric) else "test", "value": num(tr.basis_value, 3),
               "pos": int(tr.test_pos) if tr.test_pos == tr.test_pos else None}
        if s is not None and tr.metric != "accuracy":
            rec.update({"p": num(s.precision, 3), "r": num(s.recall, 3), "f1": num(s.f1, 3)})
        out[key] = rec
    return {"version": RULES_VERSION, "test_n": 50, "features": out}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--scope", default="russell3000")
    ap.add_argument("--rules", choices=["v3", "v2"], default="v3")
    a = ap.parse_args()
    cur = config.DATA / "curated" / (f"{a.scope}_v3" if a.rules == "v3" else a.scope)
    if not (cur / "disclosures.csv").exists():
        raise SystemExit(f"{cur} not found: run build_curated.py --rules {a.rules} first")
    out = config.ROOT / "web" / "data"
    out.mkdir(parents=True, exist_ok=True)
    c = pd.read_csv(cur / "companies.csv", dtype={"cik": str}, low_memory=False)
    d = pd.read_csv(cur / "disclosures.csv", dtype={"cik": str}, low_memory=False)
    # manual materiality / flag codes (data/cases/*_v2.csv) override the pipeline's; events.csv itself is not
    # rewritten, the merged table goes to events_v2.csv with *_source columns (manual / auto)
    e = overrides.apply_events(pd.read_csv(cur / "events.csv", dtype={"cik": str}))
    e.to_csv(cur / "events_v2.csv", index=False)
    xc = pd.read_csv(cur / "xbrl_text_consistency.csv")
    d["quarterly"] = d["board_reporting_freq"].eq("quarterly_or_more")
    for k, _ in FEATURES:
        d[k] = d[k].astype("boolean").fillna(False).astype(bool)

    u = d[d["text_usable"]].sort_values("cohort")
    latest = u.groupby("cik").tail(1).set_index("cik")
    sectors = sorted(c["gics_sector"].dropna().unique())
    subs = sorted(c["sub_industry"].dropna().unique())
    regimes = sorted(c["regulatory_regime"].dropna().unique())

    recs = []
    for r in c.itertuples(index=False):
        L = latest.loc[r.cik] if r.cik in latest.index else None
        rec = {"t": r.ticker, "n": str(r.company).title(), "s": sectors.index(r.gics_sector),
               "u": subs.index(r.sub_industry), "g": regimes.index(r.regulatory_regime),
               "p": int(bool(r.in_sp500)), "z": SIZE.index(r.size_bucket) if r.size_bucket in SIZE else None,
               "k": int(r.size_rank) if r.size_rank == r.size_rank else None, "i": int(r.n_cyber_incidents)}
        if L is not None:
            bits = sum(1 << j for j, (k, _) in enumerate(FEATURES) if bool(L[k]))
            rec.update({"y": L["cohort"], "l": LEAD.index(L["lead_role"]) if L["lead_role"] in LEAD else len(LEAD) - 1,
                        "r": REPORTS.index(L["reports_to"]) if L["reports_to"] in REPORTS else len(REPORTS) - 1,
                        "q": FREQ.index(L["board_reporting_freq"]), "f": bits,
                        "m": num(L["maturity_score"]), "mo": num(L["score_organization"]),
                        "mp": num(L["score_process"]), "mt": num(L["score_transparency"]),
                        "d": DTYPE.index(L["disclosure_type"]), "w": int(L["words"]),
                        "sp": num(L["specificity_per_1k"]), "yy": num(L["yoy_similarity"], 3),
                        "ps": num(L["sector_peer_similarity"], 3), "xs": num(L["max_peer_similarity"], 3),
                        "xt": L["max_peer_ticker"] if isinstance(L["max_peer_ticker"], str) else None,
                        "url": L["url"]})
        recs.append(rec)
    (out / "companies.json").write_text(json.dumps(recs, separators=(",", ":")), encoding="utf-8")

    # Balanced panel: feature shares by year, usable text only, companies usable in all three years.
    bp = d[d["in_balanced_panel"] & d["text_usable"]]
    full = bp.groupby("cik")["cohort"].nunique()
    bp = bp[bp["cik"].isin(full[full == 3].index)]
    panel = {"n": int(bp["cik"].nunique()),
             "shares": {k: [num(100 * bp[bp.cohort == y][k].mean()) for y in ("Y1", "Y2", "Y3")] for k, _ in FEATURES},
             "maturity": [num(bp[bp.cohort == y]["maturity_score"].median()) for y in ("Y1", "Y2", "Y3")],
             "yoy_median": [None] + [num(bp[bp.cohort == y]["yoy_similarity"].median(), 3) for y in ("Y2", "Y3")],
             "yoy_over_095": [None] + [num(100 * (bp[bp.cohort == y]["yoy_similarity"] > 0.95).mean()) for y in ("Y2", "Y3")]}

    # Shared-template pairs: mutual nearest peers with very high similarity, latest year.
    lt = latest.reset_index()
    pairs = []
    seen = set()
    for r in lt.sort_values("max_peer_similarity", ascending=False).itertuples():
        if not isinstance(r.max_peer_ticker, str) or r.max_peer_similarity < 0.9:
            continue
        key = tuple(sorted([r.ticker, r.max_peer_ticker]))
        if key in seen:
            continue
        seen.add(key)
        pairs.append({"a": key[0], "b": key[1], "sim": num(r.max_peer_similarity, 3)})

    # the text rule behind the "third parties engaged" row (outside assessors) is not reported (specificity 0.43):
    # the tag's own share is kept, the text bar is left empty
    xbrl = [{"flag": row.meaning, "xbrl": num(100 * row.xbrl_true_share),
             "text": None if row.meaning.startswith("Third parties") else num(100 * row.text_true_share),
             "n": int(row.n)} for row in xc.itertuples()]

    ev = [{"t": r.ticker, "n": str(r.company).title(), "d": r.first_filing_date, "s": r.gics_sector,
           "mf": r.materiality_first, "ml": r.materiality_last, "k": int(r.n_filings),
           "ff": r.financial_first or None, "fl": r.financial_last or None, "ms": r.materiality_source,
           "e": bool(r.earnings_8k_within_7d), "p": bool(r.in_sp500),
           "ran": bool(r.mentions_ransomware), "ops": bool(r.operational_disruption),
           "exf": bool(r.data_exfiltration),
           **({"rb": r.mentions_ransomware_basis} if getattr(r, "mentions_ransomware_basis", "") == "inferred_from_description" else {}),
           **({"ob": OPS_SCOPE[r.ticker]} if r.ticker in OPS_SCOPE and r.operational_disruption else {})}
          for r in e.sort_values("first_filing_date").itertuples()]

    site = {
        "features": [{"key": k, "label": lab} for k, lab in FEATURES],
        "lead": LEAD, "reports": REPORTS, "freq": FREQ, "size": SIZE, "dtype": DTYPE,
        "sectors": sectors, "subs": subs, "regimes": regimes,
        "summary": {"companies": int(len(c)), "with10k": int(c["has_10k"].sum()),
                    "filings": int(len(d)), "usable": int(d["text_usable"].sum()),
                    "latest": int(len(latest)), "sp500": int(c["in_sp500"].sum()),
                    "holdings_date": str(c["holdings_date"].iloc[0]), "incidents": int(len(e))},
        "panel": panel, "pairs": pairs[:12], "xbrl": xbrl, "events": ev,
    }
    if a.rules == "v3":
        site["rules"] = rule_meta()
        tiers = pd.read_csv(config.DATA / "labels" / "feature_tiers_v3_rev1.csv")
        site["rules"]["tier_counts"] = {"conclusive": int((tiers.tier_final == "结论").sum()),
                                        "caution": int((tiers.tier_final == "谨慎").sum()),
                                        "removed": int((tiers.tier_final == "移除").sum())}
        if depth_web.available():  # scripts/depth_step1.py, depth_step2.py, depth_step3_baseline.py
            skip = set(tiers[tiers.tier_final == "移除"].feature)
            site.update(depth_web.depth(skip))
            (out / "register.json").write_text(json.dumps(depth_web.register(), separators=(",", ":"), ensure_ascii=False),
                                               encoding="utf-8")
        # extra shares (latest usable filing per company) that the page quotes in text
        b = lambda k: latest[k].astype("boolean").fillna(False).astype(bool)
        site["summary"].update({"prior_incident": num(100 * b("prior_incident_mentioned").mean()),
                                "no_material": num(100 * b("no_material_effect_statement").mean())})
    (out / "site.json").write_text(json.dumps(site, separators=(",", ":"), ensure_ascii=False), encoding="utf-8")
    print(f"companies.json {len(recs)} records, {(out / 'companies.json').stat().st_size // 1024} KB; "
          f"site.json {(out / 'site.json').stat().st_size // 1024} KB; pairs {len(pairs)}; panel n {panel['n']}")
    print("panel maturity", panel["maturity"], "yoy", panel["yoy_median"], panel["yoy_over_095"])
    for k, _ in FEATURES:
        print(f"  {k:30s} {panel['shares'][k]}")


if __name__ == "__main__":
    main()
