"""Compare rule sets on the development half of the manual labels (never the test half).

Re-codes each dev filing's Item 1C text (from label_pack_150_filings.csv) with rule set v2 and v3
(src/features_v3.py) and scores both against human_label. Read-only; prints, and with --out writes a CSV.

    python scripts/eval_rules_dev.py [--show incident_response_plan ...] [--out PATH]
"""
import argparse
import re
import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT)); sys.path.insert(0, str(ROOT / "scripts"))
from score_labels import CATEGORICAL, LABELS, _default, _label, _prf, _rule, filter_split, load  # noqa: E402
from src.features_v3 import binary_rules  # noqa: E402

HINT = {
    "incident_response_plan": r"incident|respon|playbook|escalat",
    "cyber_insurance": r"insurance",
    "cert_cissp_cism": r"certif|CISSP|CISM|credential",
    "board_tech_committee": r"committee",
    "board_governance_committee": r"nominat|governance\s+(?:and\s+\w+\s+)?committee",
    "no_material_effect_statement": r"material",
    "prior_incident_mentioned": r"experienc|incident|attack|breach",
    "freq_annual": r"annual|each\s+year|once\s+a\s+year",
    "tabletop": r"table|exercise|simulat|drill",
    "freq_quarterly": r"quarter|four\s+times|month",
    "vendor_risk_program": r"third[\s-]part|vendor|supplier|service\s+provider",
}


def dev_frame(part="dev", split_file=LABELS / "split_v4.csv"):
    lab = filter_split(load(_default("label_pack_150"), "labels"), split_file, part)
    lab = lab[~lab.feature.isin(CATEGORICAL)]
    text = pd.read_csv(LABELS / "label_pack_150_filings.csv", usecols=["filing_id", "item1c_text"])
    return lab.merge(text, on="filing_id")


def evaluate(df, versions=("v2", "v3")):
    rules = {v: binary_rules(v) for v in versions}
    known = df[_label(df.human_label).isin(["y", "n"])].copy()
    known["truth"] = _label(known.human_label).eq("y")
    rows, preds = [], {}
    for v, fs in rules.items():
        known[v] = [fs[f](t) for f, t in zip(known.feature, known.item1c_text)]
        for feat, g in known.groupby("feature"):
            tp = int((g[v] & g.truth).sum()); fp = int((g[v] & ~g.truth).sum()); fn = int((~g[v] & g.truth).sum())
            p, r, f1 = _prf(tp, fp, fn)
            rows.append({"feature": feat, "rules": v, "n": len(g), "tp": tp, "fp": fp, "fn": fn,
                         "precision": p, "recall": r, "f1": f1})
    return pd.DataFrame(rows), known


def show(known, feat, v="v3", k=5):
    pat = re.compile(HINT.get(feat, feat.split("_")[0]), re.I)
    g = known[known.feature == feat]
    for kind, sel in (("FN (human y, rule n)", g.truth & ~g[v]), ("FP (human n, rule y)", ~g.truth & g[v])):
        print(f"\n--- {feat} {v} {kind}: {int(sel.sum())}")
        for _, r in g[sel].head(k).iterrows():
            print(f"  {r.filing_id} {r.ticker} | note: {r.note[:160]}")
            for s in [s for s in re.split(r"(?<=[.;])\s+", re.sub(r"\s+", " ", r.item1c_text)) if pat.search(s)][:3]:
                print("     ·", s[:300])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--show", nargs="*", default=[])
    ap.add_argument("--version", default="v3")
    ap.add_argument("--out", type=Path, default=None)
    a = ap.parse_args()
    sys.stdout.reconfigure(encoding="utf-8")
    df = dev_frame()
    res, known = evaluate(df)
    # sanity: v2 recomputed from text must equal the pack's rule_value
    mism = (known.v2 != _rule(known.rule_value)).sum()
    print(f"dev rows {len(known)}; v2 vs pack rule_value mismatches: {mism}")
    w = res.pivot(index="feature", columns="rules", values=["precision", "recall", "f1"]).round(3)
    w[("f1", "delta")] = (w[("f1", "v3")] - w[("f1", "v2")]).round(3)
    print(w.to_string())
    for f in a.show:
        show(known, f, a.version)
    if a.out:
        res.round(3).to_csv(a.out, index=False, encoding="utf-8-sig")


if __name__ == "__main__":
    main()
