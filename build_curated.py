"""Build analysis-ready tables from pipeline outputs.

Usage: python build_curated.py [--scope russell3000] [--iwv ../IWV_holdings.csv] [--rules v3|v2]

--rules v3 (default): reads tenk_item1c_v2.csv and governance_features_v3.csv (frozen rule set
src/features_v3.py, written by scripts/recode_v3.py) and writes data/curated/<scope>_v3/; the board reporting
frequency comes from the validated freq_quarterly / freq_annual features. Nothing in processed/ is written.

--rules v2: the earlier behaviour. Reads data/processed/<scope>/ and writes data/curated/<scope>/. When the
corrected re-extraction (tenk_item1c_v2.csv from reextract_tenk.py) exists it is used, and features are recoded
from its text into governance_features_v2.csv; the originals are not modified.
"""
import argparse
from pathlib import Path

import pandas as pd

from src import config
from src.curate import build, dictionary_frame, xbrl_consistency
from src.features import build_features


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--scope", default="russell3000")
    ap.add_argument("--iwv", type=Path, default=config.ROOT.parent / "IWV_holdings.csv")
    ap.add_argument("--rules", choices=["v3", "v2"], default="v3")
    a = ap.parse_args()
    p = config.PROCESSED / a.scope
    out = config.DATA / "curated" / (f"{a.scope}_v3" if a.rules == "v3" else a.scope)
    out.mkdir(parents=True, exist_ok=True)
    s = {"cik": str, "accession": str}
    read = lambda f: pd.read_csv(f, dtype=s, low_memory=False)

    if a.rules == "v3":
        for f in ("tenk_item1c_v2.csv", "governance_features_v3.csv"):
            if not (p / f).exists():
                raise SystemExit(f"--rules v3: {f} not found (run reextract_tenk.py / scripts/recode_v3.py)")
        item1c, features = read(p / "tenk_item1c_v2.csv"), read(p / "governance_features_v3.csv")
        print(f"rules v3: {len(features)} feature rows from governance_features_v3.csv -> {out}")
    elif (p / "tenk_item1c_v2.csv").exists():
        item1c = read(p / "tenk_item1c_v2.csv")
        features = build_features(item1c)
        features.to_csv(p / "governance_features_v2.csv", index=False)
        print(f"using re-extracted Item 1C (v2); recoded features: {len(features)} rows")
    else:
        item1c, features = read(p / "tenk_item1c.csv"), read(p / "governance_features.csv")

    universe = read(p / ("russell3000_universe.csv" if a.scope == "russell3000" else "universe.csv"))
    fi = pd.read_csv(p / "filings_index.csv", dtype={"cik": str}, usecols=["cik", "filingDate", "sic", "sic_description"],
                     low_memory=False)
    companies, disclosures, events = build(universe, item1c, features, read(p / "cyber_8k_events.csv"), a.iwv, fi,
                                           freq_from_features=a.rules == "v3")
    tables = {"companies": companies, "disclosures": disclosures, "events": events}
    for name, df in tables.items():
        df.to_csv(out / f"{name}.csv", index=False)
    dictionary_frame(tables).to_csv(out / "data_dictionary.csv", index=False)
    xc, xm = xbrl_consistency(disclosures)
    xc.to_csv(out / "xbrl_text_consistency.csv", index=False)
    xm.to_csv(out / "xbrl_text_mismatches.csv", index=False)

    c, d = companies, disclosures
    print(f"companies {len(c)}  sample_status {c.sample_status.value_counts().to_dict()}")
    print(f"size_bucket {c.size_bucket.value_counts().to_dict()}")
    print(f"disclosures {len(d)}  text_usable {int(d.text_usable.sum())}  minimal {int(d.disclosure_minimal.sum())}  "
          f"suspect {int(d.extraction_suspect.sum())}  balanced-panel rows {int(d.in_balanced_panel.sum())}  "
          f"latest rows {int(d.is_latest.sum())}")
    print(f"status {d.status.value_counts().to_dict()}")
    print(f"board_reporting_freq {d.board_reporting_freq.value_counts().to_dict()}")
    print(f"disclosure_type {d.disclosure_type.value_counts().to_dict()}")
    lat = d[d.is_latest & d.text_usable]
    print("medians by size (latest, usable):")
    print(lat.groupby("size_bucket")[["maturity_score", "score_organization", "score_process",
                                      "score_transparency"]].median().round(1).to_string())
    print("maturity median S&P 500 vs rest:", lat.groupby("in_sp500")["maturity_score"].median().round(1).to_dict())
    print("similarity medians:", d[d.text_usable][["yoy_similarity", "peer_mean_similarity", "sector_peer_similarity",
                                                     "max_peer_similarity"]].median().round(3).to_dict())
    print("max_peer_similarity >= 0.9:", int((d.max_peer_similarity >= 0.9).sum()), "filings;",
          ">= 0.8:", int((d.max_peer_similarity >= 0.8).sum()))
    print(d.nlargest(8, "max_peer_similarity")[["ticker", "cohort", "max_peer_ticker", "max_peer_similarity"]].to_string(index=False))
    lat_rt = lat["reports_to"].value_counts(normalize=True).round(3).to_dict()
    print("reports_to (latest, usable):", lat_rt)
    print("sub_industry:", c.sub_industry.value_counts().head(25).to_dict())
    print("regulatory_regime:", c.regulatory_regime.value_counts().to_dict())
    print("maturity median by regulated:", lat.groupby("cyber_regulated")["maturity_score"].median().to_dict())
    print("XBRL vs text:")
    print(xc.drop(columns=["meaning"]).to_string(index=False))
    print(f"events {len(events)}  wrote to {out}")


if __name__ == "__main__":
    main()
