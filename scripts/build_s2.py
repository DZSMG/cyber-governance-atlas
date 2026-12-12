"""Build isolated S2 copies. Only creates a new sibling workspace, never writes to v3."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import shutil
import subprocess
import sys

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from src import curate, s2
from src.s2 import require

CUR = Path("data/curated/russell3000_v3")
DEPTH = ("scripts/depth_step1.py", "scripts/depth_step2.py", "scripts/depth_step3_baseline.py")


def fresh(name):
    require(re.fullmatch(r"s2_[a-z0-9_]{1,32}", name), "use a fresh s2_ name")
    out = ROOT.parent / "interim_v24" / name
    require(out.resolve() == out, "redirected workspace")
    out.mkdir(parents=True, exist_ok=False)
    return out


def dump(df, file):
    df.to_csv(file, index=False, encoding="utf-8-sig", mode="x", lineterminator="\n")


def read(name):
    return pd.read_csv(ROOT / CUR / name, dtype={"cik": str}, low_memory=False)


def adapt(out, name, edits):
    """Version-guarded edits to an isolated copy. Never change the dirty checkout."""
    src = (ROOT / name).read_text(encoding="utf-8-sig")
    for old, new in edits:
        require(src.count(old) == 1, f"{name} changed: {old}")
        src = src.replace(old, new)
    compile(src, name, "exec")
    (out / name).write_text(src, encoding="utf-8")


def stage(out, mode):
    for folder in ("src", "scripts", "data/labels", "data/processed/russell3000",
                   "data/cases", CUR, "data/output/russell3000", "web/data"):
        (out / folder).mkdir(parents=True, exist_ok=False)
    for name in [
        "src/__init__.py", "src/config.py", "src/analysis.py", "src/universe.py",
        "src/features.py", "src/features_v3.py", "src/s2.py", "src/overrides.py",
        "src/depth_web.py", "src/xlsx_lite.py", "scripts/score_labels.py",
        "data/labels/label_pack_150_v4.xlsx", "data/labels/label_pack_150_filings.csv",
        "data/labels/feature_tiers_v3_rev1.csv", "data/labels/label_scores_test_v3.csv",
        "data/cases/flags_manual_v3.csv", "data/processed/russell3000/governance_features_v3.csv"
    ]:
        shutil.copyfile(ROOT / name, out / name)
    selector = f'from .s2 import select_sample\n\ndef cross_section(d):\n    return select_sample(d, "{mode}")\n\n'
    adapt(out, "src/curate.py", [
        ("MIN_WORDS = 150", selector + "MIN_WORDS = 150"),
        ('lat = d[d["is_latest"]].set_index("cik")',
         'lat = cross_section(d).set_index("cik")\n    c["latest_cohort"] = c.cik.map(lat.cohort)'),
        ('base = d[d["text_usable"]]', 'base = d[d.text_usable & d.cohort.isin(["Y2","Y3"])]'),
    ])
    for i, filename in enumerate(DEPTH):
        old = ('disc[disc.is_latest & disc.text_usable]' if i < 2 else
               'disc[disc.is_latest.astype(str).eq("True") & disc.text_usable.astype(str).eq("True")]')
        edits = [('CUR = ROOT /', 'sys.path.insert(0, str(ROOT))\nfrom src.curate import cross_section\nCUR = ROOT /'),
                 (old, 'cross_section(disc)')]
        if i == 2:
            edits += [('round(r.xbrl_true_share * r.n)', 'int(r.k)'),
                      ('pd.read_csv(CUR / "disclosures.csv", low_memory=False)',
                       'pd.read_csv(CUR / "disclosures.csv", low_memory=False, dtype={"cik":str})')]
        adapt(out, filename, edits)
    adapt(out, "build_web_data.py", [
        ('from src import config, depth_web, overrides', 'from src import config, depth_web\nfrom src.curate import cross_section'),
        ('e = overrides.apply_events(pd.read_csv(cur / "events.csv", dtype={"cik": str}))\n    e.to_csv(cur / "events_v2.csv", index=False)',
         'e = pd.read_csv(cur / "events_v2.csv", dtype={"cik": str, "issuer_cik": str})'),
        ('u = d[d["text_usable"]].sort_values("cohort")\n    latest = u.groupby("cik").tail(1)',
         'latest = cross_section(d)'),
        ('rec = {"t": r.ticker', 'rec = {"cik": r.cik, "t": r.ticker'),
        ('rec.update({"y": L["cohort"]', '''rec.update({"report_date": L.report_date, "filing_date": L.filing_date,
                        "accession": L.accession, "fallback": not bool(L.is_latest),
                        "review": L.review, "board_briefing": bool(L.board_reporting_mentioned),
                        "yoy_gt095": None if pd.isna(L.yoy_gt095) else bool(L.yoy_gt095),
                        "yoy_ge099": None if pd.isna(L.yoy_ge099) else bool(L.yoy_ge099),
                        "y": L["cohort"]'''),
        ('"yy": num(L["yoy_similarity"], 3)', '"yy": num(L["yoy_similarity"], 4)'),
        ('(bp[bp.cohort == y]["yoy_similarity"] > 0.95).mean()', 'bp[bp.cohort == y]["yoy_gt095"].dropna().mean()'),
        ('"n": int(row.n)} for row in xc.itertuples()]',
         '"n": int(row.n), "k": int(row.k), "window": row.window, "issuers": int(row.issuers)} for row in xc.itertuples()]'),
        ('ev = [{"t": r.ticker', '''ev = [{"record_id": r.record_id, "issuer_cik": r.issuer_cik, "case_id": r.case_id,
           "case_link": r.case_link, "filing_url": r.filing_url, "event_key": r.event_key,
           "link_status": r.link_status, "related_record_id": None if pd.isna(r.related_record_id) else r.related_record_id,
           "t": r.ticker'''),
        ('site = {', 'site = {"sample": "'+mode+'", "candidate": "S2", "provisional": True,'),
        ('site["rules"] = rule_meta()', 'site["rules"] = rule_meta()\n        site["rules"]["scope"] = "frozen v3 only, excludes accession overrides"'),
        ('rec.update({"report_date"', 'assert L.reports_to in REPORTS and L.lead_role in LEAD\n            rec.update({"report_date"'),
    ])


def events():
    e = read("events_v2.csv")
    cases = {}
    for f in (ROOT / "web/data/cases").glob("*.json"):
        c = json.loads(f.read_bytes())
        key = (c["cik"], c["filed"])
        require(key not in cases and c["id"] == f.stem, f.name)
        cases[key] = c
    require(len(e) == len(cases) == 35 and e.incident_id.is_unique, "event count")
    ext = [s2.link_event(r, cases.pop((r.cik, r.first_filing_date))) for r in e.itertuples()]
    return pd.concat([e, pd.DataFrame(ext)], axis=1)


def site_check(out, section, tags, ev):
    web = out / "web/data"
    site = json.loads((web / "site.json").read_bytes())
    companies = json.loads((web / "companies.json").read_bytes())
    rows = {r["cik"]: r for r in companies if "l" in r}
    require(len(rows) == len(section) == site["summary"]["latest"], "company count")
    keys = [r["key"] for r in site["features"]]
    for r in section.itertuples():
        c = rows[r.cik]
        for k in ("accession", "report_date", "filing_date", "url", "review"):
            require(c[k] == getattr(r, k), r.ticker+" "+k)
        require(site["lead"][c["l"]] == r.lead_role and site["reports"][c["r"]] == r.reports_to,
                r.ticker+" category")
        for key in ("reports_to_disclosed", "has_ciso"):
            require(bool(c["f"] & (1 << keys.index(key))) == bool(getattr(r, key)), r.ticker+" "+key)
        require((site["reports"][c["r"]] != "Unspecified") == bool(r.reports_to_disclosed), r.ticker)
        require(c["board_briefing"] == r.board_reporting_mentioned and
                site["freq"][c["q"]] == r.board_reporting_freq, r.ticker+" board")
        for k in ("yoy_gt095", "yoy_ge099"):
            v = getattr(r, k)
            require(c[k] is (None if pd.isna(v) else bool(v)), r.ticker+" "+k)
    require([(x["k"], x["n"]) for x in site["xbrl"]] == list(zip(tags.k, tags.n)), "XBRL")
    require({(x["record_id"], x["case_link"], x["issuer_cik"]) for x in site["events"]} ==
            set(zip(ev.record_id, ev.case_link, ev.issuer_cik)), "case links")


def run_build(out):
    for mode in ("main", "strict"):
        stage(out / mode, mode)
    ev = events()
    dump(ev, out / "events.csv")
    d = read("disclosures.csv")
    require(d.cik.str.fullmatch(r"\d{10}").all() and d.accession.is_unique, "keys")
    require((pd.to_datetime(d.report_date) <= pd.to_datetime(d.filing_date)).all(), "date order")
    baseline = curate.maturity_scores(d)
    require(baseline.equals(d[baseline.columns]), "score definition changed")
    d, evidence, edges, changes = s2.enrich(d, ROOT / "data/interim/item1c_v2")
    scores = curate.maturity_scores(d)
    d[scores.columns] = scores
    dump(evidence, out / "evidence.csv")
    dump(edges, out / "edges.csv")
    dump(changes, out / "overrides.csv")
    dump(evidence[evidence.review.str.startswith("pending")], out / "review_queue.csv")
    main = s2.select_sample(d, "main")
    dump(s2.skip_log(d, main), out / "exceptions.csv")
    dump(d[~d.text_usable][s2.KEYS+["status","words","extraction_suspect","disclosure_minimal"]],
         out / "excluded_filings.csv")
    tags = s2.tag_table(d, curate.XBRL_TEXT_MAP, ["Y2", "Y3"])
    all_tags = s2.tag_table(d, curate.XBRL_TEXT_MAP, ["Y1", "Y2", "Y3"])
    dump(tags, out / "tags_y2_y3.csv")
    dump(all_tags, out / "tags_all.csv")
    summary = {"filings": len(d), "usable": int(d.text_usable.sum()), "review": d.review.value_counts().to_dict(),
               "overrides": len(changes), "edges": len(edges), "records": len(ev), "issuers": ev.cik.nunique()}
    for mode in ("main", "strict"):
        folder = out / mode
        target = folder / CUR
        section = s2.select_sample(d, mode)
        lat = section.set_index("cik")
        companies = read("companies.csv")
        companies["latest_recorded_cohort"] = companies.latest_cohort
        for col in ("cohort", "maturity_score", "disclosure_type", "lead_role", "reports_to",
                    "board_reporting_freq", "report_date", "filing_date", "accession"):
            companies["latest_"+col] = companies.cik.map(lat[col])
        dump(section, out / (mode+".csv"))
        for name, df in [("companies",companies), ("disclosures",d), ("events_v2",ev),
                         ("xbrl_text_consistency",tags)]:
            dump(df, target / (name+".csv"))
        subprocess.run([sys.executable, "-B", "-X", "utf8", "build_web_data.py"], cwd=folder,
                       check=True, stdout=subprocess.DEVNULL)
        site_check(folder, section, tags, ev)
        summary[mode] = dict(n=len(section), mention=int(section.has_ciso.sum()),
                             ciso=int(section.lead_role.eq("CISO").sum()),
                             superior=int(section.reports_to_disclosed.sum()),
                             yoy_valid=int(section.yoy_gt095.count()), yoy_gt095=int(section.yoy_gt095.sum()),
                             yoy_ge099=int(section.yoy_ge099.sum()),
                             pending=int(section.review.str.startswith("pending").sum()))
    (out / "summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    manifest = [{"path": f.relative_to(out).as_posix(), "sha256": hashlib.sha256(f.read_bytes()).hexdigest()}
                for f in sorted(out.rglob("*")) if f.is_file()]
    dump(pd.DataFrame(manifest), out / "manifest.csv")
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("name", help="New workspace name, e.g. s2_r01")
    run_build(fresh(parser.parse_args().name))
