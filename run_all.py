"""Run the filing pipeline or rebuild a single stage from its CSV inputs.

Usage: python run_all.py --step all [--limit 20]
Stages: universe, index, tenk, features, events, analysis.
"""
import argparse
from pathlib import Path
import sys
import time

import pandas as pd

from src import analysis, config, efts, events, features, filings_index, overrides, tenk, universe
from src.sec_client import SECClient

P = config.PROCESSED
O = config.OUTPUT
STEPS = ["universe", "index", "tenk", "features", "events", "analysis"]


def log(msg):
    print(time.strftime("%H:%M:%S"), msg, flush=True)


def refresh_events(index, processed, write=True):
    """Rebuild the confirmed event table from candidates and review decisions.

    write=False (the v2 analysis) computes the same table in memory and writes nothing.
    """
    candidates_path = processed / "cyber_8k_candidates.csv"
    events_path = processed / "cyber_8k_events.csv"
    string_fields = dict.fromkeys(["cik", "items", "disclosure_item", "accession"], str)
    if candidates_path.exists():
        candidates = pd.read_csv(candidates_path, dtype=string_fields)
    else:
        # Older releases stored every candidate in the event table, sometimes without headers.
        try:
            legacy = pd.read_csv(events_path, dtype=string_fields)
            candidates = legacy[events.CANDIDATE_COLUMNS]
        except pd.errors.EmptyDataError:
            candidates = pd.DataFrame(columns=events.CANDIDATE_COLUMNS)
        if write:
            candidates.to_csv(candidates_path, index=False)
    eligible = events.reviewed_filings(candidates, processed / "event_reviews.csv")
    confirmed = events.add_incident_ids(eligible, index)
    if write:
        confirmed.to_csv(events_path, index=False)
    log(f"[8-K] Included {len(confirmed)} of {len(candidates)} screened disclosures")
    return confirmed


def analysis_inputs(processed, choice, use_overrides, refreshed_10k=False):
    """Pick the analysis inputs and the output suffix.

    v2: the corrected Item 1C extraction (tenk_item1c_v2 / governance_features_v2) plus the manual overrides;
    outputs get a _v2 suffix and no input file is written. v1: the original inputs and file names, unchanged.
    v3: as v2, but the features come from governance_features_v3.csv (frozen rule set src/features_v3.py,
    validated on the labelled test set; written by scripts/recode_v3.py); outputs get a _v3 suffix.
    auto: v3 when tenk_item1c_v2 and governance_features_v3 exist, else v2 when both _v2 files exist, else v1.
    The _v2/_v3 files come from reextract_tenk.py / build_curated.py / recode_v3.py, so when this run has just
    rebuilt the 10-K tables (tenk / features step) they are stale and auto picks v1.
    """
    has_v2 = all((processed / f).exists() for f in ("tenk_item1c_v2.csv", "governance_features_v2.csv"))
    has_v3 = all((processed / f).exists() for f in ("tenk_item1c_v2.csv", "governance_features_v3.csv"))
    if choice == "v2" and not has_v2:
        raise SystemExit("--analysis-input v2: tenk_item1c_v2.csv / governance_features_v2.csv not found")
    if choice == "v3" and not has_v3:
        raise SystemExit("--analysis-input v3: tenk_item1c_v2.csv / governance_features_v3.csv not found "
                         "(run scripts/recode_v3.py)")
    if choice == "v3" or (choice == "auto" and has_v3 and not refreshed_10k):
        return "tenk_item1c_v2.csv", "governance_features_v3.csv", "_v3", use_overrides
    v2 = choice == "v2" or (choice == "auto" and has_v2 and not refreshed_10k)
    if not v2:
        return "tenk_item1c.csv", "governance_features.csv", "", False
    return "tenk_item1c_v2.csv", "governance_features_v2.csv", "_v2", use_overrides


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--step", default="all", choices=STEPS + ["all"])
    ap.add_argument("--limit", type=int, default=0, help="Limit the universe to the first N companies")
    ap.add_argument("--universe-csv", help="Read constituents from a local CSV")
    ap.add_argument("--universe", choices=["sp500", "russell3000", "csv"], default="russell3000")
    ap.add_argument("--ticker-map", type=Path, help="Local ticker,cik CSV")
    ap.add_argument("--include-20f", action="store_true", help="Include Item 16K of Form 20-F")
    ap.add_argument("--full-8k-scan", action="store_true", help="Skip the Russell 8-K phrase prefilter")
    ap.add_argument("--start", default=config.WINDOW_START)
    ap.add_argument("--end", default=config.WINDOW_END)
    ap.add_argument("--no-exhibits", action="store_true", help="Skip EX-99 attachments for Items 8.01 and 7.01")
    ap.add_argument("--analysis-input", choices=["auto", "v3", "v2", "v1"], default="auto",
                    help="analysis inputs: v3 = corrected split + rules v3 features + manual overrides, outputs *_v3.csv; "
                         "v2 = corrected Item 1C split + manual overrides, outputs *_v2.csv; "
                         "v1 = original inputs and outputs; auto = v3, else v2, when those files exist")
    ap.add_argument("--no-overrides", action="store_true", help="v2 analysis without the manual override tables")
    a = ap.parse_args()
    config.ensure_dirs()
    steps = STEPS if a.step == "all" else [a.step]
    scope = a.universe
    processed = P if scope == "sp500" else P / scope
    output = O if scope == "sp500" else O / scope
    processed.mkdir(parents=True, exist_ok=True)
    output.mkdir(parents=True, exist_ok=True)
    if scope == "russell3000":
        a.universe_csv = a.universe_csv or config.ROOT.parent / "IWV_holdings.csv"
        bundled_map = config.DATA / "reference" / "ticker_cik.csv"
        if a.ticker_map is None and bundled_map.exists():
            a.ticker_map = bundled_map
    if scope == "csv" and "universe" in steps and not a.universe_csv:
        ap.error("--universe csv requires --universe-csv")
    needs_network = any(step in steps for step in ("index", "tenk", "events"))
    needs_network |= "universe" in steps and not (a.ticker_map and a.universe_csv)
    client = SECClient() if needs_network else None
    analysis_mode = analysis_inputs(processed, a.analysis_input, not a.no_overrides,
                                    refreshed_10k="tenk" in steps or "features" in steps) \
        if "analysis" in steps else ("", "", "", False)

    if "universe" in steps:
        uni, missing = universe.build_universe(client, a.universe_csv, scope, a.ticker_map, config.DATA / "item1c.sqlite")
        if a.limit:
            uni = uni.head(a.limit)
        uni.to_csv(processed / f"{scope}_universe.csv", index=False)
        log(f"[universe] {len(uni)} companies; {len(missing)} tickers without a CIK")
        missing.to_csv(processed / f"{scope}_missing_cik.csv", index=False)
        baseline = config.DATA / "item1c.sqlite"
        if scope == "russell3000" and baseline.exists():
            universe.existing_coverage(uni, baseline).to_csv(
                processed / "existing_coverage.csv", index=False)

    uni = pd.read_csv(processed / f"{scope}_universe.csv", dtype={"cik": str})

    if "index" in steps:
        meta, idx = filings_index.build_index(client, uni, a.start, a.end, log)
        meta.to_csv(processed / "company_meta.csv", index=False)
        idx.to_csv(processed / "filings_index.csv", index=False)
        log(f"[index] {len(idx)} filings")

    idx = pd.read_csv(processed / "filings_index.csv", dtype={"cik": str, "items": str}) if (processed / "filings_index.csv").exists() else None

    if "tenk" in steps:
        tk = tenk.select_10k(idx, include_20f=a.include_20f)
        rows, facts = tenk.process_10k(client, tk, log)
        rows.to_csv(processed / "tenk_item1c.csv", index=False)
        facts.to_csv(processed / "tenk_cyd_facts.csv", index=False)
        log(f"[10-K] {len(rows)} filings; extraction statuses: {rows['status'].value_counts().to_dict()}")

    if "features" in steps:
        rows = pd.read_csv(processed / "tenk_item1c.csv", dtype={"cik": str})
        feats = features.build_features(rows)
        feats.to_csv(processed / "governance_features.csv", index=False)
        log(f"[features] {len(feats)} rows")

    if "events" in steps:
        cands = events.candidate_8ks(idx)
        log(f"[8-K] Screening {len(cands)} candidate filings")
        if scope == "russell3000" and not a.full_8k_scan:
            hits = efts.search(client, a.start, a.end, ciks=uni["cik"])
            hits.to_csv(processed / "efts_cyber_hits.csv", index=False)
            cands = efts.apply_prefilter(cands, hits)
        ev = events.classify_8ks(client, cands, fetch_exhibits=not a.no_exhibits, log=log)
        ev.to_csv(processed / "cyber_8k_candidates.csv", index=False)
        log(f"[8-K] {len(ev)} filings passed screening")
        if "analysis" not in steps or analysis_mode[2]:
            refresh_events(idx, processed)  # a v2 analysis does not write the event table, so write it here

    if "analysis" in steps:
        tenk_file, feat_file, sfx, use_ov = analysis_mode
        out =lambda name: output / f"{name}{sfx}.csv"
        log(f"[analysis] inputs {tenk_file}, {feat_file}; manual overrides {'on' if use_ov else 'off'}")
        feats = pd.read_csv(processed / feat_file, dtype={"cik": str, "accession": str}, low_memory=False)
        rows = pd.read_csv(processed / tenk_file, dtype={"cik": str, "accession": str}, low_memory=False)
        if use_ov:
            feats = overrides.apply_disclosures(feats)
        analysis.governance_by_sector(feats, uni).to_csv(out("governance_by_sector"), index=False)
        if "in_sp500" in uni and uni["in_sp500"].notna().any():
            analysis.governance_by_sector(feats, uni, by="in_sp500").to_csv(out("governance_sp500_vs_rest"), index=False)
        analysis.categorical_shares(feats, "lead_role").to_csv(out("lead_role_shares"), index=False)
        analysis.categorical_shares(feats, "reports_to").to_csv(out("reports_to_shares"), index=False)
        analysis.feature_changes(feats).to_csv(out("feature_changes"), index=False)
        analysis.boilerplate_similarity(rows, uni).to_csv(out("boilerplate_similarity"), index=False)
        analysis.xbrl_consistency(rows, feats).to_csv(out("xbrl_text_consistency"), index=False)
        analysis.validation_sample(feats).to_csv(out("validation_sample_to_label"), index=False)
        if (processed / "cyber_8k_candidates.csv").exists() or (processed / "cyber_8k_events.csv").exists():
            # v1 keeps the original behaviour (it rewrites cyber_8k_events.csv); v2 never writes an input file
            ev = refresh_events(idx, processed, write=not sfx)
            if use_ov:
                ev = overrides.apply_filings(ev)
                ev.to_csv(out("events_filings"), index=False)
            m, s, t, mat = analysis.events_summary(ev, uni)
            m.to_csv(out("events_by_month"), index=False)
            s.to_csv(out("events_by_sector"), index=False)
            t.to_csv(out("events_features_by_item"), index=False)
            mat.to_csv(out("events_materiality"), index=False)
            if sfx:
                analysis.materiality_by_basis(ev).to_csv(out("events_materiality_by_basis"), index=False)
            analysis.governance_vs_incident(feats, ev).to_csv(out("governance_vs_incident"), index=False)
        log(f"[analysis] Results saved to {output} (suffix '{sfx}')")

    log(f"Finished. Network requests: {client.n_network if client else 0}")


if __name__ == "__main__":
    sys.exit(main())
