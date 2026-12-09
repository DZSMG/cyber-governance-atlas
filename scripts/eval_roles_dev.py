"""Compare the lead_role / reports_to rules (v2 = src/features.py, v3 = src/features_v3.py) on the
development half of the manual labels only. Truth = the rule's category when human_label is y, else the
human_value the labeller picked. Read-only; prints accuracy, confusion matrices and weighted shares.

    python scripts/eval_roles_dev.py [--show lead_role|reports_to] [--k 5]
"""
import argparse
import re
import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT)); sys.path.insert(0, str(ROOT / "scripts"))
from score_labels import LABELS, _default, _label, filter_split, load  # noqa: E402
from src import features as v2  # noqa: E402
from src import features_v3 as v3  # noqa: E402

RULES = {"lead_role": {"v2": v2.lead_role, "v3": v3.lead_role},
         "reports_to": {"v2": v2.reports_to, "v3": v3.reports_to}}
HINT = {"lead_role": r"chief|officer|CISO|CIO|CTO|head|director|vice\s+president|lead|responsib",
        "reports_to": r"report|direction|under\s+the"}


def frame(part="dev", split_file=LABELS / "split_v4.csv"):
    lab = filter_split(load(_default("label_pack_150"), "labels"), split_file, part)
    lab = lab[lab.feature.isin(RULES)].copy()
    lab["lab"] = _label(lab.human_label)
    lab = lab[lab.lab.isin(["y", "n"])]
    lab["truth"] = lab.rule_value.where(lab.lab == "y", lab.human_value).str.strip()
    text = pd.read_csv(LABELS / "label_pack_150_filings.csv", usecols=["filing_id", "item1c_text"])
    lab = lab.merge(text, on="filing_id")
    for feat, fs in RULES.items():
        m = lab.feature == feat
        for v, f in fs.items():
            lab.loc[m, v] = [f(t) for t in lab.loc[m, "item1c_text"]]
    lab["w"] = pd.to_numeric(lab.sample_weight)
    return lab


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--show", nargs="*", default=[])
    ap.add_argument("--version", default="v3")
    ap.add_argument("--k", type=int, default=5)
    a = ap.parse_args()
    sys.stdout.reconfigure(encoding="utf-8")
    df = frame()
    for feat in RULES:
        g = df[df.feature == feat]
        mism = (g.v2 != g.rule_value.str.strip()).sum()
        print(f"\n===== {feat}: n={len(g)}  v2 vs pack rule_value mismatches: {mism}")
        for v in ("v2", "v3"):
            acc = (g[v] == g.truth).mean()
            accw = (g.w * (g[v] == g.truth)).sum() / g.w.sum()
            print(f"{v}: accuracy {acc:.3f}  weighted {accw:.3f}")
        for v in ("v2", "v3"):
            print(f"\nconfusion {v} (rows = truth, cols = rule):")
            print(pd.crosstab(g.truth, g[v]).to_string())
        sh = pd.DataFrame({k: g.groupby(g[c]).w.sum() / g.w.sum() * 100 for k, c in
                           (("human%", "truth"), ("v2%", "v2"), ("v3%", "v3"))}).fillna(0).round(1)
        print("\nweighted shares:\n", sh.to_string())
    pat_cache = {}
    for feat in a.show:
        g = df[(df.feature == feat) & (df[a.version] != df.truth)]
        pat = pat_cache.setdefault(feat, re.compile(HINT[feat], re.I))
        print(f"\n--- {feat} {a.version} errors: {len(g)}")
        for (t, r), gg in g.groupby(["truth", a.version]):
            print(f"  [{t} -> rule {r}] x{len(gg)}")
            for _, row in gg.head(a.k).iterrows():
                print(f"    {row.filing_id} {row.ticker} | {row.note[:140]}")
                ss = [s for s in re.split(r"(?<=[.;])\s+", re.sub(r"\s+", " ", row.item1c_text)) if pat.search(s)]
                for s in ss[:2]:
                    print("       ·", s[:260])


if __name__ == "__main__":
    main()
