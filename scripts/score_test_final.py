"""One-time scoring of the frozen v3 rules on the held-out test filings, and feature tiers.

Run once, after the rules are frozen. Refuses to run again if the output already exists (use --force only
to regenerate the same numbers after a crash; never after changing rules). Writes:
  data/labels/label_scores_test_v3.csv   per-feature dev/test scores for v2 and v3
  data/labels/feature_tiers_v3.csv       feature, metric, dev, test, tier, basis, note

Tier (guide): score >= 0.85 -> conclusions ("结论"), 0.70-0.85 -> caution ("谨慎"), < 0.70 -> remove ("移除").
Binary features use test F1; lead_role / reports_to use test accuracy. Features with fewer than 10 human-y
filings in the test half use the targeted rare-feature sample precision when one exists, else they are
marked as too few examples and capped at caution.
"""
import argparse
import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT)); sys.path.insert(0, str(ROOT / "scripts"))
import eval_rare_sample as rare  # noqa: E402
import eval_roles_dev as roles  # noqa: E402
import eval_rules_dev as rules  # noqa: E402
from score_labels import LABELS, _prf  # noqa: E402
from src.features_v3 import binary_rules  # noqa: E402

MIN_POS = 10


def tier(x):
    if x != x:
        return "无法评估"
    return "结论" if x >= 0.85 else ("谨慎" if x >= 0.70 else "移除")


def weighted(known, v):
    rows = {}
    for feat, g in known.groupby("feature"):
        w = pd.to_numeric(g.sample_weight)
        tp = float(w[g[v] & g.truth].sum()); fp = float(w[g[v] & ~g.truth].sum()); fn = float(w[~g[v] & g.truth].sum())
        rows[feat] = _prf(tp, fp, fn)[2]
    return pd.Series(rows)


def binary_scores(part):
    res, known = rules.evaluate(rules.dev_frame(part))
    f1w = {v: weighted(known, v) for v in ("v2", "v3")}
    pos = known[known.truth].groupby("feature").size()
    res["f1_w"] = [f1w[r.rules].get(r.feature) for r in res.itertuples()]
    res["n_pos"] = res.feature.map(pos).fillna(0).astype(int)
    return res.assign(part=part)


def role_scores(part):
    df = roles.frame(part)
    rows = []
    for feat, g in df.groupby("feature"):
        for v in ("v2", "v3"):
            ok = g[v] == g.truth
            rows.append({"feature": feat, "rules": v, "n": len(g), "accuracy": ok.mean(),
                         "accuracy_w": (g.w * ok).sum() / g.w.sum(), "part": part})
    return pd.DataFrame(rows)


def rare_precision():
    df = rare.load_sample()
    df = df[~df.in_test & (df.text != "")]
    lab = df.human_label.str.strip().str.lower()
    df = df[lab.isin(["y", "n"])].assign(truth=lab == "y")
    r3 = binary_rules("v3")
    out = {}
    for feat, g in df.groupby("feature"):
        flag = pd.Series([r3[feat](t) for t in g.text], index=g.index)
        kept = g[flag]
        out[feat] = {"precision": kept.truth.mean() if len(kept) else float("nan"), "n_flagged": len(kept),
                     "lost": int((g.truth & ~flag).sum()), "n_true": int(g.truth.sum())}
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--force", action="store_true")
    a = ap.parse_args()
    sys.stdout.reconfigure(encoding="utf-8")
    out_scores, out_tiers = LABELS / "label_scores_test_v3.csv", LABELS / "feature_tiers_v3.csv"
    if out_scores.exists() and not a.force:
        raise SystemExit(f"{out_scores.name} exists: the test set has already been scored once.")
    b = pd.concat([binary_scores("dev"), binary_scores("test")], ignore_index=True)
    r = pd.concat([role_scores("dev"), role_scores("test")], ignore_index=True)
    pd.concat([b, r], ignore_index=True).round(3).to_csv(out_scores, index=False, encoding="utf-8-sig")
    rp = rare_precision()
    base = pd.read_csv(LABELS / "label_scores_v4_test_baseline.csv", encoding="utf-8-sig").set_index("feature")

    def get(df, feat, part, v, col):
        x = df[(df.feature == feat) & (df.part == part) & (df.rules == v)][col]
        return float(x.iloc[0]) if len(x) else float("nan")

    rows = []
    pri = rules.dev_frame("dev").drop_duplicates("feature").set_index("feature").priority
    for feat in sorted(b.feature.unique()):
        dev, test = get(b, feat, "dev", "v3", "f1"), get(b, feat, "test", "v3", "f1")
        npos = int(get(b, feat, "test", "v3", "n_pos"))
        row = {"feature": feat, "priority": pri.get(feat, ""), "metric": "F1", "dev_v2": get(b, feat, "dev", "v2", "f1"),
               "dev": dev, "test_v2": float(base.loc[feat, "f1"]) if feat in base.index else float("nan"), "test": test,
               "test_w": get(b, feat, "test", "v3", "f1_w"), "test_pos": npos, "drop_gt_005": dev - test > 0.05}
        note = ""
        if npos < MIN_POS:
            if feat in rp:
                p = rp[feat]
                row.update(metric="补样 precision", basis_value=p["precision"], tier=tier(p["precision"]),
                           basis=f"测试集正例 {npos} 条 < {MIN_POS}，改用定向补样 precision "
                                 f"{p['precision']:.3f}（v3 命中 {p['n_flagged']} 条；人工 y 丢失 {p['lost']}/{p['n_true']}）")
            else:
                t = tier(test)
                row.update(basis_value=test, tier="谨慎" if t == "结论" else t,
                           basis=f"测试集正例 {npos} 条 < {MIN_POS}，无定向补样；按测试 F1 定档，最高只给谨慎")
        else:
            row.update(basis_value=test, tier=tier(test), basis=f"测试集 F1（正例 {npos} 条）")
        if row["drop_gt_005"]:
            note = f"开发→测试下降 {dev - test:.3f}"
        row["note"] = note
        rows.append(row)
    for feat in ("lead_role", "reports_to"):
        dev, test = get(r, feat, "dev", "v3", "accuracy"), get(r, feat, "test", "v3", "accuracy")
        rows.append({"feature": feat, "priority": "A", "metric": "accuracy", "dev_v2": get(r, feat, "dev", "v2", "accuracy"),
                     "dev": dev, "test_v2": get(r, feat, "test", "v2", "accuracy"), "test": test,
                     "test_w": get(r, feat, "test", "v3", "accuracy_w"), "test_pos": int(get(r, feat, "test", "v3", "n")),
                     "drop_gt_005": dev - test > 0.05, "basis_value": test, "tier": tier(test),
                     "basis": "测试集准确率", "note": f"开发→测试下降 {dev - test:.3f}" if dev - test > 0.05 else ""})
    t = pd.DataFrame(rows)
    t.round(3).to_csv(out_tiers, index=False, encoding="utf-8-sig")
    with pd.option_context("display.width", 250, "display.max_colwidth", 90):
        print(t.drop(columns=["basis"]).round(3).to_string(index=False))
        print()
        print(t[["feature", "tier", "basis"]].to_string(index=False))


if __name__ == "__main__":
    main()
