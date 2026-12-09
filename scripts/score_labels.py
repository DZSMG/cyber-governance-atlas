"""Score the rule coder against the manual labels. Writes only data/labels/label_scores.csv.

Usage: python scripts/score_labels.py [--pack data/labels/label_pack_150.xlsx] [--quick data/labels/vendor_risk_quick20.xlsx]
       [--split all|dev|test]  (dev/test use data/labels/split_v4.csv; quick20 is only scored with all)
       (a .csv path works too; by default the .xlsx is read when it exists, else the .csv)

Binary features: human_label says whether the text really has the feature (y / n). Rows left empty or marked
"unclear" are skipped. Per feature: TP / FP / FN / TN, precision, recall, F1, plus the same rates weighted by
sample_weight (stratum population / stratum sample), since strata were sampled in equal numbers.
lead_role / reports_to: human_label says whether the rule's category is right; scored as accuracy.
vendor_risk_quick20: every row is a rule positive, so only precision is reported.
"""
import argparse
import re
import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from src.xlsx_lite import read_xlsx  # noqa: E402

LABELS = ROOT / "data" / "labels"
CATEGORICAL = ("lead_role", "reports_to")
COLS = ["source", "feature", "priority", "n_labeled", "n_unclear", "n_unlabeled", "tp", "fp", "fn", "tn",
        "precision", "recall", "f1", "precision_w", "recall_w", "f1_w", "accuracy", "accuracy_w"]


def load(path, sheet):
    path = Path(path)
    if path.suffix == ".xlsx":
        rows = read_xlsx(path, sheet)
        rows = [r for r in rows if any(str(x).strip() for x in r)]
        head = rows[0]
        return pd.DataFrame([r + [""] * (len(head) - len(r)) for r in rows[1:]], columns=head)
    return pd.read_csv(path, dtype=str, encoding="utf-8-sig").fillna("")


def _label(s):
    return s.astype(str).str.strip().str.lower()


def _rule(s):
    return s.astype(str).str.strip().str.lower().isin(["true", "1", "yes", "y"])


def _prf(tp, fp, fn):
    p = tp / (tp + fp) if tp + fp else float("nan")
    r = tp / (tp + fn) if tp + fn else float("nan")
    f = 2 * p * r / (p + r) if p == p and r == r and p + r else float("nan")
    return p, r, f


def score(df, source="label_pack_150"):
    df = df.copy()
    df["lab"] = _label(df["human_label"])
    w = pd.to_numeric(df.get("sample_weight", pd.Series(1.0, index=df.index)), errors="coerce").fillna(1.0)
    df["w"] = w
    out = []
    for feat, g in df.groupby("feature", sort=False):
        known = g[g.lab.isin(["y", "n"])]
        row = {"source": source, "feature": feat, "priority": g["priority"].iloc[0] if "priority" in g else "",
               "n_labeled": len(known), "n_unclear": int(g.lab.eq("unclear").sum()),
               "n_unlabeled": int((~g.lab.isin(["y", "n", "unclear"])).sum())}
        if feat in CATEGORICAL:
            ok = known.lab.eq("y")
            row["accuracy"] = ok.mean() if len(known) else float("nan")
            row["accuracy_w"] = (known.w * ok).sum() / known.w.sum() if len(known) else float("nan")
        else:
            rule, truth = _rule(known["rule_value"]), known.lab.eq("y")
            cells = {"tp": rule & truth, "fp": rule & ~truth, "fn": ~rule & truth, "tn": ~rule & ~truth}
            row.update({k: int(v.sum()) for k, v in cells.items()})
            row["precision"], row["recall"], row["f1"] = _prf(row["tp"], row["fp"], row["fn"])
            wt = {k: float(known.w[v].sum()) for k, v in cells.items()}
            row["precision_w"], row["recall_w"], row["f1_w"] = _prf(wt["tp"], wt["fp"], wt["fn"])
            row["accuracy"] = (row["tp"] + row["tn"]) / len(known) if len(known) else float("nan")
        out.append(row)
    return pd.DataFrame(out, columns=COLS)


def score_quick(df, feature="vendor_risk_program"):
    lab = _label(df["human_label"])
    known = lab[lab.isin(["y", "n"])]
    tp, fp = int(known.eq("y").sum()), int(known.eq("n").sum())
    row = {"source": "vendor_risk_quick20", "feature": feature, "priority": "A", "n_labeled": len(known),
           "n_unclear": int(lab.eq("unclear").sum()), "n_unlabeled": int((~lab.isin(["y", "n", "unclear"])).sum()),
           "tp": tp, "fp": fp, "precision": tp / (tp + fp) if tp + fp else float("nan")}
    return pd.DataFrame([row], columns=COLS)


def _default(name):
    """Prefer the highest-numbered workbook (name_v3.xlsx > name_v2.xlsx > name.xlsx), then the CSV."""
    def ver(p):
        m = re.search(r"_v(\d+)$", p.stem)
        return int(m.group(1)) if m else 1
    books = [p for p in LABELS.glob(f"{name}*.xlsx") if re.fullmatch(rf"{re.escape(name)}(?:_v\d+)?", p.stem)]
    return max(books, key=ver) if books else LABELS / f"{name}.csv"


def filter_split(df, split_file, part):
    """Keep the rows whose filing is in `part` (dev / test) of the split file."""
    s = pd.read_csv(split_file, dtype=str, encoding="utf-8-sig")
    keep = set(s.loc[s["split"] == part, "filing_id"])
    if not keep:
        raise SystemExit(f"no filings marked '{part}' in {split_file}")
    return df[df["filing_id"].isin(keep)]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--pack", type=Path, default=None)
    ap.add_argument("--quick", type=Path, default=None)
    ap.add_argument("--out", type=Path, default=LABELS / "label_scores.csv")
    ap.add_argument("--split", choices=["all", "dev", "test"], default="all",
                    help="score only the dev or the held-out test filings (see scripts/split_labels.py)")
    ap.add_argument("--split-file", type=Path, default=LABELS / "split_v4.csv")
    a = ap.parse_args()
    pack, quick = a.pack or _default("label_pack_150"), a.quick or _default("vendor_risk_quick20")
    parts = []
    if pack.exists():
        lab = load(pack, "labels")
        src = "label_pack_150"
        if a.split != "all":
            lab = filter_split(lab, a.split_file, a.split)
            src = f"label_pack_150_{a.split}"
        parts.append(score(lab, src))
    if quick.exists() and a.split == "all":  # quick20 is a separate sample, outside the dev/test split
        parts.append(score_quick(load(quick, "quick20")))
    res = pd.concat(parts, ignore_index=True) if parts else pd.DataFrame(columns=COLS)
    num = res.columns[res.columns.get_loc("precision"):]
    res[num] = res[num].apply(pd.to_numeric).round(3)
    res.to_csv(a.out, index=False, encoding="utf-8-sig")
    sys.stdout.reconfigure(encoding="utf-8")
    labeled = int(res.n_labeled.sum()) if len(res) else 0
    print(f"labeled rows: {labeled}; written to {a.out}")
    with pd.option_context("display.width", 200):
        print(res[res.n_labeled > 0].to_string(index=False) if labeled else "(no labels yet)")


if __name__ == "__main__":
    main()
