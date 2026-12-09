"""Merge a case's share-price module (data/cases/price_<T>.json) into web/data/cases/<T>.json.

    python scripts/cases/merge_price.py UNH

Idempotent: re-running replaces the price block, the "price" exhibit text and the
share-price story section. Run it again after rebuilding the case JSON.
"""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def merge(case, mod):
    case.setdefault("src", {}).update(mod["src"])
    case["price"] = mod["price"]
    case.setdefault("ex", {})["price"] = mod["ex"]
    st = dict(mod["story"])
    after = st.pop("after")
    st["ps"] = st.get("ps", []) + st.pop("after_ps", [])
    story = [s for s in case["story"] if s.get("ex") != "price"]
    at = next(i for i, s in enumerate(story) if (s.get("k") or {}).get("en") == after) + 1
    story.insert(at, st)
    case["story"] = story
    have = {s["src"] for s in case.get("sources", [])}
    case["sources"] = case.get("sources", []) + [s for s in mod["sources"] if s["src"] not in have]
    if mod.get("notes"):
        case["notes"] = mod["notes"]
    # every link key used anywhere must exist
    used = set(re.findall(r"data-src='([^']+)'", json.dumps(case, ensure_ascii=False)))
    for n in case["price"]["nodes"]:
        used.update(k for k in (n.get("src"), n.get("src2")) if k)
    missing = used - set(case["src"])
    if missing:
        raise SystemExit(f"unknown src keys: {sorted(missing)}")
    return case


def main(tk):
    mod = json.loads((ROOT / "data" / "cases" / f"price_{tk}.json").read_text(encoding="utf-8"))
    path = ROOT / "web" / "data" / "cases" / f"{tk}.json"
    case = merge(json.loads(path.read_text(encoding="utf-8")), mod)
    path.write_text(json.dumps(case, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    print(f"{tk}: {len(case['price']['nodes'])} nodes, {len(case['story'])} story sections, {len(case['sources'])} sources")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "UNH")
