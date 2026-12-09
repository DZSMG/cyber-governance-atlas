"""Share-price module: content file is well formed, the merge is idempotent, prices index is valid."""
import copy
import json
import re
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts" / "cases"))
import merge_price  # noqa: E402

KINDS = {"sec", "earn", "ev", "conf"}


def load(p):
    return json.loads(Path(p).read_text(encoding="utf-8"))


def test_unh_price_nodes_are_sourced_dated_and_bilingual():
    case = load(ROOT / "web" / "data" / "cases" / "UNH.json")
    pr = case["price"]
    assert pr["win"][0] < case["filed"] < pr["win"][1]
    ds = [n["d"] for n in pr["nodes"]]
    assert ds == sorted(ds)
    for n in pr["nodes"]:
        assert n["kind"] in KINDS
        assert pr["win"][0] <= n["d"] <= pr["win"][1]
        assert case["src"][n["src"]].startswith("https://")
        if n.get("src2"):
            assert case["src"][n["src2"]].startswith("https://")
        for k in ("label", "note"):
            assert n[k]["en"] and n[k]["zh"]
    # concurrent news is always labelled as unrelated to the incident
    for n in pr["nodes"]:
        if n["kind"] == "conf":
            assert "not part of the incident" in n["note"]["en"] and "无关" in n["note"]["zh"]
    assert [s for s in case["story"] if s.get("ex") == "price"][0]["nodes"] is True


def test_merge_is_idempotent():
    case = load(ROOT / "web" / "data" / "cases" / "UNH.json")
    mod = load(ROOT / "data" / "cases" / "price_UNH.json")
    once = merge_price.merge(copy.deepcopy(case), mod)
    twice = merge_price.merge(copy.deepcopy(once), mod)
    assert once == twice == case


def test_prices_index_lists_only_existing_rebased_files():
    d = ROOT / "web" / "data" / "prices"
    ix = load(d / "index.json")
    for cid in ix.get("cases") or []:
        f = load(d / f"{cid}.json")
        assert f["source"] and f["base"] and f["series"]
        for sym, rows in f["series"].items():
            vals = dict(map(tuple, rows))
            assert vals[f["base"]] == 100.0, sym          # page gets index values, not raw prices
            assert f["win"][0] == rows[0][0] and f["win"][1] == rows[-1][0]


BATCH1 = ["CNDT", "T", "VFC", "FAF", "MSFT", "SSB"]
# percentages quoted from the linked press reports or filings rather than computed from prices
QUOTED = {"CNDT": {9.5}, "T": {7.0, 4.0}, "VFC": {7.0}, "FAF": {2.8, 15.0, 4.48}, "MSFT": set(), "SSB": {3.3}}


@pytest.mark.parametrize("cid", BATCH1)
def test_batch1_modules_are_sourced_and_merged(cid):
    case = load(ROOT / "web" / "data" / "cases" / f"{cid}.json")
    mod = load(ROOT / "data" / "cases" / f"price_{cid}.json")
    px = load(ROOT / "web" / "data" / "prices" / f"{cid}.json")
    pr = case["price"]
    assert pr["base"] == px["base"] == case["filed"] and pr["win"] == px["win"]
    ds = [n["d"] for n in pr["nodes"]]
    assert ds == sorted(ds)
    for n in pr["nodes"]:
        assert n["kind"] in KINDS and pr["win"][0] <= n["d"] <= pr["win"][1]
        assert case["src"][n["src"]].startswith("https://")
        if n.get("src2"):
            assert case["src"][n["src2"]].startswith("https://")
        for k in ("label", "note"):
            assert n[k]["en"] and n[k]["zh"]
        if n["kind"] == "conf":
            assert "not part of the incident" in n["note"]["en"] and "无关" in n["note"]["zh"]
    assert merge_price.merge(copy.deepcopy(case), mod) == case          # merged and idempotent


@pytest.mark.parametrize("cid", BATCH1)
def test_batch1_percentages_are_computed_or_quoted(cid):
    stats = load(ROOT / "data" / "cases" / f"price_stats_{cid}.json")["rows"]
    vals = {abs(v) for r in stats for k, v in r.items() if isinstance(v, (int, float))}
    mod = load(ROOT / "data" / "cases" / f"price_{cid}.json")
    texts = [p[l] for p in mod["story"]["ps"] for l in ("en", "zh")]
    texts += [n["note"][l] for n in mod["price"]["nodes"] for l in ("en", "zh")]
    for t in texts:
        for m in re.findall(r"(\d+(?:\.\d+)?)%", t):
            x = float(m)            # stats are rounded to 0.01; text to 0.1, so allow half a step
            assert x in QUOTED[cid] or any(abs(x - v) <= 0.051 for v in vals), (cid, m, t[:80])


def test_unh_text_uses_the_computed_moves():
    stats = {r["label"]: r for r in load(ROOT / "data" / "cases" / "price_stats_UNH.json")["rows"]}
    case = json.dumps(load(ROOT / "web" / "data" / "cases" / "UNH.json"), ensure_ascii=False)
    q1 = stats["Q1 results day (16 Apr)"]["UNH"]
    cms = stats["Day after CMS final rates (2 Apr)"]["UNH"]
    cum = stats["Cumulative: close 20 Feb -> close 15 Apr"]["UNH"]
    assert f"+{q1:.1f}%" in case and f"{abs(cms):.1f}%" in case and f"{abs(cum):.1f}%" in case
