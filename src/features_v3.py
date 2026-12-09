"""Rule set v3 for Item 1C binary features (2026-12-08).

Revised against the development half of the manual labels only (data/labels/split_v4.csv, split == dev);
the held-out test half is scored once, after all revisions. The original rules in src/features.py are
unchanged and remain the default, so every existing output can be reproduced. Choose a rule set with
`binary_rules("v2")` (current) or `binary_rules("v3")`.

Changed features (criteria: data/labels/标注指南.md, section 3 table and section 4 decisions). Every
added pattern is a general disclosure phrasing, not a single filing's wording:
- incident_response_plan: an established response process also counts when it is not titled
  "incident response plan": "incident response and escalation process", "incident response, disaster
  recovery ... plans", incident management teams/processes, "procedures/protocols to respond to", response
  playbooks, and escalation *of incidents*. Drills alone are not matched (guide section 4).
- cyber_insurance: named cyber / information-security / cyber-liability insurance counts unless the
  sentence is hypothetical or negative; a looser "insurance ... cyber" sentence counts only with a holding
  verb or possessive ("we maintain", "our ... insurance"). "Insurance business/company/..." (the firm's
  industry) is ignored. Plain "insurance may not be sufficient" without holding is still n.
- cert_cissp_cism: the spelled-out certificate names also count.
- board_tech_committee: a technology / cybersecurity / security / innovation committee (or subcommittee)
  counts only when the text right around it ties it to the board, and not when it is described as
  internal, management, steering, working or executive.
Step 3 (same day, same dev-only rule):
- vendor_risk_program: needs an action toward suppliers in the same sentence (diligence, questionnaires,
  contract terms, assessing / reviewing / monitoring / vetting them, requiring them to do something,
  tracking incidents at them). Third parties assessing the company and purpose-only wording ("designed
  to oversee and identify ...") no longer count.
- freq_quarterly / freq_annual: the frequency must be in a sentence about the board or a board committee
  receiving updates; Form 10-K/10-Q names, annual meetings, training and testing are ignored and
  management bodies (steering / management / operating committees, councils) are stripped first.
  freq_annual also counts quarterly board briefings and "throughout the year" (guide).
- tabletop: also simulated incidents/scenarios, "exercises simulating", and exercises/drills for
  incident preparedness or responding; phishing simulations and "may conduct" excluded.
Step 4a: lead_role / reports_to (see the functions). Step 4b (dev + targeted rare-feature sample):
- board_governance_committee: the board's nominating / corporate governance committee, in a sentence about
  overseeing cybersecurity; management "... Security Governance Committee" and nominee-expertise
  sentences excluded.
- no_material_effect_statement: a negation governing "materially affect / material impact / material
  incident" in a sentence about cyber threats or incidents; "no assurance", "may not" etc. excluded.
- prior_incident_mentioned: the company says it has experienced / been the target of incidents or attacks
  (also "previously identified incidents", "incidents that we have experienced"); hypotheticals,
  "companies like us", other parties' incidents and "no previous incidents" excluded.
"""
import re

from .features import BINARY as BINARY_V2

_SENT = re.compile(r"(?<=[.;])\s+")


def _sentences(text):
    return _SENT.split(re.sub(r"\s+", " ", text))


_DOCS = r"(?:plans?|polic(?:y|ies)|programs?|process(?:es)?|procedures?|playbooks?|frameworks?|protocols?)"

# ---- incident_response_plan -------------------------------------------------------------------------
IR_PLAN = re.compile(
    rf"incident\s+response(?:\s+and\s+\w+)?\s+(?:{_DOCS}|teams?|capabilit(?:y|ies))|"
    r"incident\s+response,[^.;]{0,60}\bplans\b|"
    rf"(?:cyber\s*security|security|cyber)\s+incident\s+(?:response|management|escalation)\s+{_DOCS}|"
    rf"incident\s+(?:management|escalation|handling)\s+(?:{_DOCS}|teams?)|"
    r"(?:response|recovery)\s+playbooks?|"
    r"(?:plans?|polic(?:y|ies)|procedures?|protocols?|process(?:es)?)\s+(?:in\s+place\s+)?(?:to|for)\s+"
    r"respond(?:ing)?\s+to|"
    r"escalat\w+\s+(?:of\s+)?(?:the\s+|such\s+|any\s+|potential\s+|material\s+|significant\s+)*"
    r"(?:cyber\s*security\s+|security\s+)?incidents?|"
    r"(?:cyber\s*security|security)\s+incidents?\s+(?:are|is|will\s+be|must\s+be)\s+(?:promptly\s+)?escalated",
    re.I)

# ---- cyber_insurance -----------------------------------------------------------------------------
INS_INDUSTRY = re.compile(r"insurance\s+(?:business(?:es)?|compan(?:y|ies)|subsidiar\w*|operations?|segments?|"
                          r"carriers?|products?|customers?|clients?|industry|regulators?|policyholders?)", re.I)
INS_NAMED = re.compile(r"(?:cyber(?:\s*security)?|information\s+security|data\s+breach|network\s+security)"
                       r"(?:[\s-]+(?:risk|liability|security))?\s+insurance", re.I)
INS_LOOSE = re.compile(r"insurance[^.;]{0,100}\bcyber|\bcyber[^.;]{0,60}insurance", re.I)
INS_HYPO = re.compile(r"\b(?:may|might|could)\s+not\b|insufficient|not\s+be\s+(?:sufficient|adequate)|"
                      r"\bif\s+(?:we|the\s+company)\b", re.I)
INS_DENY = re.compile(r"\b(?:do|does|did)\s+not\s+(?:currently\s+)?(?:maintain|carry|have|hold|purchase)\b|"
                      r"\bno\s+(?:cyber\w*\s+)?insurance", re.I)
INS_HOLD = re.compile(r"\b(?:we|the\s+company|it)\s+(?:also\s+|currently\s+)?(?:maintain|carr(?:y|ies)|have|has|hold|"
                      r"purchase|procure|obtain)\w*\b|\b(?:our|its)\s+(?:\w+\s+){0,3}insurance", re.I)


def _cyber_insurance(text):
    for s in _sentences(text):
        s = INS_INDUSTRY.sub(" ", s)
        if INS_DENY.search(s):
            continue
        if INS_NAMED.search(s) and (not INS_HYPO.search(s) or INS_HOLD.search(s)):
            return True
        if INS_LOOSE.search(s) and INS_HOLD.search(s):
            return True
    return False


# ---- cert_cissp_cism -----------------------------------------------------------------------------
CERT = re.compile(
    r"\bCISSP\b|\bCISM\b|"
    r"certified\s+information\s+systems?\s+security\s+professional|"
    r"certified\s+information\s+security\s+manager", re.I)

# ---- board_tech_committee ------------------------------------------------------------------------
TECH_COMM = re.compile(
    r"(?:technology|cyber\s*security|information\s+technology|innovation|security|digital)"
    r"(?:\s+(?:and|&)\s+\w+){0,2}\s+(?:sub-?)?committee", re.I)
BOARD_TIE = re.compile(
    r"(?:sub-?)?committee\s+of\s+(?:the\s+|our\s+|its\s+)?(?:board|audit\s+committee)|"
    r"\bboard(?:'s|’s)?\b|\bdirectors\b", re.I)
MGMT_COMM = re.compile(r"\b(?:internal|steering|management|working|executive|operating|council)\b|"
                       r"(?:comprised|composed|consisting)\s+of\s+(?:members\s+of\s+)?(?:senior\s+)?"
                       r"(?:management|executives|leaders|employees)", re.I)


def _board_tech(text):
    for s in _sentences(text):
        for m in TECH_COMM.finditer(s):
            near = s[max(0, m.start() - 80): m.end() + 60]
            if MGMT_COMM.search(s[max(0, m.start() - 30): m.end() + 60]):
                continue
            if BOARD_TIE.search(near):
                return True
    return False


# ---- vendor_risk_program -------------------------------------------------------------------------
# Quick20 / guide section 4: y needs at least one action the company takes toward its suppliers
# (due diligence, questionnaires, contract requirements, assessing or monitoring them, reviewing their
# SOC reports, tracking incidents at them). Third parties that assess or test the company, and the
# boilerplate "processes to oversee and identify risks associated with third parties", do not count.
_SUP = r"(?:third\s*[-\s]\s*part(?:y|ies)(?:\s+(?:vendors?|suppliers?|service\s+providers?|partners?))?|" \
       r"vendors?|suppliers?|(?:outside\s+|external\s+)?service\s+providers?|outsourc\w+\s+providers?)"
VEND_STRONG = re.compile(
    r"\bdiligence|questionnaires?|contract(?:ual(?:ly)?|s)?\s+(?:\w+\s+){0,3}(?:requirements?|terms|provisions|"
    r"obligations|clauses|safeguards|standards|protections|commitments|arrangements)|right\s+to\s+audit|"
    r"SOC\s*[12]\b|SOC\s+(?:1|2|two)\s+reports?|attestations?|on-?board\w*|security\s+ratings?|risk[-\s]tier\w*|"
    r"\bvetting\b|\bscrutiny\b|\bselection\b|qualification", re.I)
_OBJ = r"(?:the\s+|each\s+|all\s+|certain\s+|key\s+|new\s+|critical\s+|significant\s+|potential\s+|such\s+|those\s+|" \
       r"our\s+|its\s+|their\s+)*"
_ABOUT = r"(?:(?:cyber\s*security|cyber|security|information\s+security|privacy|data\s+privacy|data\s+protection)" \
         r"(?:\s+and\s+\w+)?\s+)?(?:(?:threat\s+)?(?:risks?|controls?|practices|posture|programs?|threats)\s+" \
         r"(?:of|for|posed\s+by|presented\s+by|from|associated\s+with|related\s+to|arising\s+from)\s+" \
         r"(?:our\s+|the\s+|such\s+|certain\s+|key\s+|(?:the\s+|our\s+)?use\s+of\s+)*)?"
VEND_ACT = re.compile(
    rf"(?:assess|evaluat|review|monitor|audit|vet|screen|qualif|manag|tier|categoriz|classif|oversee|oversight\s+of)"
    rf"\w*\s+{_OBJ}{_ABOUT}{_SUP}|"
    rf"(?:assessments?|reviews?|evaluations?|audits?)\s+(?:of|on)\s+[^.;]{{0,40}}{_SUP}|"
    rf"(?:vendor|supplier|service\s+provider)\s+(?:cyber\s*security\s+|security\s+|cyber\s+)?(?:risk\s+)?"
    rf"(?:assessments?|reviews?|evaluations?|audits?)", re.I)
VEND_PURPOSE = re.compile(r"(?:designed|intended|aim(?:ed|s)?|meant)\s+to\s+(?:\w+\s+){0,4}$", re.I)
VEND_REQ = re.compile(
    rf"{_SUP}[^.;]{{0,80}}(?:are|is|must|will\s+be)\s+(?:also\s+)?(?:required|subject(?:ed)?|expected|obligated)\s+to\s+"
    r"[^.;]{0,60}(?:assess|review|diligence|questionnaire|contract|audit|monitor|safeguard|scrutiny|security\s+"
    r"(?:measures|controls|standards|requirements)|notify|report)|"
    rf"{_SUP}[^.;]{{0,40}}(?:are|is)\s+(?:\w+\s+)?(?:reviewed|assessed|evaluated|screened|vetted|monitored|audited)|"
    rf"requir\w*\s+(?:that\s+)?[^.;]{{0,30}}{_SUP}[^.;]{{0,60}}\s+to\s+", re.I)
_INC = r"(?:(?:cyber\s*security|cyber|security)\s+)?(?:incidents?|breach(?:es)?|breach\s+events?)"
VEND_INCIDENT = re.compile(
    rf"(?:track|log|monitor|manag|communicat|remediat|respond|resolv|detect|identif|mitigat|assess)\w*[^.;]{{0,80}}"
    rf"{_INC}[^.;]{{0,30}}(?:at|across|involving|affecting|impacting|of|associated\s+with|arising\s+from|"
    rf"experienced\s+by|with\s+respect\s+to)\s+[^.;]{{0,60}}{_SUP}|"
    rf"{_INC}\s+(?:at|with\s+respect\s+to|involving)\s+(?:a\s+|an\s+|our\s+)?{_SUP}[^.;]{{0,120}}(?:communicat|track|"
    rf"log|remediat|notif|manag|respond)|"
    rf"{_SUP}\s+{_INC}[^.;]{{0,80}}(?:identif|mitigat|manag|respond|remediat|communicat|track)", re.I)
SUP_RE = re.compile(_SUP, re.I)
_ABBR = re.compile(r"\b(Inc|Corp|Co|Ltd|No|U\.S|L\.P|LLC|Jr|Sr)\.", re.I)


def _vendor(text):
    for s in _sentences(_ABBR.sub(r"\1", text)):
        if not SUP_RE.search(s):
            continue
        if VEND_REQ.search(s) or VEND_STRONG.search(s):
            return True
        for rx in (VEND_ACT, VEND_INCIDENT):  # "processes designed to assess ..." states a purpose, not an action
            for m in rx.finditer(s):
                if not VEND_PURPOSE.search(s[max(0, m.start() - 40): m.start()]):
                    return True
    return False


# ---- freq_annual / freq_quarterly ----------------------------------------------------------------
# Both mean the board or a board committee hears about cybersecurity at that frequency (guide table).
# The frequency word must sit in a sentence that names the board/committee; "Annual Report on Form
# 10-K", "annual meeting of stockholders", annual training/testing/budgets do not count by themselves.
_BOARD = r"\b(?:board|committee|directors)\b"
ANNUAL = re.compile(r"\bannual(?:ly)?\b|at\s+least\s+(?:once\s+)?(?:a|per|each|every)\s+year|"
                    r"(?:once|twice|two\s+times)\s+(?:a|per|each|every)\s+year|each\s+year|every\s+year|"
                    r"yearly|at\s+least\s+(?:once\s+|twice\s+)?annually|semi-?annual(?:ly)?", re.I)
ANNUAL_NOT = re.compile(r"annual\s+report(?:\s+on\s+form)?|form\s+10-?k|annual\s+(?:meeting\s+of\s+(?:stock|share)"
                        r"holders|shareholders|stockholders|proxy|incentive|bonus|budget|revenue|sales)", re.I)
QUARTER = re.compile(r"\bquarterly\b|each\s+quarter|every\s+quarter|(?:four|4)\s+times\s+(?:a|per|each)\s+year|"
                     r"\bmonthly\b|each\s+month|every\s+month|at\s+(?:each|every)\s+(?:regular(?:ly)?\s+)?"
                     r"(?:scheduled\s+)?quarterly", re.I)
QUARTER_NOT = re.compile(r"quarterly\s+reports?\s+on\s+form\s+10-?q|form\s+10-?q|quarterly\s+(?:earnings|results|"
                         r"dividends?|filings?)", re.I)
ANNUAL_EXTRA = re.compile(r"throughout\s+the\s+year|during\s+the\s+year|over\s+the\s+course\s+of\s+the\s+year", re.I)
BRIEF = re.compile(r"brief|report|updat|present|review|inform|meet|discuss|receiv|provid|apprise", re.I)
# management bodies that are not the board: "Technology Steering Committee", "Operational Risk Committee", councils
MGMT_BODY = re.compile(r"(?:steering|management|operating|operational|working|disclosure)(?:\s+[\w&-]+){0,2}\s+"
                       r"committee|\bcouncil\b", re.I)


def _freq(text, freq, freq_not):
    for s in _sentences(text):
        clean = MGMT_BODY.sub(" ", freq_not.sub(" ", s))
        if freq.search(clean) and re.search(_BOARD, clean, re.I) and BRIEF.search(clean):
            return True
    return False


def _freq_annual(text):
    # guide: a quarterly board briefing also satisfies "at least once a year"
    return _freq(text, ANNUAL, ANNUAL_NOT) or _freq(text, QUARTER, QUARTER_NOT) or _freq(text, ANNUAL_EXTRA, ANNUAL_NOT)


# ---- tabletop -------------------------------------------------------------------------------------
# Guide: a drill/simulation that was carried out to test incident response; phishing simulations,
# plain business-continuity tests and "may conduct" do not count.
TABLETOP = re.compile(
    r"table[\s-]?top|"
    r"(?:incident\s+response|cyber\s*(?:security)?|crisis|breach|ransomware|incident)\s+(?:\w+\s+){0,2}"
    r"(?:exercises?|simulations?|drills?|war[\s-]?gam\w*)|"
    r"(?:exercises?|simulations?|drills?)\s+(?:\w+\s+){0,6}(?:test|evaluat|assess|practic|rehears|validat)\w*\s+"
    r"(?:\w+\s+){0,4}(?:incident\s+)?(?:response|readiness|preparedness)|"
    r"(?:simulat\w+|test\w*)\s+(?:\w+\s+){0,3}(?:response\s+to\s+(?:a\s+)?(?:cyber\s*(?:security)?\s+)?"
    r"(?:incident|attack|breach)|(?:cyber\s*(?:security)?\s+)?(?:incident|attack|breach)\s+scenarios?)|"
    r"simulated\s+(?:\w+\s+){0,2}(?:incidents?|attacks?|breach\w*|scenarios?|exercises?|events?)|"
    r"exercises?\s+simulating|"
    r"(?:exercises?|simulations?|drills?)\b[^.;]{0,60}(?:preparedness|readiness|respond(?:ing)?\s+to)", re.I)
TABLETOP_NOT = re.compile(r"phishing\s+(?:\w+\s+){0,2}(?:simulations?|exercises?|tests?)|simulated\s+phishing\s+\w+|"
                          r"\b(?:may|might|could)\s+(?:also\s+)?(?:conduct|perform|include)", re.I)


def _tabletop(text):
    for s in _sentences(text):
        if TABLETOP.search(TABLETOP_NOT.sub(" ", s)) and not re.search(r"\b(?:may|might|could)\s+(?:also\s+)?"
                                                                       r"(?:conduct|perform|include)", s, re.I):
            return True
    return False


# ---- board_governance_committee (step 4b) ---------------------------------------------------------
# Guide: the board's nominating / governance committee oversees cybersecurity. Management bodies called
# "(Information) Security Governance Committee", "Cyber Governance Committee", "AI Governance Committee"
# are not it, and a nominating committee that only weighs cyber expertise of nominees is not oversight.
GOV_COMM = re.compile(
    r"(?<!security\s)(?<!cyber\s)(?<!cybersecurity\s)(?<!technology\s)(?<!data\s)(?<!ai\s)(?<!risk\s)(?<!incident\s)"
    r"(?<!information\s)(?<!it\s)(?<!privacy\s)"
    r"\b(?:nominating|nomination|corporate\s+governance|governance)(?:\s*(?:,|and|&)\s*(?:corporate\s+)?[\w-]+){0,3}"
    r"\s+committee", re.I)
GOV_MGMT = re.compile(r"(?:security|cyber\w*|technology|data|ai|risk|incident|privacy|information|it)\s+"
                      r"(?:\w+\s+){0,2}governance\s+committee", re.I)
GOV_OVERSIGHT = re.compile(r"overs(?:ee|ees|eeing|ight|aw)|responsib|review|monitor|charged\s+with|delegat|"
                           r"assist(?:s|ing)?\s+the\s+board", re.I)
GOV_TOPIC = re.compile(r"cyber|information\s+security|data\s+(?:security|protection|privacy)|information\s+technology|"
                       r"technology\s+risk", re.I)


def _gov_committee(text):
    for s in _sentences(text):
        for m in GOV_COMM.finditer(s):
            if GOV_MGMT.search(s[max(0, m.start() - 40): m.end()]):
                continue
            if GOV_TOPIC.search(s) and GOV_OVERSIGHT.search(s) and not re.search(r"nominee|candidate|director\s+"
                                                                                  r"(?:skills|qualifications)", s, re.I):
                return True
    return False


# ---- no_material_effect_statement (step 4b) ------------------------------------------------------
# The SEC Item 106(b)(2) statement: no cyber threat/incident has materially affected the company. A
# negation must govern the "materially affect / material impact" phrase; "reasonably likely to
# materially affect us" with no negation, "no assurance that ...", and hypotheticals do not count.
MAT_PHRASE = re.compile(r"material(?:ly)?\s+(?:affect|impact|effect)\w*|material\s+(?:adverse\s+)?(?:effect|impact)|"
                        r"material\s+(?:cyber\s*security\s+|security\s+|cyber\s+)?(?:incidents?|breach\w*)|"
                        r"(?:been\s+)?determined\s+to\s+be\s+material", re.I)
MAT_NEG = re.compile(r"\bnot\b|\bno\b|\bnone\b|\bnever\b|n't\b|\bwithout\b", re.I)
MAT_NOT_STATEMENT = re.compile(r"no\s+assurance|cannot\s+(?:assure|guarantee|be\s+certain)|not\s+(?:guarantee|assure)|"
                               r"no\s+guarantee|cannot\s+be\s+predicted|not\s+be\s+able|may\s+not|could\s+not|might\s+not|"
                               r"will\s+not|would\s+not|not\s+(?:be\s+)?(?:sufficient|adequate)|"
                               r"determined\s+not\s+to\s+be\s+material|not\s+to\s+be\s+material|"
                               r"whether\s+(?:or\s+not\s+)?(?:an?\s+)?(?:\w+\s+){0,3}(?:is|was)\s+material", re.I)
MAT_SUBJECT = re.compile(r"cyber|security|threat|incident|attack|breach|intrusion", re.I)


def _no_material(text):
    for s in _sentences(text):
        if not MAT_SUBJECT.search(s):
            continue
        for m in MAT_PHRASE.finditer(s):
            window = s[max(0, m.start() - 220): m.start()]
            neg = list(MAT_NEG.finditer(window))
            if not neg:
                continue
            seg = window[neg[-1].start():] + m.group(0)
            if MAT_NOT_STATEMENT.search(seg) or MAT_NOT_STATEMENT.search(window[neg[-1].start() - 15 if neg[-1].start() >= 15 else 0:]):
                continue
            return True
    return False


# ---- prior_incident_mentioned (step 4b) -----------------------------------------------------------
# The company says it has actually experienced a cyber incident / attack (any size). Hypotheticals,
# incidents of others (suppliers, dealers, "companies like us"), and process wording about "identified
# incidents" do not count.
PRIOR = re.compile(
    r"\b(?:we|the\s+company|[A-Z][\w&.-]+)(?:\s*,[^.;]{0,100},)?\s+(?:have|has|had)\s*,?\s+(?:previously\s+|in\s+the\s+past\s+|"
    r"from\s+time\s+to\s+time\s*,?\s+|also\s+|periodically\s+)?(?:experienced|been\s+(?:and\s+will\s+continue\s+to\s+be\s+)?"
    r"(?:the\s+)?(?:subject|target|victim)\w*\s+(?:of|to)|encountered|"
    r"faced|suffered|detected|identified)\s*,?\s+(?:and\s+(?:may|will|expect\w*)[^,.;]{0,40}\s+)?[^.;]{0,120}?"
    r"(?:cyber\s*(?:security)?|security|ransomware|phishing|malware)?\s*(?:incidents?|attacks?|breach\w*|intrusions?|"
    r"events?|threats?|attempts?)|"
    r"\b(?:we|the\s+company)\s+(?:experienced|were\s+(?:the\s+)?(?:subject|target|victim)\w*\s+(?:of|to)|suffered|detected|"
    r"identified|encountered)\s+(?:a|an|certain|several|multiple|two|three)\s+[^.;]{0,60}(?:incidents?|attacks?|breach\w*|"
    r"intrusions?)|"
    r"(?:past|previous|prior|recent)\s+(?:cyber\s*(?:security)?\s+)?(?:incidents?|attacks?|breach\w*)\s+(?:did|have|has|"
    r"had|were|was)\b|"
    r"(?:these|such|the)\s+(?:cyber\s*(?:security)?\s+)?incidents\s+have\s+not\s+had|"
    r"(?:although|while|despite|even\s+though)\s+we\s+have\s+(?:experienced|been\s+subject)|"
    r"previously\s+identified\s+(?:cyber\s*(?:security)?\s+)?incidents|"
    r"(?:incidents?|attacks?|breach\w*)\s+(?:that|which)\s+(?:we\s+have\s+experienced|have\s+occurred\s+(?:within|at|in)\s+"
    r"(?:the|our)\s+company)|"
    r"(?:our|its)\s+(?:systems|networks)\s+(?:are|have\s+been)\s+(?:regularly|frequently|routinely|constantly|continuously)\s+"
    r"(?:targeted|attacked)|"
    r"incurred\s+(?:\w+\s+){0,3}(?:from|in\s+connection\s+with|as\s+a\s+result\s+of)\s+(?:cyber\s*(?:security)?\s+)?incidents|"
    r"\b(?:actual|real)\s+(?:cyber\s*(?:security)?\s+)?(?:incidents|events)\b", re.I)
PRIOR_NOT = re.compile(r"\b(?:may|might|could|would|if|whether|potential(?:ly)?|attempted|any\s+such|in\s+the\s+event)\b|"
                       r"\bnot\s+(?:experienced|been|identified|encountered|aware)|\blike\s+us\b|\bno\s+(?:previous|prior|past)\b|"
                       r"identified\s+(?:third|vendors|providers|firms|partners)|"
                       r"\bno\s+(?:material\s+|significant\s+|known\s+)?(?:cyber|security|incidents?|breach)|"
                       r"(?:suppliers?|vendors?|dealers?|customers?|third\s+parties|companies|peers|others)\s+(?:have|has)\s+"
                       r"(?:experienced|been)", re.I)


def _prior_incident(text):
    for s in _sentences(text):
        for m in PRIOR.finditer(s):
            ctx = s[max(0, m.start() - 60): m.end()]
            # wording that itself says an incident happened ("incidents that we have experienced",
            # "previously identified incidents") stands even inside a "no material effect" sentence
            definite = re.search(r"that\s+we\s+have\s+experienced|previously\s+identified|incurred|\bactual\b|\breal\b",
                                 m.group(0), re.I)
            if PRIOR_NOT.search(ctx) and not definite and not re.search(
                    r"(?:although|while|despite|even\s+though)\s+we\s+have|have\s+experienced[^.;]{0,40}and\s+"
                    r"(?:may|will|expect|are\s+likely)", ctx, re.I):
                continue
            return True
    return False


# ---- lead_role / reports_to (step 4a) ---------------------------------------------------------------
# Guide: lead_role = the person who runs day-to-day cybersecurity ("led by", "responsible for", "manages"),
# not the most senior title in the text; when two different roles are named as joint leads, the guide
# codes Other/Unspecified. reports_to = that person's organisational superior ("reports to", "under the
# direction of"); briefings to the board or a committee are not a reporting line, and in an inverted
# sentence ("Reporting to the CSO are the CISOs") the line runs the other way.
from .features import ROLE_PATTERNS, lead_role as lead_role_v2  # noqa: E402

_SEC = r"(?:global\s+|enterprise\s+|corporate\s+|it\s+|information\s+technology\s+)?(?:information\s+|cyber\s*|it\s+)?security"
_RANK = r"(?:head|(?:senior\s+|executive\s+|group\s+)?vice\s+president|\bS?E?VP\b|(?:senior\s+)?director|manager|leader|lead)"
ROLES_V3 = [
    ("CISO", r"chief\s+information\s+security\s+officer|\bCISO\b|chief\s+security\s+and\s+information\s+security\s+officer|\bCSISO\b"),
    ("CSO", r"chief\s+security\s+officer|\bCSO\b|\bGCSO\b"),
    ("CIO", r"chief\s+information(?:\s+(?:and|&)\s+[\w-]+)?\s+officer|chief\s+information\s+technology\s+officer|\bCIO\b|\bCIIO\b|\bCIOO\b|\bCDIO\b"),
    ("CTO", r"chief\s+technology(?:\s+(?:and|&)\s+[\w-]+)?\s+officer|\bCTO\b"),
    ("CDO", r"chief\s+digital(?:\s+(?:and|&)\s+\w+)?\s+officer|chief\s+data(?:\s+(?:and|&)\s+\w+)?\s+officer"),
    ("Security VP/Director", rf"{_RANK}\s*,?\s+(?:of\s+|for\s+)?(?:\w+\s+){{0,2}}?{_SEC}|"
                             rf"{_SEC}\s+(?:and\s+\w+\s+)?{_RANK}|information\s+security\s+officer|"
                             r"(?:director|head|vice\s+president|\bVP\b)\s*,?\s+(?:of\s+)?cyber\s*security"),
    ("IT VP/Director", rf"{_RANK}\s*,?\s+(?:of\s+|for\s+)?(?:global\s+|corporate\s+)?(?:information\s+technology|"
                       r"information\s+systems|\bIT\b|technology|infrastructure)|"
                       rf"(?:\bIT\b|information\s+technology|information\s+systems(?:\s+\w+)?|technology)\s+{_RANK}"),
]
ROLES_V3_RE = [(n, re.compile(p, re.I)) for n, p in ROLES_V3]
LEAD_CUE = re.compile(r"\bled\s+by\b|\bleads?\b|\bleading\b|\bheads?\b|\bheaded\s+by\b|responsib\w+|\bmanag(?:es|ed\s+by)\b|"
                      r"\boversees\b|\bdirect(?:s|ed\s+by)\b|\bunder\s+the\s+(?:direction|leadership)\s+of\b|"
                      r"\bcharged\s+with\b|accountab\w+|\bin\s+charge\b|\bruns\b", re.I)
TOPIC = re.compile(r"cyber|security", re.I)
# a role that is only the object of a reporting/briefing clause is not a leader candidate
OBJECT_BEFORE = re.compile(r"(?:\breports?\s+(?:\w+\s+){0,3}(?:to|into)|\bto|\bwith|\bfrom|\bdirection\s+of|"
                           r"\bsupervision\s+of)\s+(?:the\s+|our\s+|its\s+|the\s+company's\s+|\w+'s\s+)?$", re.I)


def role_mentions(s):
    """[(start, end, category)] for every role title in a sentence; a span is given to the first category
    (in ROLES_V3 order) that claims it."""
    out, taken = [], []
    for name, r in ROLES_V3_RE:
        for m in r.finditer(s):
            if any(m.start() < e and b < m.end() for b, e in taken):
                continue
            taken.append((m.start(), m.end()))
            out.append((m.start(), m.end(), name))
    return sorted(out)


def lead_role(text):
    counts = {}
    for s in _sentences(text):
        if not (LEAD_CUE.search(s) and TOPIC.search(s)):
            continue
        seen = set()
        for b, e, name in role_mentions(s):
            if OBJECT_BEFORE.search(s[max(0, b - 40): b]):
                continue
            seen.add(name)
        for name in seen:
            counts[name] = counts.get(name, 0) + 1
    if counts:
        ranked = sorted(counts.items(), key=lambda kv: -kv[1])
        if len(ranked) > 1 and ranked[0][1] == ranked[1][1]:
            # two roles named equally often as leads: CISO still wins if present (most specific),
            # otherwise the guide treats it as joint leadership
            tied = {n for n, c in ranked if c == ranked[0][1]}
            return "CISO" if "CISO" in tied else "Other/Unspecified"
        return ranked[0][0]
    return lead_role_v2(text)


TARGETS_V3 = [
    ("CEO", r"chief\s+executive\b|\bCEO\b|(?<!vice\s)\bpresident\s+and\s+chief\s+executive"),
    ("CFO", r"chief\s+financial\b|\bCFO\b|president\s+and\s+chief\s+financial"),
    ("COO", r"chief\s+operat\w+\b|\bCOO\b"),
    ("CIO", ROLES_V3[2][1]),
    ("CSO", ROLES_V3[1][1]),
    ("CTO", ROLES_V3[3][1]),
    ("CDO", ROLES_V3[4][1]),
    ("CRO", r"chief\s+risk\b|\bCRO\b"),
    ("Legal", r"general\s+counsel|chief\s+legal\b|legal\s+officer|\bCLO\b"),
    ("CISO", ROLES_V3[0][1]),
    ("Other executive", r"chief\s+[\w-]+(?:\s+(?:and\s+|&\s+)?[\w-]+){0,3}\s+officer|(?:senior\s+|executive\s+)?vice\s+president|"
                        r"\bS?E?VP\b|executive\s+(?:leadership\s+)?team|"
                        r"head\s+of\s+[\w\s&]{3,40}|\b\w+\s+(?:transformation\s+)?leader\b|\bpresident\b"),
]
TARGETS_V3_RE = [(n, re.compile(p, re.I)) for n, p in TARGETS_V3]
REPORT_LINE = re.compile(r"(?:\breport(?:s|ing)?\s+(?:directly\s+|administratively\s+|functionally\s+|ultimately\s+|"
                         r"primarily\s+|operationally\s+)?(?:to|into)|\bunder\s+the\s+(?:direction|supervision)\s+of|"
                         r"(?:is\s+)?a\s+direct\s+report\s+(?:to|of))\s+(?:the\s+|our\s+|its\s+|the\s+company's\s+|\w+'s\s+)?",
                         re.I)
BOARDISH = re.compile(r"^(?:\w+\s+){0,3}(?:board|committee|directors|council)\b", re.I)
INVERTED = re.compile(r"^reporting\b", re.I)


def _target(span):
    """Category of the role named at the start of `span` (a title, up to a comma / 'who' / clause end)."""
    title = re.split(r",|\bwho\b|\bwhich\b|\band\s+(?:has|is|provides|meets)\b|\(|;", span, maxsplit=1)[0][:90]
    hits = [(r.search(title).start(), n) for n, r in TARGETS_V3_RE if r.search(title)]
    specific = [h for h in hits if h[1] != "Other executive"]
    if specific:
        return min(specific)[1]
    return "Other executive" if hits else None


def reports_to(text):
    leader = lead_role(text)
    for s in _sentences(text):
        roles = role_mentions(s)
        for m in REPORT_LINE.finditer(s):
            if BOARDISH.search(s[m.end(): m.end() + 60]):
                continue  # briefing a board / committee is not a reporting line
            if re.search(r"report(?:s|ing)?\s+on\b", s[m.start(): m.end()], re.I):
                continue
            tgt = _target(s[m.end(): m.end() + 120])
            if tgt is None:
                continue
            if INVERTED.search(s[m.start():]) and re.search(r"\b(?:are|is)\b", s[m.end(): m.end() + 80]):
                # "Reporting to our CSO are the CISOs": the CISOs report to the CSO
                if leader != tgt:
                    return tgt
                continue
            before = [r for r in roles if r[1] <= m.start()]
            near = {r[2] for r in before if r[1] >= m.start() - 60}  # compound titles: "CISO & CTO, who reports"
            subj = before[-1][2] if before else None
            if subj is not None and subj != leader and leader not in near and leader != "Other/Unspecified":
                continue  # someone else's reporting line ("the CTO, who reports to the CFO")
            body = re.search(r"\b(?:committee|council|team|group|department|function|office)\b[^,.;]{0,60}$", s[:m.start()], re.I)
            if body and not [r for r in before if r[0] > body.start()]:
                continue  # a committee or team reports somewhere, not the security leader
            if tgt == leader:
                continue
            return tgt
    return "Unspecified"


# ---- assemble -------------------------------------------------------------------------------------
_V3_FUNCS = {
    "incident_response_plan": lambda t: bool(IR_PLAN.search(t)),
    "cyber_insurance": _cyber_insurance,
    "cert_cissp_cism": lambda t: bool(CERT.search(t)),
    "board_tech_committee": _board_tech,
    "vendor_risk_program": _vendor,
    "freq_annual": _freq_annual,
    "freq_quarterly": lambda t: _freq(t, QUARTER, QUARTER_NOT),
    "tabletop": _tabletop,
    "board_governance_committee": _gov_committee,
    "no_material_effect_statement": _no_material,
    "prior_incident_mentioned": _prior_incident,
}
_V2_RE = {k: re.compile(v, re.I) for k, v in BINARY_V2.items()}


def binary_rules(version="v2"):
    """Return {feature: callable(text) -> bool} for rule set v2 (src/features.py) or v3 (this module)."""
    funcs = {k: (lambda r: (lambda t: bool(r.search(t))))(r) for k, r in _V2_RE.items()}
    if version == "v3":
        funcs.update(_V3_FUNCS)
    elif version != "v2":
        raise ValueError(version)
    return funcs


def code_binary(text, version="v2"):
    return {k: f(text) for k, f in binary_rules(version).items()}
