"""Score rule sets v2 / v3 on the targeted rare-feature sample (data/labels/rare_feature_positive_sample.xlsx).

That sample holds only filings the v2 rule flagged, with a human y/n per row, so it measures precision.
For v3 it reports: rows v3 still flags (precision among them) and human-y rows v3 drops (lost positives).
Filings that are in the held-out test split of the 150-filing pack are excluded. Read-only.

    python scripts/eval_rare_sample.py [--feature board_governance_committee ...] [--show]
"""
import argparse
import re
import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT)); sys.path.insert(0, str(ROOT / "scripts"))
from score_labels import LABELS  # noqa: E402
from src.config import INTERIM, PROCESSED  # noqa: E402
from src.features_v3 import binary_rules  # noqa: E402
from src.xlsx_lite import read_xlsx  # noqa: E402


def load_sample():
    rows = read_xlsx(LABELS / "rare_feature_positive_sample.xlsx", "labels")
    i = next(k for k, r in enumerate(rows) if "样本 ID" in r)
    head = rows[i]
    body = [r + [""] * (len(head) - len(r)) for r in rows[i + 1:] if any(str(x).strip() for x in r)]
    df = pd.DataFrame(body, columns=head).rename(columns={"样本 ID": "sample_id", "特征": "feature", "Ticker": "ticker",
                                                         "人工标注": "human_label", "判定依据": "note", "Accession": "accession"})
    df = df[df.sample_id.str.strip() != ""]
    idx = pd.read_csv(PROCESSED / "russell3000" / "tenk_item1c_v2.csv", dtype=str, usecols=["accession", "text_file"])
    df = df.merge(idx, on="accession", how="left")
    df["text"] = [(INTERIM / t).read_text(encoding="utf-8") if isinstance(t, str) else "" for t in df.text_file]
    # keep the held-out test filings out
    pack = pd.read_csv(LABELS / "label_pack_150_filings.csv", dtype=str, usecols=["filing_id", "accession"])
    split = pd.read_csv(LABELS / "split_v4.csv", dtype=str, encoding="utf-8-sig")
    test_acc = set(pack.merge(split[split.split == "test"], on="filing_id").accession)
    df["in_test"] = df.accession.isin(test_acc)
    return df


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--feature", nargs="*", default=None)
    ap.add_argument("--show", action="store_true")
    a = ap.parse_args()
    sys.stdout.reconfigure(encoding="utf-8")
    df = load_sample()
    print(f"sample rows {len(df)}, without text {int((df.text == '').sum())}, in test split (dropped) {int(df.in_test.sum())}")
    df = df[~df.in_test & (df.text != "")]
    lab = df.human_label.str.strip().str.lower()
    df = df[lab.isin(["y", "n"])].assign(truth=lab == "y")
    r2, r3 = binary_rules("v2"), binary_rules("v3")
    for feat, g in df.groupby("feature"):
        if a.feature and feat not in a.feature:
            continue
        g = g.assign(v2=[r2[feat](t) for t in g.text], v3=[r3[feat](t) for t in g.text])
        p2 = g[g.v2].truth.mean()
        kept = g[g.v3]
        p3 = kept.truth.mean() if len(kept) else float("nan")
        lost = int((g.truth & ~g.v3).sum())
        print(f"{feat}: n={len(g)}  v2 flags {int(g.v2.sum())}, precision {p2:.3f} | v3 flags {len(kept)}, "
              f"precision {p3:.3f}, human-y dropped by v3 {lost}/{int(g.truth.sum())}")
        if a.show:
            for _, r in g[(g.v3 != g.truth)].iterrows():
                print(f"   {r.sample_id} {r.ticker} human={'y' if r.truth else 'n'} v3={r.v3} | {r.note[:150]}")


if __name__ == "__main__":
    main()
