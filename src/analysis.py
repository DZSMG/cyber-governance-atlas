"""Summarize governance disclosures, text similarity and reported incidents."""
import numpy as np
import pandas as pd
from scipy.stats import fisher_exact
from sklearn.feature_extraction.text import TfidfVectorizer

from .config import INTERIM

BOOL_FEATURES = [
    "has_ciso", "board_audit_committee", "board_risk_committee", "board_tech_committee",
    "board_governance_committee", "freq_quarterly", "freq_annual", "fw_nist", "fw_iso27001", "fw_cis",
    "fw_soc2", "fw_pci", "third_party_assessor", "pen_testing", "tabletop", "cyber_insurance",
    "employee_training", "vendor_risk_program", "incident_response_plan", "cert_cissp_cism",
    "no_material_effect_statement", "prior_incident_mentioned",
]


def _usable(features):
    return features[features["status"].isin(["ok", "ok_no_end_marker", "from_xbrl_textblocks"])]


def governance_by_sector(features, universe, by="gics_sector"):
    df = _usable(features).merge(universe[["cik", by]], on="cik", how="left")
    cols = [c for c in BOOL_FEATURES if c in df]
    out = df.groupby(["cohort", by])[cols].mean().round(3)
    out.insert(0, "n_companies", df.groupby(["cohort", by]).size())
    total = df.groupby("cohort")[cols].mean().round(3)
    total.insert(0, "n_companies", df.groupby("cohort").size())
    total[by] = "ALL"
    total = total.reset_index().set_index(["cohort", by])
    return pd.concat([out, total]).reset_index()


def categorical_shares(features, col):
    df = _usable(features)
    t = df.groupby(["cohort", col]).size().rename("n").reset_index()
    t["share"] = (t["n"] / t.groupby("cohort")["n"].transform("sum")).round(3)
    return t


def feature_changes(features):
    """Count features added and dropped by matched companies across adjacent cohorts."""
    df = _usable(features).sort_values(["cik", "cohort"])
    rows = []
    for (a, b) in [("Y1", "Y2"), ("Y2", "Y3")]:
        x = df[df.cohort == a].set_index("cik")
        y = df[df.cohort == b].set_index("cik")
        both = x.index.intersection(y.index)
        if len(both) == 0:
            continue
        for c in BOOL_FEATURES:
            if c not in df:
                continue
            xa, yb = x.loc[both, c].astype(bool), y.loc[both, c].astype(bool)
            rows.append({"from": a, "to": b, "feature": c, "n_pairs": len(both),
                         "share_from": round(xa.mean(), 3), "share_to": round(yb.mean(), 3),
                         "added": int((~xa & yb).sum()), "dropped": int((xa & ~yb).sum())})
    return pd.DataFrame(rows)


def boilerplate_similarity(item1c, universe):
    """Compute within-company and sector-peer TF-IDF cosine similarity."""
    df = item1c[item1c["status"].isin(["ok", "ok_no_end_marker", "from_xbrl_textblocks"])].copy()
    df["text"] = [(INTERIM / p).read_text(encoding="utf-8") for p in df["text_file"]]
    df = df[df["text"].str.len() > 0].reset_index(drop=True)
    if len(df) < 2:
        return pd.DataFrame()
    df = df.merge(universe[["cik", "gics_sector"]], on="cik", how="left")
    X = TfidfVectorizer(stop_words="english", ngram_range=(1, 2), min_df=2 if len(df) > 20 else 1,
                        sublinear_tf=True).fit_transform(df["text"])
    # TF-IDF rows are L2 normalized. A dot product with the sector sum gives
    # the sum of all peer cosines without materializing an N-by-N matrix.
    peer_means = np.full(len(df), np.nan)
    for indices in df.groupby(["gics_sector", "cohort"]).indices.values():
        if len(indices) < 2:
            continue
        group = X[indices]
        sums = np.asarray(group @ np.asarray(group.sum(axis=0)).T).ravel()
        diagonal = np.asarray(group.multiply(group).sum(axis=1)).ravel()
        peer_means[indices] = (sums - diagonal) / (len(indices) - 1)
    ordered = df.sort_values(["cik", "cohort"])
    previous = ordered.index.to_series().groupby(ordered["cik"]).shift()
    rows = []
    for i, r in df.iterrows():
        prev = previous.at[i]
        yoy = float(X[i].multiply(X[int(prev)]).sum()) if pd.notna(prev) else np.nan
        peer = peer_means[i]
        rows.append({"cik": r.cik, "ticker": r.ticker, "cohort": r.cohort, "gics_sector": r.gics_sector,
                     "yoy_similarity": round(yoy, 4) if yoy == yoy else np.nan,
                     "peer_mean_similarity": round(peer, 4) if peer == peer else np.nan})
    return pd.DataFrame(rows)


def xbrl_consistency(item1c, features):
    """Compare third-party engagement flags with text-based coding."""
    col = "xbrl_CybersecurityRiskManagementThirdPartyEngagedFlag"
    if col not in item1c:
        return pd.DataFrame()
    df = item1c[["accession", col]].merge(features[["accession", "third_party_assessor"]], on="accession")
    df = df[df[col].notna()]
    if df.empty:
        return pd.DataFrame()
    t = pd.crosstab(df[col].astype(bool), df["third_party_assessor"].astype(bool)).rename_axis(
        index="xbrl_flag", columns="text_coded")
    return t.stack().rename("n").reset_index()


def events_summary(events, universe):
    events = events.assign(disclosure_item=events["disclosure_item"].astype(str))
    first = events[events["is_first_disclosure"]].merge(universe[["cik", "gics_sector"]], on="cik", how="left")
    first["month"] = first["filing_date"].astype("string").str[:7]
    by_month = first.groupby(["month", "disclosure_item"]).size().rename("n_incidents").reset_index()
    n_co = universe.groupby("gics_sector").size().rename("n_companies")
    first["is_105"] = first["disclosure_item"].eq("1.05")
    by_sector = first.groupby("gics_sector").agg(
        n_incidents=("incident_id", "nunique"), n_companies_hit=("cik", "nunique"),
        share_105=("is_105", "mean")).join(n_co, how="right")
    counts = ["n_incidents", "n_companies_hit"]
    by_sector[counts] = by_sector[counts].fillna(0).astype(int)
    by_sector["share_105"] = by_sector["share_105"].round(3)
    by_sector["incident_rate_per_company"] = (by_sector["n_incidents"] / by_sector["n_companies"]).round(3)
    feats = [c for c in ["mentions_ransomware", "operational_disruption", "third_party_involved",
                         "data_exfiltration", "law_enforcement_notified", "external_experts_engaged"] if c in first]
    by_type = first.groupby("disclosure_item")[feats].mean().round(3)
    by_type.insert(0, "n", first.groupby("disclosure_item").size())
    mat = first.groupby(["disclosure_item", "materiality_statement"]).size().rename("n").reset_index()
    return by_month, by_sector.reset_index(), by_type.reset_index(), mat


def materiality_by_basis(events):
    """Count incidents by materiality code on the first and the last filing, on both bases.

    determination = materiality_statement (whether the company called the incident material);
    financial = financial_statement (what it said about financial condition / results), present only after
    src.overrides.apply_filings. Codes are counted as they stand; source counts how many came from manual coding.
    """
    if events.empty:
        return pd.DataFrame(columns=["filing", "basis", "code", "n", "n_manual"])
    ev = events.sort_values(["incident_id", "filing_date", "accession"])
    pick = {"first": ev[ev["is_first_disclosure"].astype(bool)].drop_duplicates("incident_id"),
            "last": ev.drop_duplicates("incident_id", keep="last")}
    bases = {"determination": "materiality_statement", "financial": "financial_statement"}
    rows = []
    for filing, df in pick.items():
        manual = df["materiality_source"].eq("manual") if "materiality_source" in df else pd.Series(False, df.index)
        for basis, col in bases.items():
            if col not in df:
                continue
            codes = df[col].fillna("").replace("", "uncoded")
            for code, n in codes.value_counts().sort_index().items():
                rows.append({"filing": filing, "basis": basis, "code": code, "n": int(n),
                             "n_manual": int(manual[codes.eq(code)].sum())})
    return pd.DataFrame(rows)


def governance_vs_incident(features, events):
    """Compare Y1 governance features with subsequent incident disclosures using Fisher tests."""
    base = _usable(features)
    base = base[base.cohort == "Y1"].copy()
    if "form" in base:
        base = base[base["form"].ne("20-F")]
    if base.empty:
        return pd.DataFrame()
    first = events[events["is_first_disclosure"]]
    # Count only incidents first disclosed after the Y1 filing.
    y1_filed = base.set_index("cik")["filing_date"].to_dict()
    hit = {r.cik for r in first.itertuples(index=False)
           if r.cik in y1_filed and str(r.filing_date) > str(y1_filed[r.cik])}
    base["had_incident"] = base["cik"].isin(hit)
    rows = []
    for c in BOOL_FEATURES:
        if c not in base:
            continue
        a = pd.crosstab(base[c].astype(bool), base["had_incident"]).reindex(index=[True, False], columns=[True, False], fill_value=0)
        _, p = fisher_exact(a.values)
        rows.append({"feature": c, "n_with_feature": int(a.loc[True].sum()), "n_without": int(a.loc[False].sum()),
                     "incident_rate_with": round(a.loc[True, True] / max(1, a.loc[True].sum()), 3),
                     "incident_rate_without": round(a.loc[False, True] / max(1, a.loc[False].sum()), 3),
                     "fisher_p": round(p, 4)})
    out = pd.DataFrame(rows)
    out["note"] = "Descriptive; unadjusted for multiple comparisons. Disclosures may change after incidents."
    return out


def validation_sample(features, n=100, seed=42):
    cols = ["cik", "ticker", "accession", "cohort", "lead_role", "reports_to"] + [c for c in BOOL_FEATURES if c in features]
    usable = _usable(features)
    s = usable.sample(min(n, len(usable)), random_state=seed)[cols].copy()
    for c in cols[4:]:
        s[f"manual_{c}"] = ""
    return s
