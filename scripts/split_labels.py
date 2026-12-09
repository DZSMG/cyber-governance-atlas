"""Split the 150 labelled filings into a development set (rules may be revised against it) and a
held-out test set (scored once, at the end).

Stratified by the sampling stratum (size bucket x cohort, 9 strata): each stratum gives a third of
its filings to test, rounded by largest remainder (ties broken by the seeded RNG) so the test set is
exactly n_test. Inside a stratum the filings are ordered by sector (random order within a sector)
and the test filings are taken at evenly spaced positions from a random start, so each sector is
split close to 2:1 as well. That draw is repeated for 500 sub-seeds drawn from the seed and the one
whose sectors are closest to the overall 2:1 ratio is kept. Deterministic for a given seed.

Reads the label pack and the filings list; writes only data/labels/split_v4.csv.

    python scripts/split_labels.py [--pack PATH] [--n-test 50] [--seed 20261208]
"""
import argparse
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from score_labels import CATEGORICAL as BINARY_EXCLUDE, LABELS, _default, _label, load, score  # noqa: E402

SEED = 20261208


def split(filings, n_test=50, seed=SEED):
    """filings: one row per filing with filing_id, stratum, gics_sector. Returns filing_id, stratum, split."""
    f = filings.drop_duplicates("filing_id").sort_values("filing_id").reset_index(drop=True)
    rng = np.random.default_rng(seed)
    sizes = f.groupby("stratum").size().sort_index()
    quota = sizes * n_test / len(f)
    k = np.floor(quota).astype(int)
    tie = {s: rng.random() for s in sizes.index}
    for s in sorted(sizes.index, key=lambda s: (-(quota[s] - k[s]), tie[s]))[: n_test - int(k.sum())]:
        k[s] += 1
    test = set()
    for s, g in f.groupby("stratum", sort=True):
        g = g.assign(r=rng.random(len(g))).sort_values(["gics_sector", "r"])
        step = len(g) / k[s]
        pos = (rng.random() * step + step * np.arange(k[s])).astype(int)
        test |= set(g.filing_id.iloc[pos])
    return f.assign(split=np.where(f.filing_id.isin(test), "test", "dev"))[["filing_id", "stratum", "split"]]


def sector_gap(s, filings):
    """Sum over sectors of |test count - sector size * test share|; 0 = every sector split exactly."""
    t = s.merge(filings[["filing_id", "gics_sector"]], on="filing_id")
    share = (t.split == "test").mean()
    g = t.groupby("gics_sector").split.agg(n="size", test=lambda x: (x == "test").sum())
    return float((g.test - g.n * share).abs().sum())


def best_split(filings, n_test=50, seed=SEED, tries=500):
    """Stratified split (see split()) for `tries` sub-seeds drawn from `seed`; keep the one whose sectors
    are closest to the overall dev/test ratio. Deterministic for a given seed and tries."""
    subs = np.random.default_rng(seed).integers(0, 2**31, size=tries)
    cands = ((sector_gap(c := split(filings, n_test, int(x)), filings), i, c) for i, x in enumerate(subs))
    return min(cands, key=lambda t: (t[0], t[1]))[2]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--pack", type=Path, default=None)
    ap.add_argument("--n-test", type=int, default=50)
    ap.add_argument("--seed", type=int, default=SEED)
    ap.add_argument("--out", type=Path, default=LABELS / "split_v4.csv")
    a = ap.parse_args()
    sys.stdout.reconfigure(encoding="utf-8")
    pack = a.pack or _default("label_pack_150")
    lab = load(pack, "labels")
    filings = lab[["filing_id", "ticker", "gics_sector"]].drop_duplicates("filing_id")
    strata = pd.read_csv(LABELS / "label_pack_150_filings.csv", usecols=["filing_id", "stratum"])
    filings = filings.merge(strata, on="filing_id")
    s = best_split(filings, a.n_test, a.seed)
    print(f"sector gap {sector_gap(s, filings):.2f} (single-draw split: {sector_gap(split(filings, a.n_test, a.seed), filings):.2f})")
    s = s.merge(filings[["filing_id", "ticker", "gics_sector"]], on="filing_id")
    s[["filing_id", "ticker", "stratum", "split"]].to_csv(a.out, index=False, encoding="utf-8-sig")
    print(f"pack {pack.name}, seed {a.seed} -> {a.out}\n")
    print(pd.crosstab(s.stratum, s.split, margins=True).to_string(), "\n")
    print(pd.crosstab(s.gics_sector, s.split, margins=True).to_string(), "\n")
    lab = lab.merge(s[["filing_id", "split"]], on="filing_id")
    b = lab[~lab.feature.isin(BINARY_EXCLUDE)]
    y = b[_label(b.human_label) == "y"]
    pos = pd.crosstab(y.feature, y.split)
    pri = b.drop_duplicates("feature").set_index("feature").priority
    pos["priority"] = pri.reindex(pos.index)
    pos["test<10"] = np.where(pos.get("test", 0) < 10, "LOW", "")
    print("human y per feature:\n", pos.sort_values(["priority", "test"]).to_string(), "\n")
    rows = []
    for part in ["dev", "test"]:
        r = score(lab[lab.split == part])
        rows.append(r.assign(split=part))
    base = pd.concat(rows).pivot_table(index="feature", columns="split", values=["f1", "accuracy"], aggfunc="first")
    print("baseline (current rules):\n", base.round(3).to_string())


if __name__ == "__main__":
    main()
