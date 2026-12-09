"""Re-run Item 1C extraction on already-downloaded 10-Ks (local cache only, no new downloads).

Usage: python reextract_tenk.py [--scope russell3000] [--workers 8]

Non-destructive: the original tenk_item1c.csv and data/interim/item1c/ are left untouched.
Writes tenk_item1c_v2.csv (same columns; XBRL flags copied from the original),
text files under data/interim/item1c_v2/, and reextract_changes.csv comparing old and new.
"""
import argparse
import time
from multiprocessing import Pool

import pandas as pd

from src import config
from src.sec_client import SECClient
from src.tenk import extract_item1c, html_to_text, parse_cyd_facts, _words

_client = None


def _init():
    global _client
    _client = SECClient()


def _one(args):
    url, form = args
    path = _client._cache_path(url)
    if not path.exists():  # Never download here.
        return None, "not_cached", 0
    html = path.read_bytes().decode("utf-8", errors="replace")
    text, status = extract_item1c(html_to_text(html))
    if status in ("not_found", "too_short", "too_long"):
        blocks = [f["text"] for f in parse_cyd_facts(html) if f["kind"] == "text" and f["text"]]
        if blocks:
            text, status = "\n\n".join(blocks), "from_xbrl_textblocks"
    return text, status, _words(text)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--scope", default="russell3000")
    ap.add_argument("--workers", type=int, default=8)
    a = ap.parse_args()
    p = config.PROCESSED / a.scope
    t = pd.read_csv(p / "tenk_item1c.csv", dtype={"cik": str, "accession": str}, low_memory=False)
    t0 = time.time()
    with Pool(a.workers, initializer=_init) as pool:
        res = pool.map(_one, list(zip(t["url"], t["form"])), chunksize=20)
    print(f"re-extracted {len(t)} filings in {time.time() - t0:.0f}s with {a.workers} workers", flush=True)

    out_dir = config.INTERIM / "item1c_v2"
    out_dir.mkdir(parents=True, exist_ok=True)
    new = t.copy()
    changes = []
    for i, (text, status, words) in enumerate(res):
        r = t.iloc[i]
        if status == "not_cached":
            status, words = r["status"], r["words"]
            f_old = config.INTERIM / r["text_file"] if isinstance(r["text_file"], str) else None
            text = f_old.read_text(encoding="utf-8") if f_old is not None and f_old.exists() else ""
        name = f"{r['cik']}_{r['accession']}.txt"
        (out_dir / name).write_text(text, encoding="utf-8")
        new.loc[new.index[i], ["status", "words", "text_file"]] = [status, words, f"item1c_v2/{name}"]
        if status != r["status"] or words != r["words"]:
            changes.append({"cik": r["cik"], "ticker": r["ticker"], "cohort": r["cohort"], "accession": r["accession"],
                            "old_status": r["status"], "new_status": status,
                            "old_words": r["words"], "new_words": words})
    new.to_csv(p / "tenk_item1c_v2.csv", index=False)
    ch = pd.DataFrame(changes)
    ch.to_csv(p / "reextract_changes.csv", index=False)
    print(f"changed filings: {len(ch)}")
    if len(ch):
        print(pd.crosstab(ch["old_status"], ch["new_status"]))
    print("new status counts:", new["status"].value_counts().to_dict())


if __name__ == "__main__":
    main()
