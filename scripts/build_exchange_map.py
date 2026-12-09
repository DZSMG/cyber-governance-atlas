"""Write web/data/exchanges.json: ticker -> TradingView exchange prefix, from the IWV holdings file.

    python scripts/build_exchange_map.py [--iwv ../IWV_holdings.csv]

The page uses it for the TradingView widget symbol (e.g. NASDAQ:MSFT) and the TradingView link
(https://www.tradingview.com/symbols/NASDAQ-MSFT/). A bare ticker makes TradingView's own link land on a 404.
Exchanges without a reliable TradingView prefix are left out; the page then shows no TradingView link.
"""
import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from src.universe import read_iwv, _norm_symbol  # noqa: E402

PREFIX = {"NYSE": "NYSE", "NASDAQ": "NASDAQ", "Nyse Mkt Llc": "AMEX"}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--iwv", type=Path, default=ROOT.parent / "IWV_holdings.csv")
    a = ap.parse_args()
    df = read_iwv(a.iwv)
    comp = {c["t"] for c in json.loads((ROOT / "web/data/companies.json").read_text(encoding="utf-8"))}
    out = {}
    for sym, ex in zip(df["Symbol"], df["Exchange"]):
        t = _norm_symbol(sym)
        if t in comp and ex in PREFIX:
            out[t] = PREFIX[ex]
    out = dict(sorted(out.items()))
    (ROOT / "web/data/exchanges.json").write_text(json.dumps(out, separators=(",", ":")), encoding="utf-8")
    print(f"exchanges.json: {len(out)} of {len(comp)} companies")


if __name__ == "__main__":
    main()
