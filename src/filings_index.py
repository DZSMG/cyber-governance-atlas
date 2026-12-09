"""Build the filing index from SEC submissions and historical pages."""
import pandas as pd

from .config import SEC_ARCHIVE, SEC_SUBMISSIONS, WINDOW_END, WINDOW_START

FIELDS = ["accessionNumber", "filingDate", "reportDate", "acceptanceDateTime",
          "form", "items", "primaryDocument", "primaryDocDescription"]
FORMS = {"10-K", "10-K/A", "10-KT", "20-F", "20-F/A", "8-K", "8-K/A"}


def _frame(block):
    n = len(block.get("accessionNumber", []))
    return pd.DataFrame({k: block.get(k, [None] * n) or [None] * n for k in FIELDS})


def filing_url(cik10, accession, primary_doc):
    return f"{SEC_ARCHIVE}/{int(cik10)}/{accession.replace('-', '')}/{primary_doc}"


def company_filings(client, cik10, start=WINDOW_START, end=WINDOW_END):
    j = client.get_json(f"{SEC_SUBMISSIONS}/CIK{cik10}.json")
    if j is None:
        return None, pd.DataFrame()
    frames = [_frame(j["filings"]["recent"])]
    # Frequent filers may have relevant submissions outside the recent page.
    for f in j["filings"].get("files", []):
        if f.get("filingTo", "9999-12-31") < start:
            continue
        jj = client.get_json(f"{SEC_SUBMISSIONS}/{f['name']}")
        if jj:
            frames.append(_frame(jj))
    df = pd.concat(frames, ignore_index=True)
    df = df[df["form"].isin(FORMS) & (df["filingDate"] >= start) & (df["filingDate"] <= end)].copy()
    df = df.drop_duplicates("accessionNumber")
    meta = {"cik": cik10, "sec_name": j.get("name"), "sic": j.get("sic"),
            "sic_description": j.get("sicDescription"), "fiscal_year_end": j.get("fiscalYearEnd")}
    for k, v in meta.items():
        df[k] = v
    df["url"] = [filing_url(cik10, a, p) for a, p in zip(df["accessionNumber"], df["primaryDocument"])]
    df["items"] = df["items"].fillna("")
    return meta, df


def build_index(client, universe, start=WINDOW_START, end=WINDOW_END, log=print):
    metas, frames = [], []
    for i, row in enumerate(universe.itertuples(index=False), 1):
        meta, df = company_filings(client, row.cik, start, end)
        if meta is None:
            log(f"[index] Missing submissions for {row.ticker} ({row.cik})")
            continue
        df["ticker"] = row.ticker
        metas.append(meta)
        frames.append(df)
        if i % 50 == 0:
            log(f"[index] Processed {i}/{len(universe)} companies")
    idx = pd.concat(frames, ignore_index=True) if frames else pd.DataFrame()
    return pd.DataFrame(metas), idx
