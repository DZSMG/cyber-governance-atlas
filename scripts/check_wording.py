#!/usr/bin/env python
"""Wording guard for the project's hard limits: no investment advice, no forecasts, no causal claims.

Scans reader-facing text (READMEs, the page's strings, docs inside the repository, and any extra files passed on the
command line) for forward-looking, causal and advice phrasing. A hit is skipped when a negation word sits right in
front of it ("does not show cause", "no forecasts"). Anything else must be fixed or added to ALLOW with a reason.

    python scripts/check_wording.py [extra_file ...]
"""
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

EN = {
    "forecast": r"\b(forecasts?|forecasted|predicts?|predicted|projects? that|price targets?)\b",
    "future claim": r"\b(will|would|is expected to|are expected to|is likely to|are likely to)\s+(rise|fall|increase|decrease|improve|reduce|drop|grow|recover|decline)\b",
    "advice": r"\b(you should|investors should|we recommend|recommend(s|ed)? (buying|selling|holding)|buy rating|sell rating|undervalued|overvalued)\b",
    "causal": r"\b(caused|causes|causing|because of the (disclosure|incident|breach)|as a result of the (disclosure|incident)|leads? to|resulted in|impact of the (disclosure|incident) on)\b",
}
ZH = {
    "预测": r"(预测|预计|预期(将|会)|目标价|将会(上涨|下跌|提高|降低|改善|恶化))",
    "建议买卖": r"(买入|卖出|持有评级|值得投资|被低估|被高估)",
    "因果": r"(导致|致使|造成了|引起了|是因为.{0,8}(披露|事件)|影响了股价)",
}
NEG_EN = re.compile(r"\b(no|not|nor|never|without|neither|cannot|can't|doesn't|don't|isn't|aren't|won't|nothing|avoid|avoids|rather than)\b|n't\b", re.I)
NEG_ZH = re.compile(r"(不|没有|无|并非|未|禁止|切勿|勿|不得|不能|不要|不作|不做|不含|非)")

# (file name, snippet, reason). Keep empty unless a hit is genuinely fine.
ALLOW = []

DEFAULT_FILES = ["README.md", "README.zh-CN.md", "web/js/i18n-text.js", "web/index.html"]


def targets(extra):
    files = [ROOT / f for f in DEFAULT_FILES]
    files += sorted((ROOT / "docs").glob("*.md"))
    files += [Path(e) for e in extra]
    return [f for f in files if f.exists()]


def scan_text(text, name=""):
    hits = []
    for label, pat in list(EN.items()):
        for m in re.finditer(pat, text, re.I):
            window = text[max(0, m.start() - 40):m.start()]
            if not NEG_EN.search(window):
                hits.append((label, text[max(0, m.start() - 50):m.end() + 50].replace("\n", " ")))
    for label, pat in ZH.items():
        for m in re.finditer(pat, text):
            window = text[max(0, m.start() - 8):m.start()]
            if not NEG_ZH.search(window):
                hits.append((label, text[max(0, m.start() - 25):m.end() + 25].replace("\n", " ")))
    return [(l, s) for l, s in hits if not any(a[0] == name and a[1] in s for a in ALLOW)]


def check(extra=()):
    out = []
    for f in targets(extra):
        for label, snip in scan_text(f.read_text(encoding="utf-8", errors="replace"), f.name):
            out.append(f"{f.name} [{label}] ...{snip}...")
    return out


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    bad = check(sys.argv[1:])
    print("\n".join(bad) if bad else "wording check: no hits")
    sys.exit(1 if bad else 0)
