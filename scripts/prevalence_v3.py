"""Population share of each binary feature by cohort (year): v2 rules vs v3 rules on all usable 10-Ks,
against the share estimated from the 150 manual labels (dev + test, weighted by sample_weight).

v3_on_sample_pct is the v3 rule on the same 150 labelled filings with the same weights: comparing it with
human_est_pct shows rule error alone; comparing it with v3_pct shows how far the 150-filing sample differs
from the population. ratio_est_pct = v3_pct * human_est_pct / v3_on_sample_pct (ratio estimator).

Usable population = curated disclosures.csv with text_usable, as in the label sample design. Read-only
except for the output data/labels/prevalence_v3_vs_human.csv.
"""
import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT)); sys.path.insert(0, str(ROOT / "scripts"))
from score_labels import CATEGORICAL, LABELS, _default, _label, load  # noqa: E402
from src import config  # noqa: E402
from src.features_v3 import binary_rules  # noqa: E402

SCOPE = "russell3000"


def truthy(s):
    return s.astype(str).str.lower().isin(["true", "1"])


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    p = config.PROCESSED / SCOPE
    s = {"cik": str, "accession": str}
    disc = pd.read_csv(config.DATA / "curated" / SCOPE / "disclosures.csv", dtype=s, low_memory=False)
    disc = disc[disc.text_usable.astype(bool)][["accession", "cohort"]]
    v2 = pd.read_csv(p / "governance_features_v2.csv", dtype=s, low_memory=False).drop(columns=["cohort"])
    v3 = pd.read_csv(p / "governance_features_v3.csv", dtype=s, low_memory=False).drop(columns=["cohort"])
    v2, v3 = disc.merge(v2, on="accession"), disc.merge(v3, on="accession")
    lab = load(_default("label_pack_150"), "labels")
    lab = lab[~lab.feature.isin(CATEGORICAL)]
    lab = lab.merge(pd.read_csv(LABELS / "label_pack_150_filings.csv", dtype=str, usecols=["filing_id", "accession"]),
                    on="filing_id", suffixes=("_x", ""))
    lab = lab[_label(lab.human_label).isin(["y", "n"])].assign(y=lambda d: _label(d.human_label) == "y",
                                                               w=lambda d: pd.to_numeric(d.sample_weight))
    rows = []
    for feat in binary_rules("v3"):
        for coh in ["All"] + sorted(disc.cohort.dropna().unique()):
            a = v2 if coh == "All" else v2[v2.cohort == coh]
            b = v3 if coh == "All" else v3[v3.cohort == coh]
            h = lab[lab.feature == feat]
            if coh != "All":
                h = h[h.cohort == coh]
            hp = (h.w * h.y).sum() / h.w.sum() * 100 if len(h) else float("nan")
            # the v3 rule on the same labelled filings (same weights): separates rule error from sample luck
            hv = h.merge(v3[["accession", feat]].rename(columns={feat: "_r"}), on="accession", how="left")
            sp = (hv.w * truthy(hv._r)).sum() / hv.w.sum() * 100 if len(hv) else float("nan")
            v3p = truthy(b[feat]).mean() * 100
            rows.append({"feature": feat, "cohort": coh, "n_filings": len(b), "v2_pct": truthy(a[feat]).mean() * 100,
                         "v3_pct": v3p, "human_est_pct": hp, "v3_on_sample_pct": sp,
                         "ratio_est_pct": v3p * hp / sp if sp else float("nan"), "n_labeled": len(h)})
    out = pd.DataFrame(rows).round(1)
    out["v2_gap"] = (out.v2_pct - out.human_est_pct).round(1)
    out["v3_gap"] = (out.v3_pct - out.human_est_pct).round(1)
    out["v3_vs_human_in_sample"] = (out.v3_on_sample_pct - out.human_est_pct).round(1)
    out.to_csv(LABELS / "prevalence_v3_vs_human.csv", index=False, encoding="utf-8-sig")
    with pd.option_context("display.width", 200):
        print(out[out.cohort == "All"].drop(columns="cohort").to_string(index=False))
        print()
        w = out.pivot(index="feature", columns="cohort", values=["v2_pct", "v3_pct", "human_est_pct"])
        print(w.drop(columns="All", level=1).round(1).to_string())


if __name__ == "__main__":
    main()
