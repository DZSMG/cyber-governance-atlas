"""Build analysis-ready tables (companies, disclosures, events) and a data dictionary.

Reads pipeline outputs only; never modifies them. Writes to data/curated/<scope>/.
"""
import re

import numpy as np
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer

from .analysis import boilerplate_similarity
from .config import INTERIM
from .universe import _norm_symbol, read_iwv

MIN_WORDS = 150
USABLE_STATUS = {"ok", "ok_no_end_marker", "from_xbrl_textblocks"}
COMMITTEES = ["board_audit_committee", "board_risk_committee", "board_tech_committee",
              "board_governance_committee"]

# Board-reporting frequency, judged only on sentences that mention the board or a committee
# together with a reporting verb. The pipeline's freq_* flags scan the whole section, so
# "annual" also matches phrases like "Annual Report on Form 10-K".
_BOARD = re.compile(r"\bboard\b|committee", re.I)
_REPORT = re.compile(r"report|brief|updat|inform|present|review|meet", re.I)
_FREQ = [
    ("quarterly_or_more", re.compile(r"\bquarterly\b|each\s+quarter|every\s+quarter|four\s+times|"
                                     r"\bmonthly\b|each\s+month|\bweekly\b|each\s+(?:regular(?:ly)?\s+)?"
                                     r"scheduled\s+(?:board\s+|committee\s+)?meeting|at\s+each\s+meeting", re.I)),
    ("annual", re.compile(r"\bannual(?:ly)?\b(?!\s+report)|at\s+least\s+once\s+(?:a|per|each)\s+year|"
                          r"each\s+year|once\s+a\s+year|twice\s+(?:a|per)\s+year|semi-?annual", re.I)),
    ("periodic_unspecified", re.compile(r"\bperiodic(?:ally)?\b|\bregular(?:ly)?\b|from\s+time\s+to\s+time|"
                                        r"as\s+(?:needed|appropriate|necessary)|\broutine(?:ly)?\b|ongoing", re.I)),
]


_CYBER = re.compile(r"cyber|information\s+security|security\s+incident", re.I)
MIN_CYBER_DENSITY = 10.0  # Cyber terms per 1,000 words; real Item 1C sections have a median near 45.


def cyber_term_density(text):
    words = len(text.split()) if isinstance(text, str) else 0
    return round(1000 * len(_CYBER.findall(text)) / words, 1) if words else 0.0


def board_reporting_freq(text):
    if not isinstance(text, str) or not text:
        return "not_mentioned"
    sentences = re.split(r"(?<=[.;])\s+", re.sub(r"\s+", " ", text))
    hits = [s for s in sentences if _BOARD.search(s) and _REPORT.search(s)]
    for label, pat in _FREQ:  # Highest frequency wins.
        if any(pat.search(s) for s in hits):
            return label
    return "not_mentioned"


# SIC ranges -> sub-industry. First match wins, so narrow ranges come first.
SIC_GROUPS = [
    ((6020, 6039), "Banks"), ((6100, 6199), "Consumer & specialty finance"), ((6200, 6299), "Capital markets"),
    ((6324, 6324), "Health insurance"), ((6300, 6411), "Insurance"), ((6798, 6798), "REITs"),
    ((6500, 6553), "Real estate"), ((6700, 6799), "Holding & investment cos"),
    ((2833, 2836), "Pharma & biotech"), ((3841, 3851), "Medical devices"), ((3826, 3829), "Instruments & lab"),
    ((8000, 8099), "Health care services"), ((8731, 8731), "Biotech research"),
    ((3674, 3674), "Semiconductors"), ((7370, 7379), "Software & IT services"),
    ((3570, 3579), "Computer hardware"), ((3661, 3679), "Communications & electronic equip."),
    ((3720, 3729), "Aerospace & defense"), ((3760, 3769), "Aerospace & defense"), ((3812, 3812), "Aerospace & defense"),
    ((3711, 3716), "Autos"), ((3714, 3714), "Autos"),
    ((4911, 4911), "Electric utilities"), ((4931, 4931), "Electric utilities"), ((4991, 4991), "Electric utilities"),
    ((4922, 4925), "Gas utilities & pipelines"), ((4941, 4941), "Water utilities"), ((4900, 4999), "Other utilities"),
    ((4810, 4899), "Telecom & media"), ((2710, 2799), "Publishing"), ((7800, 7899), "Entertainment"),
    ((4512, 4522), "Airlines"), ((4011, 4013), "Railroads"), ((4000, 4799), "Transportation & logistics"),
    ((1311, 1389), "Oil & gas E&P and services"), ((2911, 2911), "Oil refining"), ((4610, 4619), "Gas utilities & pipelines"),
    ((1000, 1499), "Mining"), ((2800, 2899), "Chemicals"), ((2000, 2099), "Food & beverage"),
    ((5200, 5999), "Retail & restaurants"), ((5000, 5199), "Wholesale & distribution"),
    ((1500, 1799), "Construction"), ((8700, 8748), "Professional services"), ((7000, 7999), "Consumer & business services"),
    ((2000, 3999), "Other manufacturing"),
]

# Sector-specific cybersecurity rules on top of SEC disclosure (approximate, by SIC).
REGIMES = [
    ({"Banks", "Consumer & specialty finance", "Capital markets", "Insurance", "Health insurance"},
     "Financial (GLBA / FFIEC / NYDFS 500)"),
    ({"Health care services", "Medical devices"}, "Health (HIPAA / FDA device cyber)"),
    ({"Electric utilities"}, "Electric grid (NERC CIP)"),
    ({"Gas utilities & pipelines", "Airlines", "Railroads"}, "Transport & pipelines (TSA directives)"),
    ({"Aerospace & defense"}, "Defense (DFARS / CMMC)"),
    ({"Telecom & media"}, "Telecom (FCC CPNI)"),
]


def sic_group(sic):
    try:
        sic = int(float(sic))
    except (TypeError, ValueError):
        return "Unknown"
    for (lo, hi), name in SIC_GROUPS:
        if lo <= sic <= hi:
            return name
    return "Other"


def regulatory_regime(group):
    for groups, name in REGIMES:
        if group in groups:
            return name
    return "None (SEC disclosure only)"


_ERM = re.compile(r"enterprise[\s-]+(?:wide\s+)?risk\s+management|\bERM\b|"
                  r"(?:overall|broader|company[\s-]wide|firm[\s-]wide|enterprise[\s-]wide|corporate)\s+risk\s+management|"
                  r"integrat\w*\s+(?:into|with|within)\s+(?:our|the)\s+(?:overall\s+|broader\s+|company'?s?\s+)?"
                  r"(?:enterprise\s+)?risk", re.I)

# XBRL CYD flag -> closest text-coded field.
XBRL_TEXT_MAP = [
    ("xbrl_CybersecurityRiskManagementProcessesIntegratedFlag", "text_erm_integration",
     "Processes integrated into overall risk management"),
    ("xbrl_CybersecurityRiskManagementThirdPartyEngagedFlag", "third_party_assessor",
     "Third parties (assessors, consultants, auditors) engaged"),
    ("xbrl_CybersecurityRiskThirdPartyOversightAndIdentificationProcessesFlag", "vendor_risk_program",
     "Processes to oversee third-party service provider risk"),
    ("xbrl_CybersecurityRiskManagementPositionsOrCommitteesResponsibleFlag", "lead_role_disclosed",
     "Management positions or committees responsible"),
    ("xbrl_CybersecurityRiskManagementPositionsOrCommitteesResponsibleReportToBoardFlag", "board_reporting_mentioned",
     "Responsible positions report to the board or a committee"),
    ("xbrl_CybersecurityRiskMateriallyAffectedOrReasonablyLikelyToMateriallyAffectRegistrantFlag", "prior_incident_mentioned",
     "Risks materially affected, or are reasonably likely to (text proxy: prior incident mentioned; weak)"),
]


def _as_bool(s):
    return s.astype(str).str.strip().str.lower().map({"true": True, "1": True, "1.0": True,
                                                      "false": False, "0": False, "0.0": False})


def xbrl_consistency(d):
    """Agreement between each XBRL flag and its text-coded proxy (usable Y2+ text only)."""
    rows, mism = [], []
    base = d[d["text_usable"]]
    for flag, proxy, label in XBRL_TEXT_MAP:
        if flag not in base:
            continue
        x = _as_bool(base[flag])
        ok = x.notna()
        xb, tb = x[ok].astype(bool), base.loc[ok, proxy].astype("boolean").fillna(False).astype(bool)
        n = int(ok.sum())
        if not n:
            continue
        rows.append({"xbrl_flag": flag.replace("xbrl_", ""), "meaning": label, "text_proxy": proxy, "n": n,
                     "xbrl_true_share": round(xb.mean(), 3), "text_true_share": round(tb.mean(), 3),
                     "both_true": int((xb & tb).sum()), "xbrl_only": int((xb & ~tb).sum()),
                     "text_only": int((~xb & tb).sum()), "both_false": int((~xb & ~tb).sum()),
                     "agreement": round((xb == tb).mean(), 3)})
        m = base.loc[ok][xb != tb]
        mism.append(m[["cik", "ticker", "cohort", "accession", "url"]].assign(
            xbrl_flag=flag.replace("xbrl_", ""), xbrl_value=xb[xb != tb].values, text_proxy=proxy))
    return pd.DataFrame(rows), (pd.concat(mism) if mism else pd.DataFrame())


def peer_similarity(d, texts):
    """Unigram TF-IDF cosine against other companies in the same cohort.

    The pipeline's 1-2-gram TF-IDF fitted on the whole corpus gives cross-company cosines
    near 0.05 (huge, mostly company-specific vocabulary), which is not comparable with its
    year-over-year figure. Unigrams fitted per cohort give a readable scale. Returns, per row,
    the mean similarity to sector peers, the maximum similarity to any other company, and
    that company's ticker (a sign of a shared template or adviser).
    """
    out = pd.DataFrame(index=d.index, columns=["sector_peer_similarity", "max_peer_similarity", "max_peer_ticker"],
                       dtype=object)
    usable = d["text_usable"].to_numpy()
    for cohort, idx in d[usable].groupby("cohort").groups.items():
        idx = list(idx)
        if len(idx) < 3:
            continue
        X = TfidfVectorizer(stop_words="english", min_df=2, max_df=0.9, sublinear_tf=True).fit_transform(
            [texts[i] for i in idx])
        S = (X @ X.T).toarray()
        np.fill_diagonal(S, np.nan)
        sector = d.loc[idx, "gics_sector"].to_numpy()
        tick = d.loc[idx, "ticker"].to_numpy()
        for k, i in enumerate(idx):
            same = sector == sector[k]
            same[k] = False
            out.at[i, "sector_peer_similarity"] = round(float(np.nanmean(S[k, same])), 3) if same.any() else np.nan
            j = int(np.nanargmax(S[k]))
            out.at[i, "max_peer_similarity"] = round(float(S[k, j]), 3)
            out.at[i, "max_peer_ticker"] = tick[j]
    out[["sector_peer_similarity", "max_peer_similarity"]] = out[["sector_peer_similarity", "max_peer_similarity"]].astype(float)
    return out


def _read_text(path):
    if not isinstance(path, str) or not path:
        return ""
    f = INTERIM / path
    return f.read_text(encoding="utf-8") if f.exists() else ""


def size_table(iwv_path, universe):
    """Sum IWV market value over each company's share classes and rank within the universe."""
    h = read_iwv(iwv_path)
    h["sym"] = h["Symbol"].map(_norm_symbol)
    num = lambda s: pd.to_numeric(s.astype(str).str.replace(",", ""), errors="coerce")
    h["mv"], h["w"] = num(h["Market Value"]), num(h["Weight (%)"])
    by_sym = h.groupby("sym")[["mv", "w"]].sum()
    rows = universe[["cik", "tickers"]].assign(sym=universe["tickers"].astype(str).str.split("|")).explode("sym")
    rows = rows.join(by_sym, on="sym")
    out = rows.groupby("cik")[["mv", "w"]].sum(min_count=1).rename(
        columns={"mv": "iwv_market_value_usd", "w": "iwv_weight_pct"})
    out["size_rank"] = out["iwv_market_value_usd"].rank(ascending=False, method="first")
    out["size_bucket"] = pd.cut(out["size_rank"], [0, 200, 1000, np.inf],
                                labels=["Large (top 200)", "Mid (201-1000)", "Small (1001+)"]).astype(str)
    out.loc[out["size_rank"].isna(), "size_bucket"] = "Unknown"
    out["size_quintile"] = pd.qcut(out["size_rank"], 5, labels=[1, 2, 3, 4, 5]).astype("Int64")
    return out.reset_index()


def _pct_rank(s):
    return s.rank(pct=True)


def maturity_scores(d):
    """Provisional 0-100 governance maturity score from coded features (equal weights).

    Organization: CISO, named lead role, stated reporting line, any board committee,
                  board reporting at least quarterly.
    Process:      any framework, penetration testing, tabletop, incident response plan,
                  vendor risk program, training, cyber insurance. (The third-party-assessor rule is no longer
                  counted: specificity 0.43 on the 150 hand-labelled filings, tier "not reported", 2026-12-12.)
    Transparency: specificity percentile within cohort, leader experience disclosed,
                  CISSP/CISM mentioned, board reporting frequency stated.
    """
    b = lambda c: d[c].astype("boolean").fillna(False).astype(float)
    org = pd.concat([b("has_ciso"), (d["lead_role"] != "Other/Unspecified").astype(float),
                     (d["reports_to"] != "Unspecified").astype(float),
                     d[COMMITTEES].astype("boolean").fillna(False).any(axis=1).astype(float),
                     (d["board_reporting_freq"] == "quarterly_or_more").astype(float)], axis=1).mean(axis=1)
    proc = pd.concat([(d["n_frameworks"].fillna(0) > 0).astype(float)] +
                     [b(c) for c in ["pen_testing", "tabletop", "incident_response_plan",
                                     "vendor_risk_program", "employee_training", "cyber_insurance"]],
                     axis=1).mean(axis=1)
    spec = d.groupby("cohort")["specificity_per_1k"].transform(_pct_rank).fillna(0)
    trans = pd.concat([spec, d["discloses_leader_experience"].astype(float), b("cert_cissp_cism"),
                       (d["board_reporting_freq"] != "not_mentioned").astype(float)], axis=1).mean(axis=1)
    out = pd.DataFrame({"score_organization": org * 100, "score_process": proc * 100,
                        "score_transparency": trans * 100})
    out["maturity_score"] = out.mean(axis=1)
    out = out.round(1)
    out.loc[~d["text_usable"]] = np.nan
    return out


def disclosure_type(d):
    """minimal / boilerplate / specific / changing / standard (first match wins)."""
    spec_med = d.loc[d["text_usable"]].groupby("cohort")["specificity_per_1k"].transform("median")
    spec_med = spec_med.reindex(d.index)
    spec_q75 = d.loc[d["text_usable"]].groupby("cohort")["specificity_per_1k"].transform(
        lambda s: s.quantile(0.75)).reindex(d.index)
    t = pd.Series("standard", index=d.index)
    t[d["yoy_similarity"] < 0.8] = "changing"
    t[d["specificity_per_1k"] >= spec_q75] = "specific"
    t[(d["yoy_similarity"] > 0.95) & (d["specificity_per_1k"] < spec_med)] = "boilerplate"
    t[d["disclosure_minimal"]] = "minimal"
    t[d["extraction_suspect"]] = "extraction_suspect"
    t[d["status"].eq("not_found")] = "not_found"
    return t


def build(universe, item1c, features, events, iwv_path, filings_index=None, freq_from_features=False):
    z = lambda s: s.astype(str).str.zfill(10)
    universe, item1c, features, events = (x.copy() for x in (universe, item1c, features, events))
    for x in (universe, item1c, features, events):
        x["cik"] = z(x["cik"])

    # ---- disclosures: one row per company x cohort (original 10-K / 10-KT only)
    feat_cols = [c for c in features.columns if c not in {"cik", "ticker", "cohort", "form", "filing_date", "status", "words"}]
    d = item1c.merge(features[feat_cols], on="accession", how="left")
    d = d[~d["form"].astype(str).str.endswith("/A")]
    d = d.sort_values("filing_date").drop_duplicates(["cik", "cohort"], keep="last")
    d["words"] = d["words"].fillna(0).astype(int)
    d["disclosure_minimal"] = d["words"] < MIN_WORDS
    texts = [_read_text(p) for p in d["text_file"]]
    d["cyber_term_density"] = [cyber_term_density(x) for x in texts]
    # Long sections with few cyber terms are usually a cross-reference to Item 1C that the
    # extractor followed into Item 1A or another section.
    d["extraction_suspect"] = ~d["disclosure_minimal"] & (d["cyber_term_density"] < MIN_CYBER_DENSITY)
    d["text_usable"] = d["status"].isin(USABLE_STATUS) & ~d["disclosure_minimal"] & ~d["extraction_suspect"]
    d["board_reporting_freq"] = [board_reporting_freq(x) for x in texts]
    d["text_erm_integration"] = [bool(_ERM.search(x)) for x in texts]
    d["_text"] = texts
    d["board_reporting_mentioned"] = d["board_reporting_freq"] != "not_mentioned"
    if freq_from_features:
        # rules v3: freq_quarterly / freq_annual are validated on the labelled test set (board or committee
        # briefed); the sentence classifier above is not. Its hit without a validated frequency becomes
        # "periodic_unspecified" (board reporting mentioned, frequency not established).
        fq = d["freq_quarterly"].astype("boolean").fillna(False).astype(bool)
        fa = d["freq_annual"].astype("boolean").fillna(False).astype(bool)
        d["board_reporting_mentioned"] = d["board_reporting_mentioned"] | fq | fa
        d["board_reporting_freq"] = np.select(
            [fq, fa, d["board_reporting_mentioned"]], ["quarterly_or_more", "annual", "periodic_unspecified"],
            "not_mentioned")
    d["discloses_leader_experience"] = d["leader_years_experience"].notna()
    d["any_board_committee"] = d[COMMITTEES].astype("boolean").fillna(False).any(axis=1)
    d["lead_role_disclosed"] = d["lead_role"].fillna("Other/Unspecified") != "Other/Unspecified"
    d["reports_to_disclosed"] = d["reports_to"].fillna("Unspecified") != "Unspecified"

    cohorts = d.groupby("cik")["cohort"].agg(lambda s: "|".join(sorted(s)))
    d["in_balanced_panel"] = d["cik"].map(cohorts).eq("Y1|Y2|Y3")
    latest = d.sort_values("cohort").groupby("cik")["cohort"].last()
    d["is_latest"] = d["cohort"].eq(d["cik"].map(latest))

    # Similarity on usable text only, so wrong-section and near-empty extractions don't skew it.
    sim = boilerplate_similarity(d[d["text_usable"]], universe)
    sim["cik"] = z(sim["cik"])
    sim = sim[["cik", "cohort", "yoy_similarity", "peer_mean_similarity"]].drop_duplicates(["cik", "cohort"])
    d = d.merge(sim, on=["cik", "cohort"], how="left")
    d = pd.concat([d.reset_index(drop=True), maturity_scores(d.reset_index(drop=True))], axis=1)
    d["disclosure_type"] = disclosure_type(d)
    d.loc[~d["in_balanced_panel"] & d["disclosure_type"].isin(["boilerplate", "changing"]), "disclosure_type"] = "standard"

    # ---- events: one row per incident (Item 1.05 confirmed + reviewed 8.01/7.01)
    ev = events.copy()
    ev["filing_date"] = pd.to_datetime(ev["filing_date"])
    flag_cols = [c for c in ["mentions_ransomware", "operational_disruption", "third_party_involved",
                             "data_exfiltration", "law_enforcement_notified", "external_experts_engaged",
                             "earnings_8k_within_7d"] if c in ev.columns]
    ev = ev.sort_values("filing_date")
    inc = ev.groupby("incident_id").agg(
        cik=("cik", "first"), ticker=("ticker", "first"), company=("company", "first"),
        first_filing_date=("filing_date", "min"), last_filing_date=("filing_date", "max"),
        n_filings=("accession", "nunique"), disclosure_items=("disclosure_item", lambda s: "|".join(sorted(set(map(str, s))))),
        has_amendment=("is_amendment", "any"),
        materiality_first=("materiality_statement", "first"), materiality_last=("materiality_statement", "last"),
        **{c: (c, "any") for c in flag_cols}).reset_index()
    for c in ["first_filing_date", "last_filing_date"]:
        inc[c] = inc[c].dt.date.astype(str)
    inc["first_disclosure_year"] = inc["first_filing_date"].str[:4].astype(int)

    # ---- companies: one row per universe member
    c = universe.merge(size_table(iwv_path, universe), on="cik", how="left")
    if filings_index is not None and "sic" in filings_index:
        fi = filings_index.assign(cik=z(filings_index["cik"])).sort_values("filingDate")
        sic = fi.dropna(subset=["sic"]).groupby("cik")[["sic", "sic_description"]].last()
        c = c.join(sic, on="cik")
    else:
        c["sic"], c["sic_description"] = np.nan, np.nan
    c["sub_industry"] = c["sic"].map(sic_group)
    c["regulatory_regime"] = c["sub_industry"].map(regulatory_regime)
    c["cyber_regulated"] = ~c["regulatory_regime"].str.startswith("None")
    c["size_bucket"] = c["size_bucket"].fillna("Unknown")
    c["cohorts_present"] = c["cik"].map(cohorts).fillna("")
    c["n_10k_years"] = c["cohorts_present"].str.count("Y")
    c["has_10k"] = c["n_10k_years"] > 0
    c["in_balanced_panel"] = c["cohorts_present"].eq("Y1|Y2|Y3")
    c["latest_cohort"] = c["cik"].map(latest)
    c["sample_status"] = np.select([~c["has_10k"], c["in_balanced_panel"]],
                                   ["excluded_no_10k", "balanced_panel"], "partial_years")
    n_inc = inc.groupby("cik")["incident_id"].nunique()
    c["n_cyber_incidents"] = c["cik"].map(n_inc).fillna(0).astype(int)
    c["first_incident_date"] = c["cik"].map(inc.groupby("cik")["first_filing_date"].min())
    lat = d[d["is_latest"]].set_index("cik")
    for col in ["maturity_score", "disclosure_type", "lead_role", "reports_to", "board_reporting_freq"]:
        c[f"latest_{col}"] = c["cik"].map(lat[col])

    dims = c.set_index("cik")[["gics_sector", "sub_industry", "regulatory_regime", "cyber_regulated",
                                "in_sp500", "size_bucket", "size_quintile"]]
    d = d.join(dims, on="cik")
    inc = inc.join(dims, on="cik")
    d["had_incident_after"] = d.apply(
        lambda r: bool(((inc["cik"] == r["cik"]) & (inc["first_filing_date"] > str(r["filing_date"]))).any()), axis=1)

    d = d.reset_index(drop=True)
    d = d.join(peer_similarity(d, d["_text"]))
    d = d.drop(columns=["text_file", "_text"], errors="ignore")
    return c, d, inc


DICTIONARY = {
    "companies": {
        "cik": "SEC Central Index Key (10 digits)",
        "company": "Company name from IWV holdings",
        "gics_sector": "GICS sector from IWV holdings",
        "tickers / ticker": "All share-class tickers (| separated) / primary ticker",
        "in_sp500": "S&P 500 member (Wikipedia constituents list)",
        "iwv_market_value_usd": "IWV position market value summed over share classes; proxy for float-adjusted market cap",
        "iwv_weight_pct": "IWV index weight (%) summed over share classes",
        "size_rank": "Rank by iwv_market_value_usd within the universe (1 = largest)",
        "size_bucket": "Large (rank 1-200) / Mid (201-1000) / Small (1001+); mirrors Russell Top 200 / Midcap / 2000",
        "size_quintile": "Size quintile, 1 = largest",
        "sic / sic_description": "SEC SIC code from the latest filing in filings_index",
        "sub_industry": "Sub-industry grouped from SIC ranges (src/curate.py SIC_GROUPS); finer than GICS sector",
        "regulatory_regime": "Sector cyber rules beyond SEC disclosure, approximated from sub_industry (GLBA/NYDFS, HIPAA/FDA, NERC CIP, TSA, DFARS/CMMC, FCC)",
        "cyber_regulated": "regulatory_regime is not 'None (SEC disclosure only)'",
        "cohorts_present": "Disclosure years with an original 10-K (Y1|Y2|Y3)",
        "n_10k_years": "Number of disclosure years present",
        "in_balanced_panel": "Has all three years; use for year-over-year analysis",
        "sample_status": "balanced_panel / partial_years / excluded_no_10k (e.g. 20-F filers, recent IPOs)",
        "latest_cohort": "Most recent disclosure year available; cross-section uses this row",
        "n_cyber_incidents": "Distinct cyber incidents from 8-K (120-day merge)",
        "first_incident_date": "Filing date of the first 8-K for the first incident",
        "latest_*": "Selected fields from the company's latest disclosure",
    },
    "disclosures": {
        "cik, ticker, accession, form, cohort": "Filing keys; cohort = fiscal-year-end band (Y1 FYE 2023-12-15..2024-12-14, Y2 next year, Y3 after)",
        "report_date / filing_date": "Fiscal year end / SEC filing date",
        "url": "Primary document on SEC EDGAR (link target for the benchmark page)",
        "status": "Item 1C extraction status from the pipeline",
        "words": "Words in the extracted Item 1C",
        "disclosure_minimal": f"words < {MIN_WORDS} (e.g. cross-reference only); kept as a finding",
        "cyber_term_density": "Mentions of cyber / information security / security incident per 1,000 words",
        "extraction_suspect": f"words >= {MIN_WORDS} but cyber_term_density < {MIN_CYBER_DENSITY}: extractor likely captured the wrong section (e.g. followed a cross-reference); fix upstream",
        "text_usable": f"status usable AND words >= {MIN_WORDS} AND not extraction_suspect; filter for feature shares, scores and similarity",
        "xbrl_*Flag": "Inline XBRL CYD boolean tags (Y2+ only)",
        "has_ciso ... prior_incident_mentioned": "Rule-coded binary features: curated/<scope>/ = src/features.py (v2); curated/<scope>_v3/ = src/features_v3.py (rules-v3 750621f, scored once on the labelled test set: data/labels/label_scores_test_v3.csv, tiers in feature_tiers_v3_rev1.csv)",
        "lead_role / reports_to": "Rule-coded top cyber role / reporting line; Other/Unspecified and Unspecified mean not stated",
        "lead_role_disclosed / reports_to_disclosed": "Lead role / reporting line explicitly stated",
        "board_reporting_freq": "Mutually exclusive: quarterly_or_more / annual / periodic_unspecified / not_mentioned. v2: judged on board/committee reporting sentences only (replaces freq_quarterly/freq_annual for charts). v3: quarterly / annual from the validated freq_quarterly / freq_annual; board reporting mentioned without either = periodic_unspecified",
        "board_reporting_mentioned": "board_reporting_freq is not not_mentioned (text proxy for the XBRL report-to-board flag)",
        "text_erm_integration": "Text says cyber risk is part of enterprise risk management (text proxy for the XBRL integrated-processes flag)",
        "discloses_leader_experience": "Years of experience of the cyber leader stated (replaces the 72%-missing numeric field)",
        "any_board_committee": "Any of audit / risk / technology / governance committee named",
        "n_frameworks, specificity_per_1k, numbers_per_1k_words": "From src/features.py",
        "in_balanced_panel": "Company has all three years",
        "is_latest": "Company's most recent year; use for cross-sectional charts (one row per company)",
        "yoy_similarity / peer_mean_similarity": "TF-IDF cosine vs. same company prior year / sector peers (blank if text not usable)",
        "sector_peer_similarity": "Mean unigram TF-IDF cosine vs. same-GICS-sector companies in the same cohort (readable scale; use this, not peer_mean_similarity, for peer charts)",
        "max_peer_similarity / max_peer_ticker": "Highest cosine vs. any other company in the same cohort, and which company (shared template or adviser)",
        "score_organization / score_process / score_transparency / maturity_score": "Provisional 0-100 scores, equal weights (see src/curate.py maturity_scores); blank if text not usable",
        "disclosure_type": "not_found / minimal / boilerplate (yoy > 0.95 and specificity below cohort median) / specific (top quartile specificity) / changing (yoy < 0.8) / standard; boilerplate and changing need the balanced panel",
        "gics_sector, sub_industry, regulatory_regime, cyber_regulated, in_sp500, size_bucket, size_quintile": "Company dimensions copied for slicing",
        "had_incident_after": "Company filed a cyber-incident 8-K after this 10-K's filing date",
    },
    "events": {
        "incident_id": "Pipeline incident id (8-Ks from the same company within 120 days merged)",
        "first_filing_date / last_filing_date": "First / last 8-K filing date in the incident",
        "n_filings": "8-K and 8-K/A filings in the incident",
        "disclosure_items": "8-K items used (1.05 / 8.01 / 7.01)",
        "has_amendment": "Incident includes an 8-K/A",
        "materiality_first / materiality_last": "Materiality wording in first / last filing (material, not_material, undetermined, none)",
        "mentions_ransomware ... external_experts_engaged": "Any filing in the incident mentions it",
        "earnings_8k_within_7d": "An earnings 8-K (Item 2.02) filed within 7 days; flag on timelines",
        "first_disclosure_year": "Year of first filing",
        "gics_sector, sub_industry, regulatory_regime, cyber_regulated, in_sp500, size_bucket, size_quintile": "Company dimensions",
    },
}


def dictionary_frame(tables):
    rows = []
    for name, df in tables.items():
        for field, desc in DICTIONARY[name].items():
            cols = [c.strip() for c in re.split(r"[,/]", field) if c.strip() in df.columns]
            null = round(float(df[cols].isna().mean().mean()), 3) if cols else None
            rows.append({"table": name, "field": field, "definition": desc, "null_share": null})
    return pd.DataFrame(rows)
