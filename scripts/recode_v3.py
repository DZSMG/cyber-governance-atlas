"""Re-code every filing's Item 1C with rule set v3 (src/features_v3.py) into a NEW file.

Reads data/processed/<scope>/governance_features_v2.csv and tenk_item1c_v2.csv (for the text files);
writes data/processed/<scope>/governance_features_v3.csv with the same columns, where the binary features
and lead_role / reports_to come from v3 and every other column is copied from v2. Existing files are never
modified. Also writes governance_features_v2_v3_prevalence.csv (share of filings per feature, v2 vs v3).

    python scripts/recode_v3.py [--scope russell3000]
"""
import argparse
import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from src.config import INTERIM, PROCESSED  # noqa: E402
from src.features_v3 import binary_rules, lead_role, reports_to  # noqa: E402


def recode(feats, item1c):
    rules = binary_rules("v3")
    paths = item1c.drop_duplicates("accession").set_index("accession").text_file
    out = feats.copy()
    rows = []
    for acc in out.accession:
        p = paths.get(acc)
        text = (INTERIM / p).read_text(encoding="utf-8") if isinstance(p, str) else ""
        r = {k: f(text) for k, f in rules.items()} if text else {k: None for k in rules}
        r["lead_role"] = lead_role(text) if text else None
        r["reports_to"] = reports_to(text) if text else None
        rows.append(r)
    new = pd.DataFrame(rows, index=out.index)
    for c in new.columns:
        keep = new[c].notna()
        out.loc[keep, c] = new.loc[keep, c]
    return out, int((~new.lead_role.notna()).sum())


def prevalence(v2, v3, cols):
    rows = []
    for c in cols:
        a = v2[c].astype(str).str.lower().isin(["true", "1"]).mean() * 100
        b = v3[c].astype(str).str.lower().isin(["true", "1"]).mean() * 100
        rows.append({"feature": c, "v2_pct": round(a, 1), "v3_pct": round(b, 1), "change_pp": round(b - a, 1)})
    return pd.DataFrame(rows)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--scope", default="russell3000")
    a = ap.parse_args()
    p = PROCESSED / a.scope
    out_path = p / "governance_features_v3.csv"
    s = {"cik": str, "accession": str}
    feats = pd.read_csv(p / "governance_features_v2.csv", dtype=s, low_memory=False)
    item1c = pd.read_csv(p / "tenk_item1c_v2.csv", dtype=s, usecols=["accession", "text_file"], low_memory=False)
    v3, missing = recode(feats, item1c)
    v3.to_csv(out_path, index=False)
    cols = list(binary_rules("v3"))
    prev = prevalence(feats, v3, cols)
    prev.to_csv(p / "governance_features_v2_v3_prevalence.csv", index=False)
    sys.stdout.reconfigure(encoding="utf-8")
    print(f"{len(v3)} filings recoded -> {out_path.name}; without text (kept v2 values): {missing}")
    print(prev.sort_values("change_pp").to_string(index=False))
    for c in ("lead_role", "reports_to"):
        d = pd.DataFrame({"v2": feats[c].value_counts(normalize=True) * 100, "v3": v3[c].value_counts(normalize=True) * 100})
        print(f"\n{c} (% of filings):\n", d.fillna(0).round(1).to_string())


if __name__ == "__main__":
    main()
