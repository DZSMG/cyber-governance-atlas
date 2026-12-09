"""Manual overrides for incident-level codes.

Reads the hand-coded files in data/cases/ (written by scripts/cases/materiality_manual.py and flags_manual.py)
and applies them on top of the pipeline's tables in memory. The pipeline's own outputs (cyber_8k_events.csv,
curated events.csv / disclosures.csv) are never rewritten; every overridden value carries a *_source column
(manual / auto) so the two can be told apart.
"""
from __future__ import annotations

import pandas as pd

from . import config

CASES = config.DATA / "cases"
MAT_FILE = CASES / "materiality_manual_v2.csv"
FLAG_FILE = CASES / "flags_manual_v2.csv"


def _read(p):
    return pd.read_csv(p, dtype=str, encoding="utf-8-sig").fillna("") if p.exists() else None


def apply_events(e: pd.DataFrame) -> pd.DataFrame:
    """Return a copy of an incident table (one row per incident_id) with manual codes applied.

    materiality_first / materiality_last  <- first / last Item 1.05 filing, determination basis (manual)
    financial_first / financial_last      <- what the same filings say about financial condition / results
    *_auto keeps the pipeline value; materiality_source and <flag>_source say where each value came from.
    """
    e = e.copy()
    e["materiality_first_auto"], e["materiality_last_auto"] = e["materiality_first"], e["materiality_last"]
    e["materiality_source"] = "auto"
    e["financial_first"] = e["financial_last"] = ""
    m = _read(MAT_FILE)
    if m is not None:
        m = m.set_index("incident_id")
        hit = e["incident_id"].isin(m.index)
        ids = e.loc[hit, "incident_id"]
        e.loc[hit, "materiality_first"] = ids.map(m["first_105_code"]).values
        e.loc[hit, "materiality_last"] = ids.map(m["last_code"]).values
        e.loc[hit, "financial_first"] = ids.map(m["financial_first"]).values
        e.loc[hit, "financial_last"] = ids.map(m["financial_last"]).values
        e.loc[hit, "materiality_source"] = "manual"
    return _event_flags(e)


def _event_flags(e: pd.DataFrame) -> pd.DataFrame:
    """Apply incident-level manual flags to every row of each incident (in place on the given copy)."""
    f = _read(FLAG_FILE)
    if f is not None:
        for r in f[f["level"] == "event"].itertuples():
            col = r.field
            if f"{col}_source" not in e:
                e[f"{col}_source"], e[f"{col}_basis"] = "auto", ""
            if f"{col}_auto" not in e and col in e:
                e[f"{col}_auto"] = e[col]
            sel = e["incident_id"] == r.incident_id
            e.loc[sel, col] = r.manual_value == "True"
            e.loc[sel, f"{col}_source"], e.loc[sel, f"{col}_basis"] = "manual", r.basis
    return e


def apply_filings(ev: pd.DataFrame) -> pd.DataFrame:
    """Return a copy of the per-filing event table (cyber_8k_events.csv shape) with manual codes applied.

    The hand-coded file codes two filings per incident: the first and the last Item 1.05 filing, matched here by
    URL. materiality_statement on those rows takes the manual determination code and financial_statement the
    manual financial code; any other filing (a middle amendment) keeps the pipeline's code, marked "auto".
    Incident-level flags are applied to every filing of the incident.
    """
    ev = ev.copy()
    ev["materiality_statement_auto"] = ev["materiality_statement"]
    ev["materiality_source"] = "auto"
    ev["financial_statement"] = ""
    m = _read(MAT_FILE)
    if m is not None:
        codes = {}
        for r in m.itertuples():
            codes[r.last_url] = (r.last_code, r.financial_last)
            codes[r.first_105_url] = (r.first_105_code, r.financial_first)  # same URL: identical codes anyway
        hit = ev["url"].isin(codes)
        ev.loc[hit, "materiality_statement"] = ev.loc[hit, "url"].map(lambda u: codes[u][0])
        ev.loc[hit, "financial_statement"] = ev.loc[hit, "url"].map(lambda u: codes[u][1])
        ev.loc[hit, "materiality_source"] = "manual"
    return _event_flags(ev)


def apply_disclosures(d: pd.DataFrame) -> pd.DataFrame:
    """Return a copy of a 10-K table (one row per accession) with disclosure-level manual flags applied."""
    d = d.copy()
    f = _read(FLAG_FILE)
    if f is None or "accession" not in d:
        return d
    for r in f[f["level"] == "disclosure"].itertuples():
        col = r.field
        if col not in d:
            continue
        if f"{col}_source" not in d:
            d[f"{col}_source"] = "auto"
        sel = d["accession"] == r.accession
        d.loc[sel, col] = r.manual_value == "True"
        d.loc[sel, f"{col}_source"] = "manual"
    return d
