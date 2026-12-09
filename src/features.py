"""Code Item 1C governance features for comparison with manual labels."""
import re

import pandas as pd

from .config import INTERIM

ROLE_PATTERNS = [  # Priority order
    ("CISO", r"chief\s+information\s+security\s+officer|\bCISO\b"),
    ("CSO", r"chief\s+security\s+officer|\bCSO\b"),
    ("CIO", r"chief\s+information\s+officer|\bCIO\b"),
    ("CTO", r"chief\s+technology\s+officer|\bCTO\b"),
    ("CDO", r"chief\s+digital(?:\s+and\s+\w+)?\s+officer|chief\s+data\s+officer"),
    ("Security VP/Director", r"(?:head|(?:senior\s+)?vice\s+president|\bS?VP\b|(?:senior\s+)?director|manager)\s*,?\s+(?:of\s+)?"
                             r"(?:global\s+|enterprise\s+|corporate\s+|it\s+)?(?:information\s+|cyber\s*)security|"
                             r"information\s+security\s+officer|security\s+officer"),
    ("IT VP/Director", r"(?:head|(?:senior\s+)?vice\s+president|\bS?VP\b|(?:senior\s+)?director|manager)\s*,?\s+(?:of\s+)?"
                       r"(?:information\s+technology|information\s+systems|\bIT\b|technology)"),
]
# The reporting line is the first role named after "reports to"; titles allow compound
# forms such as "Chief Legal and Administrative Officer" or "Chief Technology and AI Officer".
TARGETS = [
    ("CEO", r"chief\s+executive\b|\bCEO\b|(?<!vice\s)\bpresident\b"),
    ("CIO", r"chief\s+information(?:\s+and\s+[\w-]+)?\s+officer|chief\s+information\s+technology\s+officer|\bCIO\b"),
    ("CSO", r"chief\s+security\s+officer|\bCSO\b"),
    ("CFO", r"chief\s+financial\b|\bCFO\b"),
    ("CRO", r"chief\s+risk\b|\bCRO\b"),
    ("Legal", r"general\s+counsel|chief\s+legal\b|legal\s+officer|\bCLO\b"),
    ("COO", r"chief\s+operating\b|\bCOO\b"),
    ("CTO", r"chief\s+technology\b|\bCTO\b"),
    ("CDO", r"chief\s+digital|chief\s+data"),
    ("Board", r"board|committee"),
    ("Other executive", r"chief\s+[\w-]+(?:\s+(?:and\s+)?[\w-]+){0,3}\s+officer|(?:senior\s+|executive\s+)?vice\s+president|"
                        r"\bS?E?VP\b|executive\s+leadership|senior\s+management"),
]
TARGETS_RE = [(name, re.compile(pat, re.I)) for name, pat in TARGETS]
SECURITY_ROLE = re.compile(r"chief\s+information\s+security\s+officer|\bCISO\b|chief\s+security\s+officer|"
                           r"head\s+of\s+(?:global\s+|enterprise\s+|corporate\s+)?(?:information\s+|cyber\s*)?security|"
                           r"security\s+leader|information\s+security\s+officer|"
                           r"(?:director|vice\s+president|\bvp\b|manager|officer)\s*,?\s+(?:of\s+)?(?:global\s+|enterprise\s+|"
                           r"corporate\s+|it\s+)?(?:information\s+|cyber\s*)security|director\s+of\s+cybersecurity", re.I)
REPORTS_TO = re.compile(r"(?:report(?:s|ing)?\s+(?:directly\s+|administratively\s+|functionally\s+|ultimately\s+|primarily\s+)?"
                        r"(?:to|into)|(?:is\s+)?a\s+direct\s+report\s+(?:to|of))\s+(?:the\s+|our\s+|its\s+|the\s+company's\s+)?"
                        r"([^.;]{0,90})", re.I)

BINARY = {
    "has_ciso": r"chief\s+information\s+security\s+officer|\bCISO\b",
    "board_audit_committee": r"audit(?:\s+and\s+\w+)?\s+committee",
    "board_risk_committee": r"risk(?:\s+(?:and|&)\s+\w+)?\s+committee",
    "board_tech_committee": r"(?:technology|cyber\s*security|information\s+technology|innovation)(?:\s+(?:and|&)\s+\w+)?\s+committee",
    "board_governance_committee": r"(?:nominating|governance)(?:\s+(?:and|&)\s+\w+)*\s+committee",
    "freq_quarterly": r"\bquarterly\b|each\s+quarter|every\s+quarter|four\s+times",
    "freq_annual": r"\bannual(?:ly)?\b|at\s+least\s+once\s+(?:a|per|each)\s+year|each\s+year",
    "fw_nist": r"\bNIST\b|National\s+Institute\s+of\s+Standards",
    "fw_iso27001": r"ISO\s*/?\s*(?:IEC\s*)?27001",
    "fw_cis": r"Center\s+for\s+Internet\s+Security|\bCIS\s+(?:Critical\s+Security\s+)?Controls",
    "fw_soc2": r"\bSOC\s*2\b",
    "fw_pci": r"\bPCI(?:\s+DSS)?\b",
    "third_party_assessor": r"third[\s-]part(?:y|ies)[^.]{0,80}(?:assess|audit|consult|penetration|review|evaluat)|"
                            r"external\s+(?:auditors?|consultants?|assessors?|advisors?|experts?)|independent\s+(?:assessors?|consultants?|third)",
    "pen_testing": r"penetration\s+test",
    "tabletop": r"table[\s-]?top",
    "cyber_insurance": r"cyber(?:security)?\s+(?:risk\s+)?insurance|insurance\s+(?:coverage|policies)[^.]{0,60}cyber",
    "employee_training": r"\btraining\b|phishing\s+simulat",
    "vendor_risk_program": r"(?:third[\s-]part(?:y|ies)|vendors?|suppliers?|service\s+providers?)[^.]{0,100}"
                           r"(?:risk|assess|due\s+diligence|oversee|oversight|monitor|evaluat|questionnaire|contractual)|"
                           r"(?:assess|oversee|oversight|monitor|evaluat|manag|identif)\w*[^.]{0,60}"
                           r"(?:third[\s-]part(?:y|ies)|vendors?|suppliers?|service\s+providers?)",
    "incident_response_plan": r"incident\s+response\s+(?:plan|policy|program|process)",
    "cert_cissp_cism": r"\bCISSP\b|\bCISM\b",
    "no_material_effect_statement": r"(?:not|no)\s+(?:been\s+)?(?:materially|material(?:ly)?)\s+affect|"
                                    r"have\s+not\s+(?:materially\s+)?affected|not\s+aware\s+of\s+any\s+(?:cyber|material)",
    "prior_incident_mentioned": r"(?:experienced|identified|were\s+subject\s+to)\s+(?:a\s+|certain\s+)?(?:cyber|security)\s*(?:incidents?|attacks?)",
}
BINARY_RE = {k: re.compile(v, re.I) for k, v in BINARY.items()}
NUM_RE = re.compile(r"\b\d+(?:[\.,]\d+)?%?")
YEARS_RE = re.compile(r"(\d{1,2})\+?\s*(?:or\s+more\s+)?years", re.I)


def _sentences(text):
    return re.split(r"(?<=[.;])\s+", re.sub(r"\s+", " ", text))


def lead_role(text):
    for name, pat in ROLE_PATTERNS:
        if re.search(pat, text, re.I):
            return name
    return "Other/Unspecified"


def reports_to(text):
    for s in _sentences(text):
        if not SECURITY_ROLE.search(s):
            continue
        m = REPORTS_TO.search(s)
        if not m:
            continue
        span = m.group(1)
        hits = [(h.start(), name) for name, r in TARGETS_RE for h in [r.search(span)] if h]
        if hits:
            return min(hits)[1]
    return "Unspecified"


def security_leader_years(text):
    vals = []
    for s in _sentences(text):
        if SECURITY_ROLE.search(s):
            vals += [int(x) for x in YEARS_RE.findall(s) if 0 < int(x) <= 50]
    return max(vals) if vals else None


def code_text(text):
    words = len(text.split())
    feats = {k: bool(r.search(text)) for k, r in BINARY_RE.items()}
    n_fw = sum(feats[k] for k in feats if k.startswith("fw_"))
    nums = len(NUM_RE.findall(text))
    feats.update({
        "lead_role": lead_role(text),
        "reports_to": reports_to(text),
        "leader_years_experience": security_leader_years(text),
        "n_frameworks": n_fw,
        "words": words,
        "numbers_per_1k_words": round(1000 * nums / words, 2) if words else 0.0,
        # Count numbers, distinct frameworks, a CISO mention and a certification mention.
        "specificity_per_1k": round(1000 * (nums + n_fw + feats["has_ciso"] + feats["cert_cissp_cism"]) / words, 2) if words else 0.0,
    })
    return feats


def build_features(item1c):
    rows = []
    for r in item1c.itertuples(index=False):
        path = getattr(r, "text_file", None)
        if not isinstance(path, str):
            continue
        text = (INTERIM / path).read_text(encoding="utf-8")
        if not text:
            continue
        rows.append({"cik": r.cik, "ticker": r.ticker, "accession": r.accession, "cohort": r.cohort,
                     "form": getattr(r, "form", "10-K"), "filing_date": r.filing_date,
                     "status": r.status, **code_text(text)})
    return pd.DataFrame(rows)
