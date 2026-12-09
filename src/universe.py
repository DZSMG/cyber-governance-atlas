"""Map S&P 500 constituents to issuer CIKs.

The default source is the current Wikipedia constituent table.
A local CSV can supply Symbol, Security, GICS Sector, GICS Sub-Industry and CIK.
A current snapshot introduces survivorship bias in historical comparisons.
"""
import csv
import sqlite3
from datetime import datetime
from pathlib import Path
from io import StringIO
from contextlib import closing

import pandas as pd

from .config import SEC_TICKERS, WIKI_SP500


def _norm_symbol(s):
    return "-".join(str(s).strip().upper().replace(".", "-").split())


def parse_wiki_table(html):
    tables = pd.read_html(StringIO(html), attrs={"id": "constituents"})
    return tables[0]


def read_iwv(path):
    """Read the equity positions and the effective date from an IWV export."""
    with open(path, newline="", encoding="utf-8-sig") as stream:
        reader = csv.reader(stream)
        snapshot = None
        for row in reader:
            if row[:1] == ["Fund Holdings as of"]:
                snapshot = datetime.strptime(row[1], "%b %d, %Y").date().isoformat()
            if row[:1] == ["Ticker"]:
                break
        else:
            raise ValueError("IWV holdings header missing")
        if not snapshot:
            raise ValueError("IWV holdings date missing")
        header = row
        positions = []
        for row in reader:
            if not row or not "".join(row).strip():
                if positions:
                    break
                continue
            if len(row) != len(header):
                raise ValueError("Unexpected row width in IWV holdings")
            positions.append(row)
    frame = pd.DataFrame(positions, columns=header)
    return frame.loc[frame["Asset Class"].eq("Equity")].rename(columns={
        "Ticker": "Symbol", "Name": "Security", "Sector": "GICS Sector"
    }).assign(holdings_date=snapshot)


def build_universe(client, universe_csv=None, kind="sp500", ticker_map=None, benchmark_db=None):
    if kind == "russell3000":
        df = read_iwv(universe_csv)
    elif universe_csv:
        df = pd.read_csv(universe_csv)
    else:
        html = client.get_text(WIKI_SP500)
        df = parse_wiki_table(html)

    df = df.rename(columns={
        "Symbol": "ticker", "Security": "company", "GICS Sector": "gics_sector",
        "GICS Sub-Industry": "gics_sub_industry", "CIK": "cik",
    })
    df["ticker"] = df["ticker"].map(_norm_symbol)

    # Prefer the SEC ticker mapping and flag discrepancies with the source CIK.
    if ticker_map:
        mapping = pd.read_csv(ticker_map, dtype=str, keep_default_na=False)
    else:
        mapping = pd.DataFrame(client.get_json(SEC_TICKERS).values()).rename(columns={"cik_str": "cik"})
    mapping["ticker"] = mapping["ticker"].map(_norm_symbol)
    if not mapping["cik"].astype(str).str.fullmatch(r"[0-9]{1,10}").all():
        raise ValueError("Invalid CIK in ticker map")
    mapping["cik"] = mapping["cik"].astype(int)
    def unique_map(keys):
        grouped = mapping.groupby(keys)["cik"]
        return grouped.first().where(grouped.nunique().eq(1))
    exact = unique_map(mapping["ticker"])
    compact = unique_map(mapping["ticker"].str.replace("-", "", regex=False))
    sec_cik = df["ticker"].map(exact)
    if kind == "russell3000":
        fallback = df["ticker"].str.replace("-", "", regex=False).map(compact)
        sec_cik = sec_cik.where(df["ticker"].isin(exact.index), fallback)
        df["reason"] = "unmapped_or_ambiguous"
        unlisted = df["Exchange"].str.contains("UNLISTED", case=False, na=False)
        missing_symbol = df["ticker"].str.fullmatch(r"-*")
        df.loc[unlisted, "reason"] = "unlisted_position"
        df.loc[missing_symbol, "reason"] = "missing_ticker"
        sec_cik = sec_cik.mask(unlisted | missing_symbol)
    if "cik" in df.columns:
        wiki_cik = pd.to_numeric(df["cik"], errors="coerce")
        df["cik_mismatch"] = wiki_cik.notna() & sec_cik.notna() & (wiki_cik != sec_cik)
        df["cik"] = sec_cik.fillna(wiki_cik)
    else:
        df["cik_mismatch"] = False
        df["cik"] = sec_cik

    missing = df[df["cik"].isna()]
    df = df[df["cik"].notna()].copy()
    df["cik"] = df["cik"].astype(int).map(lambda x: f"{x:010d}")

    # Combine share classes issued by the same company.
    keep = [c for c in ["company", "gics_sector", "gics_sub_industry", "cik_mismatch", "holdings_date"] if c in df.columns]
    agg = {c: "first" for c in keep}
    agg["ticker"] = lambda s: "|".join(sorted(set(s)))
    out = df.groupby("cik", as_index=False).agg(agg)
    out = out.rename(columns={"ticker": "tickers"})
    out["ticker"] = out["tickers"].str.split("|").str[0]
    if kind == "russell3000":
        out["in_sp500"] = pd.NA
        if benchmark_db and Path(benchmark_db).is_file():
            with closing(sqlite3.connect(Path(benchmark_db).resolve().as_uri() + "?mode=ro", uri=True)) as db:
                benchmark = {row[0] for row in db.execute("select cik from constituents")}
            out["in_sp500"] = out["cik"].isin(benchmark)
    return out, missing


def existing_coverage(universe, database):
    """Count reusable local records per issuer, including issuers with zero local records."""
    uri = Path(database).resolve().as_uri() + "?mode=ro"
    with closing(sqlite3.connect(uri, uri=True)) as db:
        counts = pd.read_sql_query("""
            SELECT f.cik, COUNT(*) AS local_filings, COUNT(t.accession) AS local_item1c,
                   COUNT(g.accession) AS local_governance_rows
            FROM filings f LEFT JOIN item1c_text t USING(accession)
            LEFT JOIN governance_features g USING(accession) GROUP BY f.cik
        """, db)
    out = universe[["cik", "tickers", "in_sp500", "holdings_date"]].merge(
        counts, how="left", on="cik", validate="one_to_one")
    cols = ["local_filings", "local_item1c", "local_governance_rows"]
    out[cols] = out[cols].fillna(0).astype(int)
    return out
