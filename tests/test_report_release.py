"""Release invariants for the frozen 4 December 2026 sample."""
import json
import re
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
WEB = ROOT / "web"


def load(name):
    return json.loads((WEB / "data" / (name + ".json")).read_bytes())


def test_report_denominators_and_missing_pairs():
    d = load("site")
    live = [c for c in load("companies") if c.get("l") is not None]
    assert len(live) == d["summary"]["latest"] == 2433
    bit = 1 << next(i for i, f in enumerate(d["features"]) if f["key"] == "has_ciso")
    assert sum(bool(c["f"] & bit) for c in live) == 1162
    assert sum(d["lead"][c["l"]] == "CISO" for c in live) == 1046
    assert sum(d["freq"][c["q"]] == "quarterly_or_more" for c in live) == 1080
    assert Counter(c["yoy_gt095"] for c in live) == {None: 64, True: 1208, False: 1161}
    assert sum(c["review"] == "pending_review" for c in live) == load("s5")["pending"] == 876


def test_report_comparisons_and_case_routes():
    d = load("site")
    assert d["panel"]["n"] == 2146
    assert len(d["change"]) == 13 and len(d["panel"]["shares"]) == 15
    assert len({(r["f"], r["c"]) for r in d["gaps"]}) == 72
    assert {r["c"]: r["adj"] for r in d["gaps"] if r["f"] == "has_ciso"} == {"L": 43.4, "M": 30, "R": 12.2}
    events = {r["case_id"]: r for r in d["events"]}
    assert len(events) == 35 and len({r["issuer_cik"] for r in events.values()}) == 34
    assert events["COR"]["event_key"] == events["COR-2"]["event_key"]
    for key, event in events.items():
        assert event["case_link"] == "#case/" + key
        assert load("cases/" + key)["id"] == key


def test_release_embeds_the_same_public_json():
    from scripts.build_pages_site import portable
    html = portable()
    blocks = dict(re.findall(r'<script type="application/json" id="asset-([^"]+)">(.*?)</script>', html, re.S))
    paths = {f.relative_to(WEB).as_posix() for f in (WEB / "data").rglob("*.json")}
    assert paths == set(blocks)
    assert {'data/site.json', 'data/s5.json', 'data/register.json', 'data/companies.json'} <= paths
    for path, payload in blocks.items():
        assert json.loads(payload) == json.loads((WEB / path).read_bytes())
