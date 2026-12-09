"""Build the share-price series for the case pages (local build step only).

    python scripts/fetch_prices.py                  # every case, Tiingo (default)
    python scripts/fetch_prices.py --cases UNH      # one case
    python scripts/fetch_prices.py --dry-run        # show windows and symbols, no network
    python scripts/fetch_prices.py --source alphavantage --cases UNH   # alternative (free = last 100 days)

For each case: window = 30 trading days before the first disclosure (the case's "filed" date)
to 120 trading days after, for the company, SPY and the sector SPDR ETF (SECTOR_ETF below).
Output, one file per case: web/data/prices/<CASE>.json holding only dates and values rebased
to 100 on the first-disclosure day (no raw prices on the page), plus web/data/prices/index.json.

Tokens come from .env / the environment via src/config.py. The Tiingo token is sent only in
the Authorization header — never in a URL, a message, the cache or an output file.
Raw responses are cached in data/raw/prices_cache/ (git-ignored) so re-runs cost no requests.
"""
import argparse
import datetime as dt
import json
import sys
import time
from pathlib import Path

import requests

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from src.config import MissingSetting, require_setting  # noqa: E402

CASES = ROOT / "web" / "data" / "cases"
OUT = ROOT / "web" / "data" / "prices"
CACHE = ROOT / "data" / "raw" / "prices_cache"
PRE, POST = 30, 120

# GICS sector (as written in the case files) -> Select Sector SPDR ETF
SECTOR_ETF = {
    "Communication": "XLC", "Communication Services": "XLC",
    "Consumer Discretionary": "XLY", "Consumer Staples": "XLP",
    "Energy": "XLE", "Financials": "XLF", "Health Care": "XLV",
    "Industrials": "XLI", "Information Technology": "XLK",
    "Materials": "XLB", "Real Estate": "XLRE", "Utilities": "XLU",
}
SOURCES = {
    "tiingo": {"label": "Tiingo", "field": "adjClose", "key": "TIINGO_API_KEY"},
    "alphavantage": {"label": "Alpha Vantage", "field": "close", "key": "ALPHAVANTAGE_API_KEY"},
}


class SourceError(RuntimeError):
    pass


# ---------- sources (each returns sorted [(YYYY-MM-DD, float)]) ----------
def fetch_tiingo(sym, start, end, token, session=requests):
    url = f"https://api.tiingo.com/tiingo/daily/{sym.lower()}/prices"
    r = session.get(url, params={"startDate": start, "endDate": end, "resampleFreq": "daily"},
                    headers={"Authorization": f"Token {token}", "Content-Type": "application/json"},
                    timeout=30)
    if r.status_code == 429:
        raise SourceError("rate limit reached (Tiingo free: 50 requests/hour); re-run later, cached symbols are skipped")
    if r.status_code != 200:
        raise SourceError(f"HTTP {r.status_code}")
    data = r.json()
    if not isinstance(data, list):
        raise SourceError(str(data.get("detail", "unexpected response")) if isinstance(data, dict) else "unexpected response")
    return sorted((row["date"][:10], float(row["adjClose"])) for row in data if row.get("adjClose") is not None)


def fetch_alphavantage(sym, start, end, key, session=requests):
    r = session.get("https://www.alphavantage.co/query",
                    params={"function": "TIME_SERIES_DAILY", "symbol": sym, "outputsize": "full", "apikey": key},
                    timeout=30)
    if r.status_code != 200:
        raise SourceError(f"HTTP {r.status_code}")
    j = r.json()
    ts = j.get("Time Series (Daily)")
    if not ts:  # API notes never contain the key
        raise SourceError(j.get("Information") or j.get("Note") or j.get("Error Message") or "no data")
    return sorted((d, float(v["4. close"])) for d, v in ts.items() if start <= d <= end)


FETCH = {"tiingo": fetch_tiingo, "alphavantage": fetch_alphavantage}


# ---------- windows ----------
def load_cases(only=None):
    out = []
    for f in sorted(CASES.glob("*.json")):
        cid = f.stem
        if "-" in cid:  # pointer pages such as COR-2 share their ticker's series
            continue
        if only and cid not in only:
            continue
        d = json.loads(f.read_text(encoding="utf-8"))
        sector = d.get("sector")
        sector = sector.get("en") if isinstance(sector, dict) else sector
        out.append({"id": cid, "ticker": d.get("ticker") or cid, "filed": d.get("filed") or d.get("day0"),
                    "etf": SECTOR_ETF.get(sector or "")})
    return out


def calendar_range(filed, today=None):
    """Generous calendar span that always contains 30 trading days before and 120 after."""
    f = dt.date.fromisoformat(filed)
    end = min(f + dt.timedelta(days=200), today or dt.date.today())
    return (f - dt.timedelta(days=60)).isoformat(), end.isoformat()


def trading_window(rows, filed, pre=PRE, post=POST):
    """rows: sorted [(date, close)] of the company. Returns (start, base_day, end, complete)."""
    days = [d for d, _ in rows]
    i0 = next((i for i, d in enumerate(days) if d >= filed), None)
    if i0 is None:
        raise SourceError(f"no trading day on or after {filed}")
    a, b = max(0, i0 - pre), min(len(days) - 1, i0 + post)
    return days[a], days[i0], days[b], (i0 - a == pre and b - i0 == post)


def rebase(rows, base_day, start, end):
    """Values on [start, end] rebased so the close on base_day (or the last day before it) = 100."""
    prior = [c for d, c in rows if d <= base_day]
    if not prior:
        return None
    b = prior[-1]
    return [[d, round(100 * c / b, 2)] for d, c in rows if start <= d <= end]


# ---------- main ----------
def get_rows(source, sym, start, end, key, session=requests):
    path = CACHE / source / f"{sym}_{start}_{end}.json"
    if path.exists():
        return [tuple(r) for r in json.loads(path.read_text(encoding="utf-8"))], True
    rows = FETCH[source](sym, start, end, key, session=session)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(rows), encoding="utf-8")
    return rows, False


def main(argv=None, session=requests, today=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--source", choices=sorted(SOURCES), default="tiingo")
    ap.add_argument("--cases", nargs="*", help="case ids (default: all)")
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--pause", type=float, default=1.5, help="seconds between network requests")
    a = ap.parse_args(argv)
    src = SOURCES[a.source]
    cases = load_cases(set(a.cases) if a.cases else None)
    # one request per symbol, spanning every window it appears in
    span = {}
    for c in cases:
        c["range"] = calendar_range(c["filed"], today)
        for sym in [c["ticker"], "SPY"] + ([c["etf"]] if c["etf"] else []):
            lo, hi = span.get(sym, c["range"])
            span[sym] = (min(lo, c["range"][0]), max(hi, c["range"][1]))
    if a.dry_run:
        for c in cases:
            print(f"{c['id']:6} filed {c['filed']}  {c['ticker']} + SPY + {c['etf'] or '-'}  calendar {c['range'][0]} – {c['range'][1]}")
        print(f"{len(span)} symbols, at most {len(span)} requests to {src['label']}")
        return 0
    try:
        key = require_setting(src["key"])
    except MissingSetting as e:
        print(e, file=sys.stderr)
        return 2
    rows, failed, n_net = {}, {}, 0
    for sym, (lo, hi) in sorted(span.items()):
        try:
            rows[sym], cached = get_rows(a.source, sym, lo, hi, key, session)
            if not cached:
                n_net += 1
                time.sleep(a.pause)
        except SourceError as e:
            failed[sym] = str(e)
            print(f"skip {sym}: {e}", file=sys.stderr)
            if "rate limit" in str(e):
                break
        except requests.RequestException as e:  # no token in URL or headers of the message
            failed[sym] = type(e).__name__
            print(f"skip {sym}: {type(e).__name__}", file=sys.stderr)
    OUT.mkdir(parents=True, exist_ok=True)
    today_s = (today or dt.date.today()).isoformat()
    built = []
    for c in cases:
        main_rows = rows.get(c["ticker"])
        if not main_rows:
            print(f"{c['id']}: no data for {c['ticker']}", file=sys.stderr)
            continue
        lo, hi = c["range"]
        own = [r for r in main_rows if lo <= r[0] <= hi]
        try:
            start, base, end, complete = trading_window(own, c["filed"])
        except SourceError as e:
            print(f"{c['id']}: {e}", file=sys.stderr)
            continue
        series = {}
        for sym in [c["ticker"], "SPY"] + ([c["etf"]] if c["etf"] else []):
            if rows.get(sym):
                s = rebase(rows[sym], base, start, end)
                if s:
                    series[sym] = s
        (OUT / f"{c['id']}.json").write_text(json.dumps({
            "case": c["id"], "source": src["label"], "field": src["field"], "as_of": today_s,
            "base": base, "win": [start, end], "complete": complete,
            "peers": [s for s in ("SPY", c["etf"]) if s and s in series], "series": series,
        }, separators=(",", ":")), encoding="utf-8")
        built.append(c["id"])
        print(f"{c['id']}: {start} – {end}, base {base}{'' if complete else ' (window still open)'}, {', '.join(series)}")
    ix_path = OUT / "index.json"
    ix = json.loads(ix_path.read_text(encoding="utf-8")) if ix_path.exists() else {}
    have = sorted(set(ix.get("cases") or []) | set(built))
    ix.update({"note": "Per-case price windows rebased to 100 on the first-disclosure day. Built by scripts/fetch_prices.py.",
               "source": src["label"] if have else None, "as_of": today_s if built else ix.get("as_of"),
               "cases": have, "series": []})
    ix_path.write_text(json.dumps(ix, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"{len(built)} case files, {n_net} network requests, {len(failed)} symbols failed")
    return 0 if not failed else 1


if __name__ == "__main__":
    sys.exit(main())
