"""Read-only gathering for the standard case pages.
For every Item 1.05 incident except those listed in SKIP:
  - the 8-K / 8-K/A filings (from cyber_8k_events.csv) -> full body text
  - later 10-Q / 10-K reports (from filings_index.csv) -> sentences that talk about the incident
  - Item 1C coding per annual report (governance_features_v2.csv) + word counts
Writes <out>/<TICKER>/{8k_N.txt, followups.txt, meta.json}. Uses the pipeline's cached, rate-limited SEC client.
Nothing in the project's data folders is written."""
import json, os, re, sys, html
import pandas as pd
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]   # item1c-pipeline
ROOT = str(ROOT)
sys.path.insert(0, ROOT)
from src.sec_client import SECClient

OUT = sys.argv[1]
ONLY = sys.argv[2:]
SKIP = {"UNH"}
c = SECClient()
P = lambda *a: os.path.join(ROOT, "data", *a)
ev = pd.read_csv(P("curated", "russell3000", "events.csv"), dtype={"cik": str})
fl = pd.read_csv(P("processed", "russell3000", "cyber_8k_events.csv"), dtype={"cik": str})
idx = pd.read_csv(P("processed", "russell3000", "filings_index.csv"), dtype={"cik": str},
                  usecols=["accessionNumber", "filingDate", "reportDate", "form", "items", "primaryDocument", "cik", "url", "ticker"])
gov = pd.read_csv(P("processed", "russell3000", "governance_features_v2.csv"), dtype={"cik": str})
i1c = pd.read_csv(P("processed", "russell3000", "tenk_item1c_v2.csv"), dtype={"cik": str},
                  usecols=["cik", "accession", "form", "report_date", "filing_date", "url", "status", "words", "text_file",
                           "xbrl_CybersecurityRiskMateriallyAffectedOrReasonablyLikelyToMateriallyAffectRegistrantFlag"])

def text_of(h):
    h = re.sub(r"(?is)<(script|style|ix:header).*?</\1>", " ", h)
    h = re.sub(r"(?i)<br\s*/?>|</p>|</div>|</tr>|</li>|</h\d>", "\n", h)
    t = html.unescape(re.sub(r"<[^>]+>", " ", h)).replace("\xa0", " ")
    t = re.sub(r"[ \t\r\f\v]+", " ", t)
    return re.sub(r"\n\s*\n+", "\n", t).strip()

KW = re.compile(r"cybersecurity incident|cyber incident|cyber-?attack|ransomware|unauthori[sz]ed (third party|access|actor)|threat actor|security incident|data security incident|network incident|cyber event", re.I)
STRONG = re.compile(r"previously (disclosed|reported|announced)|Item 1\.05|on (January|February|March|April|May|June|July|August|September|October|November|December) \d{1,2}, 20\d\d|\$\s?[\d.,]+ (million|billion)|insurance|recover|restor|notif|class action|lawsuit|litigation|expens|costs? (related|associated|of|incurred)", re.I)
GENERIC = re.compile(r"\b(could|may|might|would)\b.{0,80}\b(adversely|materially|harm)", re.I)

def sentences(t):
    t = re.sub(r"\s+", " ", t)
    return re.split(r"(?<=[.;])\s+(?=[A-Z(“\"])", t)

for r in ev.itertuples():
    tk = r.ticker
    if tk in SKIP or (ONLY and tk not in ONLY): continue
    prev = ev[(ev.ticker == tk) & (ev.incident_id < r.incident_id)]
    d = os.path.join(OUT, tk + (f"-{len(prev)+1}" if len(prev) else "")); os.makedirs(d, exist_ok=True)
    meta = {k: (v.item() if hasattr(v, "item") else v) for k, v in r._asdict().items() if k != "Index"}
    # 8-K filings for this incident
    f8 = fl[fl.incident_id == r.incident_id].sort_values("filing_date")
    meta["filings_8k"] = []
    for n, f in enumerate(f8.itertuples(), 1):
        txt = text_of(c.get_text(f.url))
        open(os.path.join(d, f"8k_{n}.txt"), "w", encoding="utf-8").write(f"{f.form} {f.filing_date} items={f.items} {f.url}\n\n{txt}")
        meta["filings_8k"].append({"n": n, "form": f.form, "date": f.filing_date, "items": str(f.items), "url": f.url,
                                   "amend": bool(f.is_amendment), "mat": f.materiality_statement, "accepted": f.acceptance_datetime})
    # later periodic reports, plus the last annual report before the incident
    cik = str(int(r.cik))
    sub = c.get_json(f"https://data.sec.gov/submissions/CIK{int(cik):010d}.json")
    rc = sub["filings"]["recent"]
    rep = pd.DataFrame({k: rc[k] for k in ["accessionNumber", "filingDate", "reportDate", "form", "primaryDocument"]})
    # other 8-Ks (Item 8.01 / 7.01 / 1.05) near the incident that talk about it
    allf = pd.DataFrame({k: rc[k] for k in ["accessionNumber", "filingDate", "form", "items", "primaryDocument"]})
    lo = (pd.Timestamp(r.first_filing_date) - pd.Timedelta(days=60)).strftime("%Y-%m-%d")
    hi = (pd.Timestamp(r.last_filing_date) + pd.Timedelta(days=200)).strftime("%Y-%m-%d")
    known = set(f8.accession)
    near = allf[allf.form.isin(["8-K", "8-K/A"]) & (allf.filingDate >= lo) & (allf.filingDate <= hi)
                & allf["items"].astype(str).str.contains(r"8\.01|7\.01|1\.05") & ~allf.accessionNumber.isin(known)]
    meta["other_8k"] = []
    for x in near.itertuples():
        u = f"https://www.sec.gov/Archives/edgar/data/{cik}/{x.accessionNumber.replace('-', '')}/{x.primaryDocument}"
        try: txt = text_of(c.get_text(u))
        except Exception: continue
        if not KW.search(txt): continue
        k = len(meta["other_8k"]) + 1
        open(os.path.join(d, f"x8k_{k}.txt"), "w", encoding="utf-8").write(f"{x.form} {x.filingDate} items={x.items} {u}\n\n{txt}")
        meta["other_8k"].append({"n": k, "form": x.form, "date": x.filingDate, "items": x.items, "url": u})
    rep = rep[rep.form.isin(["10-Q", "10-K", "10-KT"])].copy()
    rep["url"] = [f"https://www.sec.gov/Archives/edgar/data/{cik}/{a.replace('-', '')}/{p}" for a, p in zip(rep.accessionNumber, rep.primaryDocument)]
    rep = rep.sort_values("filingDate")
    after = rep[rep.filingDate >= r.first_filing_date]
    before = rep[(rep.filingDate < r.first_filing_date) & rep.form.isin(["10-K", "10-KT"])].tail(1)
    meta["periodic"] = []
    out = []
    for p in pd.concat([before, after]).itertuples():
        try:
            txt = text_of(c.get_text(p.url))
        except Exception as e:
            out.append(f"### {p.form} {p.filingDate} {p.url} FETCH FAILED {e}\n"); continue
        hits = []
        for s in sentences(txt):
            if len(s) > 900 or not KW.search(s): continue
            if STRONG.search(s) and not (GENERIC.search(s) and not re.search(r"previously|On \w+ \d", s)):
                hits.append(s.strip())
        seen = set(); hits = [h for h in hits if not (h in seen or seen.add(h))][:25]
        meta["periodic"].append({"form": p.form, "date": p.filingDate, "period": p.reportDate, "url": p.url, "hits": len(hits),
                                 "pre": p.filingDate < r.first_filing_date})
        out.append(f"### {p.form} {p.filingDate} period {p.reportDate} {p.url} ({len(hits)} sentences)\n" + "\n".join("- " + h for h in hits) + "\n")
    open(os.path.join(d, "followups.txt"), "w", encoding="utf-8").write("\n".join(out))
    # Item 1C coding per annual report
    g = gov[gov.cik.astype(str).str.lstrip("0") == cik].sort_values("filing_date")
    w = i1c[i1c.cik.astype(str).str.lstrip("0") == cik]
    meta["item1c"] = []
    for x in g.itertuples():
        ww = w[w.accession == x.accession]
        row = {k: (getattr(x, k).item() if hasattr(getattr(x, k), "item") else getattr(x, k)) for k in g.columns if k not in ("cik",)}
        if len(ww):
            row["url"] = ww.url.iloc[0]; row["text_file"] = ww.text_file.iloc[0]; row["report_date"] = ww.report_date.iloc[0]
            row["xbrl_mat"] = ww.iloc[0, -1] if pd.notna(ww.iloc[0, -1]) else None
        meta["item1c"].append(row)
    json.dump(meta, open(os.path.join(d, "meta.json"), "w", encoding="utf-8"), indent=1, default=str)
    print(tk, len(meta["filings_8k"]), "8-K;", len(meta["periodic"]), "periodic;", sum(p["hits"] for p in meta["periodic"]), "sentences;", len(meta["item1c"]), "1C", flush=True)
print("network calls:", c.n_network)
