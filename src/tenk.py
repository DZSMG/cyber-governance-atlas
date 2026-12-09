"""Extract Item 1C and Inline XBRL cybersecurity facts from annual filings."""
import re
import warnings

import pandas as pd
from bs4 import BeautifulSoup, XMLParsedAsHTMLWarning

from .config import INTERIM, ITEM1C_FIRST_FYE, cohort_of

warnings.filterwarnings("ignore", category=XMLParsedAsHTMLWarning)

SEP = r"[\s\.\:\|\-–— ]*"
START_RE = re.compile(r"item\s*1\s*c\b" + SEP + r"cyber\s*-?\s*security", re.I)
END_RES = [
    re.compile(r"item\s*2\b" + SEP + r"(?:description\s+of\s+)?propert", re.I),
    re.compile(r"item\s*2\b" + SEP + r"[A-Z]", re.I),
    re.compile(r"item\s*3\b" + SEP + r"legal\s+proceedings", re.I),
]
START_16K = re.compile(r"item\s*16\s*k\b" + SEP + r"cyber\s*-?\s*security", re.I)
END_16K = [
    re.compile(r"part\s*iii\b", re.I),
    re.compile(r"item\s*17\b" + SEP + r"financial\s+statements", re.I),
    re.compile(r"item\s*18\b" + SEP + r"financial\s+statements", re.I),
]
MIN_WORDS = 60
MAX_WORDS = 15000
FALLBACK_WORDS = 2500


def _soup(html):
    return BeautifulSoup(html, "lxml")


def html_to_text(html):
    soup = _soup(html)
    for t in soup(["script", "style", "ix:header"]):
        t.decompose()
    for t in soup.find_all(style=re.compile(r"display\s*:\s*none", re.I)):
        t.decompose()
    text = soup.get_text("\n")
    text = text.replace(" ", " ").replace("’", "'")
    text = re.sub(r"[ \t\r\f\v]+", " ", text)
    text = re.sub(r"\n\s*\n+", "\n\n", text)
    return text.strip()


def _words(s):
    return len(s.split())


_OPEN_QUOTES = "“\"‘'(["
_CYBER = re.compile(r"cyber|information\s+security|security\s+incident", re.I)
MIN_CYBER_PER_1K = 12.0
MIN_CYBER_FALLBACK = 3.0
_PART_PREFIX = re.compile(r"part\s+i[\s,\.\-–—:|]*", re.I)


def _is_heading(text, s):
    """True when a match starts its own line and is not a quoted cross-reference.

    Cross-references look like: see "Item 1C. Cybersecurity" or see Part I, Item 1C.
    Some filings break the line after the opening quote, so also check the previous
    non-blank character.
    """
    line_start = text.rfind("\n", 0, s) + 1
    prefix = text[line_start:s].strip(" \t\xa0")
    if prefix and not _PART_PREFIX.fullmatch(prefix):
        return False
    j = line_start - 1
    while j >= 0 and text[j].isspace():
        j -= 1
    return j < 0 or text[j] not in _OPEN_QUOTES


def _cyber_density(seg):
    n = _words(seg)
    return 1000 * len(_CYBER.findall(seg)) / n if n else 0.0


def extract_item1c(text, start_re=START_RE, end_res=END_RES):
    """Select the longest bounded section, skipping short table-of-contents entries.
    Use a capped excerpt only when the final heading has no closing marker.

    Pass 1 uses only heading-like matches, so cross-references inside Item 1A or MD&A
    neither start a section nor cut a real one short; a candidate over 300 words must also
    read like Item 1C (>= 12 cyber terms per 1,000 words; real sections have a median near 45).
    Pass 2 is the original rule over every match, and only drops candidates with almost no
    cyber vocabulary (< 3 per 1,000)."""
    starts = [m.start() for m in start_re.finditer(text)]
    if not starts:
        return "", "not_found"
    headings = [s for s in starts if _is_heading(text, s)]
    if headings:
        # Search for the end marker past later matches too: running page headers such as
        # "Part I - Item 1C. Cybersecurity" repeat inside the section and must not cut it.
        first = _select(text, headings, end_res, bound_by_next=False, min_density=MIN_CYBER_PER_1K)
        if first[1] == "ok":
            return first
    # Fall back to every match, each bounded by the next one (the original rule).
    second = _select(text, starts, end_res, bound_by_next=True, min_density=MIN_CYBER_FALLBACK)
    if headings and _RANK[first[1]] >= _RANK[second[1]]:
        return first
    return second


_RANK = {"ok": 3, "ok_no_end_marker": 2, "too_short": 1, "too_long": 0}


def _select(text, starts, end_res, bound_by_next, min_density):
    best, best_n = "", 0
    final_section = None
    for i, s in enumerate(starts):
        limit = starts[i + 1] if bound_by_next and i + 1 < len(starts) else len(text)
        tail = text[s + 10:limit]
        ends = [m.start() for r in end_res for m in [r.search(tail)] if m]
        if not ends:
            continue
        seg = text[s: s + 10 + min(ends)]
        if s == starts[-1]:
            final_section = seg.strip()
        n = _words(seg)
        if n > 300 and _cyber_density(seg) < min_density:
            continue  # A long stretch with no cybersecurity vocabulary is the wrong section.
        if best_n <= n <= MAX_WORDS:
            best, best_n = seg, n
    if best_n >= MIN_WORDS:
        return best.strip(), "ok"
    if final_section is not None:
        if _words(final_section) > MAX_WORDS:
            return "", "too_long"
        return final_section, "too_short"
    # Use the final heading for the unbounded fallback.
    seg = " ".join(text[starts[-1]:].split()[:FALLBACK_WORDS])
    if _words(seg) >= MIN_WORDS:
        return seg, "ok_no_end_marker"
    return seg, "too_short"


def _bool_value(el):
    fmt = (el.get("format") or "").lower()
    txt = el.get_text(" ", strip=True).lower()
    if "fixed-true" in fmt:
        return True
    if "fixed-false" in fmt:
        return False
    if txt in {"true", "yes", "☒", "x", "☑"}:
        return True
    if txt in {"false", "no", "☐"}:
        return False
    return None


def parse_cyd_facts(html):
    """Read cyd facts and resolve continuations for text blocks."""
    soup = _soup(html)
    conts = {c.get("id"): c for c in soup.find_all("ix:continuation")}
    out, seen = [], set()
    for el in soup.find_all("ix:nonnumeric"):
        name = el.get("name") or ""
        if not name.lower().startswith("cyd:"):
            continue
        elem = name.split(":", 1)[1]
        if elem in seen:
            continue
        seen.add(elem)
        if elem.endswith("Flag"):
            out.append({"element": elem, "kind": "flag", "value": _bool_value(el), "text": ""})
        else:
            parts = [el.get_text(" ", strip=True)]
            nxt, guard = el.get("continuedat"), 0
            while nxt and nxt in conts and guard < 50:
                parts.append(conts[nxt].get_text(" ", strip=True))
                nxt, guard = conts[nxt].get("continuedat"), guard + 1
            text = re.sub(r"\s+", " ", " ".join(parts)).strip()
            out.append({"element": elem, "kind": "text", "value": len(text.split()), "text": text})
    return out


def select_10k(index, include_20f=False):
    forms = ["10-K", "10-KT"] + (["20-F"] if include_20f else [])
    df = index[index["form"].isin(forms)].copy()
    df = df[df["reportDate"].fillna("") >= ITEM1C_FIRST_FYE]
    df["cohort"] = df["reportDate"].map(cohort_of)
    df = df[df["cohort"].notna()]
    # Keep the earliest original filing per company and cohort.
    return df.sort_values("filingDate").drop_duplicates(["cik", "cohort"])


def process_10k(client, tenk, log=print):
    text_dir = INTERIM / "item1c"
    text_dir.mkdir(parents=True, exist_ok=True)
    rows, facts = [], []
    for i, r in enumerate(tenk.itertuples(index=False), 1):
        html = client.get_text(r.url)
        base = {"cik": r.cik, "ticker": r.ticker, "accession": r.accessionNumber, "form": r.form,
                "cohort": r.cohort, "report_date": r.reportDate, "filing_date": r.filingDate, "url": r.url}
        if html is None:
            rows.append({**base, "status": "download_failed", "words": 0})
            continue
        markers = (START_16K, END_16K) if r.form == "20-F" else (START_RE, END_RES)
        text, status = extract_item1c(html_to_text(html), *markers)
        cyd = parse_cyd_facts(html)
        if status in ("not_found", "too_short", "too_long"):
            blocks = [f["text"] for f in cyd if f["kind"] == "text" and f["text"]]
            if blocks:
                text, status = "\n\n".join(blocks), "from_xbrl_textblocks"
        fname = f"{r.cik}_{r.accessionNumber}.txt"
        (text_dir / fname).write_text(text, encoding="utf-8")
        flags = {f"xbrl_{f['element']}": f["value"] for f in cyd if f["kind"] == "flag"}
        rows.append({**base, "status": status, "words": _words(text), "text_file": f"item1c/{fname}",
                     "n_cyd_facts": len(cyd), **flags})
        for f in cyd:
            facts.append({"cik": r.cik, "ticker": r.ticker, "accession": r.accessionNumber, "cohort": r.cohort,
                          "element": f["element"], "kind": f["kind"], "value": f["value"],
                          "text_preview": f["text"][:300]})
        if i % 50 == 0:
            log(f"[10-K] Processed {i}/{len(tenk)} filings")
    return pd.DataFrame(rows), pd.DataFrame(facts)
