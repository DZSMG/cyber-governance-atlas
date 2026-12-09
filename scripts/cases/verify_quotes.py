"""python -I scripts/cases/verify_quotes.py [--offline] ID [ID ...]

Check that every quote in web/data/cases/<ID>.json appears verbatim in the SEC document it links to.
"…" marks a cut: each piece between cuts must be found. Whitespace differences and page numbers that the
HTML-to-text step leaves between words are tolerated; nothing else is.

Documents are fetched from EDGAR with SEC_USER_AGENT (environment only) and cached as plain text in
data/raw/edgar_text_cache/. With --offline only the cache is used and missing documents are reported as skipped.
Exit code 1 if any quote is not found.
"""
import hashlib
import html
import json
import os
import re
import sys
import time
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
CACHE = ROOT / "data/raw/edgar_text_cache"


def norm(s):
    s = html.unescape(s)
    s = s.replace("’", "'").replace("‘", "'").replace("“", '"').replace("”", '"').replace(" ", " ")
    s = s.replace("​", "")
    return re.sub(r"\s+", " ", s).strip()


def doc_text(url, offline=False):
    f = CACHE / (hashlib.sha1(url.encode()).hexdigest() + ".txt")
    if f.exists():
        return f.read_text(encoding="utf-8")
    if offline:
        return None
    ua = os.environ.get("SEC_USER_AGENT")
    if not ua:
        sys.exit("SEC_USER_AGENT not set")
    req = urllib.request.Request(url, headers={"User-Agent": ua})
    raw = urllib.request.urlopen(req, timeout=60).read().decode("utf-8", errors="replace")
    time.sleep(0.4)
    t = re.sub(r"(?is)<(script|style|ix:header).*?</\1>", " ", raw)
    t = re.sub(r"(?s)<[^>]+>", " ", t)
    t = norm(t)
    CACHE.mkdir(parents=True, exist_ok=True)
    f.write_text(t, encoding="utf-8")
    return t


def found(piece, text, flat):
    if re.sub(r"\s+", "", piece) in flat:
        return True
    words = piece.split(" ")
    pat = r"\s+(?:\d{1,3}\s+)?".join(re.escape(w) for w in words)
    return re.search(pat, text) is not None


def check_case(cid, offline=False):
    d = json.loads((ROOT / "web/data/cases" / f"{cid}.json").read_text(encoding="utf-8"))
    bad, skipped, ok = [], [], 0
    for s in d["story"]:
        for q in s.get("quotes", []):
            url = d["src"][q["src"]]
            text = doc_text(url, offline)
            if text is None:
                skipped.append((q["src"], q["text"][:60]))
                continue
            flat = re.sub(r"\s+", "", text)
            pieces = [p.strip(" .;,") for p in norm(q["text"]).split("…")]
            miss = [p for p in pieces if len(p) > 3 and not found(p, text, flat)]
            if miss:
                bad.append((q["src"], miss))
            else:
                ok += 1
    return ok, bad, skipped


def main(argv):
    offline = "--offline" in argv
    ids = [a for a in argv if not a.startswith("--")]
    fail = False
    for cid in ids:
        ok, bad, skipped = check_case(cid, offline)
        print(f"{cid}: {ok} found, {len(bad)} not found, {len(skipped)} skipped")
        for src, miss in bad:
            fail = True
            for m in miss:
                print(f"   NOT FOUND [{src}]: {m[:120]}")
    return 1 if fail else 0


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.exit(main(sys.argv[1:]))
