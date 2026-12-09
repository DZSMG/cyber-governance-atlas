"""Find discretionary 8-K candidates in EDGAR's full-text index."""
from urllib.parse import urlencode

import pandas as pd


URL = "https://efts.sec.gov/LATEST/search-index"
PHRASES = ("cybersecurity incident", "cyber incident", "cyber-attack", "cyberattack",
           "ransomware", "unauthorized access", "threat actor", "information security incident",
           "data security incident", "unauthorized third party")


def search(client, start, end, ciks, phrases=PHRASES):
    keep = set(ciks)
    matches = set()
    for phrase in phrases:
        left = pd.Timestamp(start)
        while left <= pd.Timestamp(end):
            right = min(left + pd.offsets.QuarterEnd(0), pd.Timestamp(end))
            offset = 0
            while True:
                params = {"q": f'"{phrase}"', "forms": "8-K,8-K/A", "dateRange": "custom",
                          "startdt": left.date(), "enddt": right.date(), "from": offset}
                response = client.get_json(f"{URL}?{urlencode(params)}")
                if not response or "hits" not in response or response.get("timed_out"):
                    raise ValueError("Incomplete EDGAR search; retry or use --full-8k-scan")
                page = response["hits"]
                total = page["total"]
                if total.get("relation", "eq") != "eq" or total["value"] > 10000:
                    raise ValueError("EDGAR result limit reached; use --full-8k-scan")
                hits = page["hits"]
                for hit in hits:
                    source = hit["_source"]
                    accession = source.get("adsh") or hit["_id"].partition(":")[0]
                    for cik in source["ciks"]:
                        cik = str(cik).zfill(10)
                        if cik in keep:
                            matches.add((accession, cik, phrase))
                offset += len(hits)
                if offset >= total["value"]:
                    break
                if not hits:
                    raise ValueError("Incomplete EDGAR pagination; use --full-8k-scan")
            left = right + pd.Timedelta(days=1)
    return pd.DataFrame(sorted(matches), columns=["accession", "cik", "phrase"])


def apply_prefilter(candidates, hits):
    pairs = pd.MultiIndex.from_frame(candidates[["accessionNumber", "cik"]])
    found = pd.MultiIndex.from_frame(hits[["accession", "cik"]])
    return candidates.loc[candidates["has_105"] | pairs.isin(found)]
