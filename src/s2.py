"""CGA v2.4 S2. Apply accession-level evidence to a copy, never retrain v3."""
from hashlib import sha256
import re
import pandas as pd

from . import features_v3 as v3

LEADS = ("CISO", "CSO", "CIO", "CTO", "CDO", "Security VP/Director",
         "IT VP/Director", "Other/Unspecified")
TARGETS = ("CEO", "CIO", "CFO", "CRO", "Legal", "COO", "CTO", "CSO",
           "CDO", "Other executive", "Unspecified")
KEYS = ["cik", "ticker", "cohort", "accession", "report_date", "filing_date", "url"]


def require(ok, msg):
    if not ok:
        raise ValueError(msg)


def flags(values):
    """Null = no comparison. 0.95 is excluded, 0.99 is included for stability."""
    raw = pd.to_numeric(values, errors="raise").astype("Float64")
    require(raw.dropna().between(0, 1).all(), "similarity out of range")
    return raw.gt(.95), raw.ge(.99)


def select_sample(d, mode):
    """One filing per CIK. Fail closed if upstream de-duplication has changed."""
    require(mode in ("main", "strict"), "invalid sample")
    require(d.cik.notna().all() and not d.duplicated(["cik", "cohort"]).any(),
            "missing CIK or repeated CIK/cohort")
    require(d.cohort.str.fullmatch(r"Y[1-9]\d*").fillna(False).all(), "bad year")
    x = d.assign(_year=d.cohort.str[1:].astype(int)).sort_values(["cik", "_year"])
    newest = x.groupby("cik").tail(1)
    require(set(newest.index) == set(x.index[x.is_latest.eq(True)]), "latest flag mismatch")
    pool = x if mode == "main" else newest
    return pool[pool.text_usable.eq(True)].groupby("cik").tail(1).drop(columns="_year")


def skip_log(d, main):
    sel = main.set_index("cik")
    out = d[~d.text_usable & d.is_latest].copy()
    ids = out.cik
    out["selected"] = ids.map(sel.accession)
    out["selected_year"] = ids.map(sel.cohort)
    out["action"] = ids.isin(sel.index).map({True: "fallback", False: "exclude"})
    out["reason"] = out.status
    out.loc[out.disclosure_minimal & out.status.eq("ok"), "reason"] = "below_150_words"
    out.loc[out.extraction_suspect, "reason"] = "suspect_extraction"
    return out[KEYS + ["words", "status", "reason", "action", "selected", "selected_year"]]


def tag_table(d, mapping, years):
    """Keep valid flag denominators and paired proxy cells, with exact counts."""
    base = d[d.text_usable & d.cohort.isin(years)]
    out = []
    for col, proxy, label in mapping:
        valid = base[base[col].notna()]
        x, t = valid[col], valid[proxy]
        require(x.isin([True, False]).all() and t.isin([True, False]).all(), col)
        n = len(valid)
        k, kt = int(x.sum()), int(t.sum())
        both = int((x.astype(bool) & t.astype(bool)).sum())
        out.append(dict(xbrl_flag=col[5:], meaning=label, text_proxy=proxy,
                        window="|".join(years), n=n, issuers=valid.cik.nunique(),
                        missing=len(base)-n, k=k, text_k=kt,
                        xbrl_true_share=k/n if n else None, text_true_share=kt/n if n else None,
                        both_true=both, xbrl_only=k-both, text_only=kt-both,
                        both_false=n-k-kt+both, agreement=(n-k-kt+2*both)/n if n else None,
                        **{y+"_n": int(valid.cohort.eq(y).sum()) for y in years}))
    return pd.DataFrame(out)


def screen(sentence, leader):
    """Risk flags are for review only. Do not infer a superior from the nearest noun."""
    risks = set()
    for match in v3.REPORT_LINE.finditer(sentence):
        before, after = sentence[:match.start()], sentence[match.end():]
        if v3.BOARDISH.search(after[:60]):
            continue
        roles = {role for _, _, role in v3.role_mentions(before)}
        if re.search(r"\b(?:who|he|she|they)\b[^.;]{0,35}$", before, re.I):
            risks.add("pronoun")
        if len(roles) > 1:
            risks.add("multiple_roles")
            if re.search(r"\band\b|&", before, re.I):
                risks.add("compound")
        if re.search(r"\b(?:functions?|teams?|groups?|committees?)\b[^,.;]{0,50}$", before, re.I):
            risks.add("group_subject")
        if leader not in roles:
            risks.add("unclear_subject")
        if v3._target(after[:120]) not in TARGETS:
            risks.add("unmapped_target")
    return risks


# Scoped to the checked filings. Text must still match. A new filing cannot inherit a change.
VRSN = {f"0001014473-{yr}-000006" for yr in ("24", "25", "26")}
PLD = {"0000950170-24-014539", "0000950170-25-021272", "0001193125-26-051453"}
AIR = "0001104659-26-085459"
AEP = "0000004904-26-000013"


def adjudicate(r, sentences):
    lead, target, acc = r.lead_role, r.reports_to, r.accession
    edges = []

    def evidence(subj, obj, *parts):
        hit = next((s for s in sentences if all(p in s for p in parts)), None)
        require(hit, "missing reviewed evidence " + acc)
        edges.append((subj, obj, hit))

    if acc in VRSN:
        require(r.cik == "0001014473" and lead == "CSO", acc)
        evidence("CSO", "CEO", "Chief Security Officer", "who reports to the CEO")
        evidence("CISO", "CSO", "Chief Information Security Officer" if r.cohort == "Y1"
                 else "Our CISO,", "report to our CSO")
        if r.cohort != "Y1":
            evidence("functions", "CISO", "functions that report to our Chief Information Security Officer")
        return lead, "CEO", "checked_chain", edges
    if acc in PLD:
        require(r.cik == "0001045609" and lead == "Other/Unspecified", acc)
        evidence("CTO + IT VP", "joint_leads", "Together, our Chief Technology Officer", "oversee and lead")
        evidence("CTO", "CEO", "Chief Technology Officer, who reports directly to our Chief Executive Officer")
        evidence("IT VP", "CTO", "Governance, who reports to our Chief Technology Officer")
        return lead, "Unspecified", "joint_no_single_superior", edges
    if acc == AIR:
        require(r.cik == "0000001750" and lead == "CISO", acc)
        evidence("CISO (acting CDTO)", "CEO", "The CISO,", "Acting Chief Digital",
                 "reports directly to our Chairman, President and Chief Executive Officer")
        return lead, "CEO", "checked_acting", edges
    if acc == AEP:
        require(r.cik == "0000004904", acc)
        evidence("Security VP/Director", "CEO", "Day-to-day oversight is led by", "SVP",
                 "Enterprise Security", "who reports to AEP's Chief Executive Officer")
        return "Security VP/Director", "CEO", "checked_lead", edges
    if lead not in LEADS or target not in TARGETS:
        return (lead if lead in LEADS else "Other/Unspecified",
                target if target in TARGETS else "Unspecified", "pending_mapping", edges)
    return lead, target, "v3", edges


def enrich(d, text_root):
    d = d.copy()
    for k in ("lead_role", "reports_to", "reports_to_disclosed"):
        d[k+"_v3"] = d[k]
    d["review"] = "unusable"
    d["yoy_gt095"], d["yoy_ge099"] = flags(d.yoy_similarity)
    evidence, edges, changes = [], [], []
    for r in d[d.text_usable].itertuples():
        meta = {k: getattr(r, k) for k in KEYS}
        raw = (text_root / f"{r.cik}_{r.accession}.txt").read_bytes()
        sentences = v3._sentences(raw.decode("utf-8-sig"))
        lead, target, status, links = adjudicate(r, sentences)
        risks, excerpts = set(), []
        for s in sentences:
            if not v3.REPORT_LINE.search(s):
                continue
            flags_here = screen(s, lead)
            risks.update(flags_here)
            if flags_here or target != "Unspecified":
                excerpts.append(s)
        if r.reports_to not in TARGETS or r.lead_role not in LEADS:
            risks.add("unmapped_v3")
        if lead == "Other/Unspecified" and target != "Unspecified":
            risks.add("lead_unknown")
        if target != "Unspecified" and not excerpts:
            risks.add("no_sentence")
        if status == "v3" and risks:
            status = "pending_review"
        if status.startswith("pending") or links:
            evidence.append(dict(**meta, text_sha256=sha256(raw).hexdigest(), lead_role=lead,
                                 reports_to=target, v3_lead=r.lead_role, v3_target=r.reports_to,
                                 review=status, risks="|".join(sorted(risks)),
                                 sentences=" || ".join(dict.fromkeys(excerpts)) or
                                 " || ".join(s for s in sentences if v3.role_mentions(s))))
        for subject, obj, excerpt in links:
            edges.append(dict(**meta, subject=subject, target=obj, sentence=excerpt, review=status))
        if (lead, target) != (r.lead_role, r.reports_to):
            changes.append(dict(**meta, lead_before=r.lead_role, lead_after=lead,
                                target_before=r.reports_to, target_after=target, review=status))
        d.loc[r.Index, ["lead_role", "reports_to", "review"]] = [lead, target, status]
    u = d.text_usable
    d.loc[u, "lead_role_disclosed"] = d.loc[u, "lead_role"].ne("Other/Unspecified")
    d.loc[u, "reports_to_disclosed"] = d.loc[u, "reports_to"].ne("Unspecified")
    return d, pd.DataFrame(evidence), pd.DataFrame(edges), pd.DataFrame(changes)


def link_event(r, case):
    require((case["ticker"], case["cik"], case["filed"]) ==
            (r.ticker, r.cik, r.first_filing_date), r.incident_id)
    src = case["src"]
    url = src.get("k8_1") or src["k8"]
    require(url.startswith("https://www.sec.gov/Archives/"), case["id"])
    related = {"INC0022": "INC0023", "INC0023": "INC0022"}
    pending = r.incident_id in related
    if pending:
        require(r.cik == "0001140859" and case["day0"] == "2024-02-21" and
                case["id"] == {"INC0022": "COR", "INC0023": "COR-2"}[r.incident_id],
                "COR record drift")
    return dict(record_id=r.incident_id, issuer_cik=r.cik, case_id=case["id"],
                case_link="#case/"+case["id"], filing_url=url,
                event_key="candidate-COR-20240221" if pending else "record-"+r.incident_id,
                related_record_id=related.get(r.incident_id, ""),
                link_status="pending_review" if pending else "record_only")
