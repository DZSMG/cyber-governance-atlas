"""Screen cybersecurity disclosures and group eligible filings into incidents."""
import re

import pandas as pd

from .config import SEC_ARCHIVE
from .tenk import html_to_text

STRONG = {
    "cybersecurity_incident": r"cyber\s*-?\s*security\s+incident|cyber\s+incident|information\s+security\s+incident",
    "cyberattack": r"cyber\s*-?\s*attack",
    "ransomware": r"ransomware",
    "unauthorized_actor": r"unauthori[sz]ed\s+(?:third\s+party|third-party|actor|party|access|activity)",
    "threat_actor": r"threat\s+actor",
    "breach": r"(?:data|security|network)\s+breach",
    "intrusion": r"network\s+intrusion|intrusion\s+into",
    "exfiltration": r"exfiltrat",
}
STRONG_RE = {k: re.compile(v, re.I) for k, v in STRONG.items()}
# Omit forward-looking statements and risk lists from keyword scores.
HEDGE_RE = re.compile(r"forward[\s-]looking|could\s|may\s+(?:adversely|have|result)|risks?\s+and\s+uncertaint|"
                      r"such\s+as|including,?\s+but\s+not\s+limited", re.I)

EVENT_FEATURES = {
    "mentions_ransomware": r"ransomware|ransom",
    "operational_disruption": r"disrupt|outage|interrupt|offline|shut\s*down|took\s+(?:certain\s+)?systems|"
                              r"unable\s+to\s+(?:process|operate)|business\s+operations\s+(?:were|have\s+been)",
    "third_party_involved": r"third[\s-]party\s+(?:vendor|service\s+provider|supplier|software|platform)|"
                            r"(?:vendor|service\s+provider|supplier)'?s?\s+(?:systems?|environment|platform)",
    "data_exfiltration": r"exfiltrat|(?:accessed|acquired|stole|copied)[^.]{0,60}(?:data|information|files)",
    "law_enforcement_notified": r"law\s+enforcement",
    "external_experts_engaged": r"(?:external|third[\s-]party|outside)\s+(?:cyber\s*security\s+)?(?:experts?|advisors?|forensic|consultants?)",
}
EVENT_FEATURES_RE = {k: re.compile(v, re.I) for k, v in EVENT_FEATURES.items()}
CANDIDATE_COLUMNS = [
    "cik", "ticker", "company", "form", "items", "disclosure_item", "is_amendment",
    "filing_date", "acceptance_datetime", "accession", "url", "cyber_score",
    "matched_terms", "evidence_sentence", "needs_manual_review", "words",
    *EVENT_FEATURES, "materiality_statement",
]
MATERIAL_RE = [
    ("not_material", re.compile(r"(?:has\s+not|not\s+(?:had|been))[^.]{0,40}material|"
                                r"not\s+(?:reasonably\s+likely\s+to\s+)?(?:materially\s+)?(?:impact|affect)", re.I)),
    ("undetermined", re.compile(r"not\s+(?:yet\s+)?(?:determined|able\s+to\s+determine)|"
                                r"(?:has|have)\s+not\s+(?:yet\s+)?determined|too\s+early|continu\w+\s+to\s+evaluat", re.I)),
    ("material", re.compile(r"(?:has\s+had|had|is\s+reasonably\s+likely\s+to\s+have)\s+a\s+material", re.I)),
]


def _sentences(text):
    return re.split(r"(?<=[.;])\s+", re.sub(r"\s+", " ", text))


def cyber_score(text):
    """Return the number of distinct matches, their names and the first evidence sentence."""
    hits, evidence = set(), ""
    for s in _sentences(text):
        if HEDGE_RE.search(s):
            continue
        found = [k for k, r in STRONG_RE.items() if r.search(s)]
        if found:
            hits.update(found)
            if not evidence:
                evidence = s[:400]
    return len(hits), sorted(hits), evidence


def event_features(text):
    feats = {k: bool(r.search(text)) for k, r in EVENT_FEATURES_RE.items()}
    feats["materiality_statement"] = next((name for name, r in MATERIAL_RE if r.search(text)), "none")
    return feats


def _exhibit_urls(client, cik10, accession):
    folder = f"{SEC_ARCHIVE}/{int(cik10)}/{accession.replace('-', '')}"
    idx = client.get_json(f"{folder}/index.json")
    if not idx:
        return []
    names = [it.get("name", "") for it in idx.get("directory", {}).get("item", [])]
    return [f"{folder}/{n}" for n in names if re.search(r"ex[-_]?99", n, re.I) and n.lower().endswith((".htm", ".html", ".txt"))]


def candidate_8ks(index):
    df = index[index["form"].isin(["8-K", "8-K/A"])].copy()
    items = df["items"].fillna("")
    df["has_105"] = items.str.contains(r"\b1\.05\b")
    df["has_801"] = items.str.contains(r"\b8\.01\b")
    df["has_701"] = items.str.contains(r"\b7\.01\b")
    return df[df["has_105"] | df["has_801"] | df["has_701"]]


def classify_8ks(client, cands, fetch_exhibits=True, log=print):
    rows = []
    for i, r in enumerate(cands.itertuples(index=False), 1):
        html = client.get_text(r.url)
        text = html_to_text(html) if html else ""
        if fetch_exhibits and not r.has_105 and (r.has_701 or len(text.split()) < 400):
            for u in _exhibit_urls(client, r.cik, r.accessionNumber)[:3]:
                h = client.get_text(u)
                if h:
                    text += "\n\n" + html_to_text(h)
        score, hits, evidence = cyber_score(text)
        if r.has_105:
            dtype, is_cyber, review = "1.05", True, False
        else:
            is_cyber = score >= 2 or "cybersecurity_incident" in hits
            dtype = "8.01" if r.has_801 else "7.01"
            review = is_cyber
        if not is_cyber:
            continue
        rows.append({
            "cik": r.cik, "ticker": r.ticker, "company": r.sec_name, "form": r.form, "items": r.items,
            "disclosure_item": dtype, "is_amendment": r.form.endswith("/A"),
            "filing_date": r.filingDate, "acceptance_datetime": r.acceptanceDateTime,
            "accession": r.accessionNumber, "url": r.url, "cyber_score": score,
            "matched_terms": "|".join(hits), "evidence_sentence": evidence,
            "needs_manual_review": review, "words": len(text.split()), **event_features(text),
        })
        if i % 200 == 0:
            log(f"[8-K] Screened {i}/{len(cands)} candidate filings")
    return pd.DataFrame(rows, columns=CANDIDATE_COLUMNS)


def reviewed_filings(candidates, review_path):
    """Keep Item 1.05 and explicitly accepted discretionary filings."""
    if not review_path.exists():
        queue = candidates.loc[candidates["disclosure_item"].isin(["7.01", "8.01"]),
                               ["accession", "ticker", "url", "evidence_sentence"]]
        queue.assign(decision="").to_csv(review_path, index=False, mode="x")
    reviews = pd.read_csv(review_path, dtype=str, keep_default_na=False)
    accessions = reviews["accession"].str.strip()
    decisions = reviews["decision"].str.strip().str.lower()
    if accessions.eq("").any() or accessions.duplicated().any():
        raise ValueError("Each review requires a unique, nonempty accession.")
    if not decisions.isin(["", "pending", "accepted", "rejected"]).all():
        raise ValueError("Review decision must be pending, accepted, rejected or blank.")
    accepted = accessions[decisions.eq("accepted")]
    item = candidates["disclosure_item"]
    return candidates.loc[item.eq("1.05") | (item.isin(["7.01", "8.01"]) &
                                               candidates["accession"].isin(accepted))].copy()


def add_incident_ids(events, index, gap_days=120):
    """Group consecutive filings by company and flag nearby earnings disclosures."""
    if events.empty:
        return events.assign(incident_id=pd.Series(dtype=str), is_first_disclosure=False,
                             incident_types=pd.Series(dtype=str), earnings_8k_within_7d=False)
    ev = events.sort_values(["cik", "filing_date"]).copy()
    ev["_d"] = pd.to_datetime(ev["filing_date"])
    inc, last_cik, last_d, n = [], None, None, 0
    for cik, d in zip(ev["cik"], ev["_d"]):
        if cik != last_cik or (d - last_d).days > gap_days:
            n += 1
        inc.append(f"INC{n:04d}")
        last_cik, last_d = cik, d
    ev["incident_id"] = inc
    ev["is_first_disclosure"] = ~ev["incident_id"].duplicated()
    ev["incident_types"] = ev.groupby("incident_id")["disclosure_item"].transform(lambda s: "|".join(sorted(set(s))))

    earn = index[index["items"].fillna("").str.contains(r"\b2\.02\b")][["cik", "filingDate"]].copy()
    earn["_e"] = pd.to_datetime(earn["filingDate"])
    by = earn.groupby("cik")["_e"].apply(list).to_dict()
    ev["earnings_8k_within_7d"] = [any(abs((d - e).days) <= 7 for e in by.get(c, [])) for c, d in zip(ev["cik"], ev["_d"])]
    return ev.drop(columns="_d")
