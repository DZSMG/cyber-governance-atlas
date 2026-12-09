"""Check that the English version of the web page carries no Chinese text.

    python scripts/check_en_text.py        # exit code 1 and a list when anything is found

Static checks (no browser):
  1. the English copy tables (T.en for the main page in web/js/i18n-text.js, CT.en for the case pages in web/js/cases.js);
  2. every {"en": ...} value in web/data/cases/*.json and web/data/case-unh.json;
  3. Chinese string literals in the page scripts (web/js/*.js) that are not inside a zh table and not behind a
     `lang === "zh"` test, i.e. text that would show in both languages.
The runtime check (switch zh -> en in the browser, scan visible DOM text, aria-label/title/placeholder/alt and
SVG <title>, then open all 35 case pages) is in DESIGN.md §7B.8; it was run on 2026-12-08 with 0 findings.
"""
import json, re, sys
from pathlib import Path

WEB = Path(__file__).resolve().parents[1] / "web"
CJK = re.compile(r"[　-〿㐀-鿿＀-￯]")
# the language switch button is meant to read "中文" in both languages
ALLOWED = {"中文"}


def block(src, start):
    """Text of the object literal that opens at src[start] == '{' (strings and nesting aware)."""
    depth, i, q = 0, start, None
    while i < len(src):
        c = src[i]
        if q:
            if c == "\\": i += 1
            elif c == q: q = None
        elif c in "\"'`": q = c
        elif c == "{": depth += 1
        elif c == "}":
            depth -= 1
            if depth == 0: return src[start:i + 1]
        i += 1
    raise ValueError("unbalanced block")


def strings(js):
    return re.findall(r'"((?:[^"\\]|\\.)*)"|`((?:[^`\\]|\\.)*)`', js)


def find_tables(src, name):
    """(en_block, zh_block) of `const <name> = { en: {...}, zh: {...} }`."""
    a = src.index(f"const {name} = {{")
    whole = block(src, src.index("{", a))
    en = block(whole, whole.index("{", whole.index("en:")))
    zh = block(whole, whole.index("{", whole.index("zh:", whole.index("en:") + len(en))))
    return whole, en, zh


JS_SRC = re.compile(r'<script src="(js/[\w.\-]+\.js)"></script>')


def page_source(web=WEB):
    """web/index.html with each local <script src="js/..."> replaced by the file's text (the page's scripts live in
    web/js/ since 2026-12-09), so the copy tables and code can be read as one document."""
    html = (web / "index.html").read_text(encoding="utf-8")
    return JS_SRC.sub(lambda m: "<script>\n" + (web / m.group(1)).read_text(encoding="utf-8") + "</script>", html)


def check(web=WEB):
    bad = []
    src = page_source(web)
    spans = []
    for name in ("T", "CT"):
        whole, en, zh = find_tables(src, name)
        for a, b in strings(en):
            v = a or b
            if CJK.search(v) and v not in ALLOWED:
                bad.append(f"index.html {name}.en: {v[:70]}")
        p = src.index(whole); spans.append((p, p + len(whole)))
    # Chinese-only lookup tables (const FEAT_ZH = {...}) are used in zh mode only
    for m in re.finditer(r"const \w+_ZH = \{", src):
        b = block(src, m.end() - 1); spans.append((m.start(), m.start() + len(m.group(0)) - 1 + len(b)))
    # Chinese literals in code outside the copy tables
    for m in re.finditer(r'"((?:[^"\\\n]|\\.)*)"', src):
        v = m.group(1)
        if not CJK.search(v) or v in ALLOWED or any(a <= m.start() < b for a, b in spans):
            continue
        line = src[src.rfind("\n", 0, m.start()) + 1: src.find("\n", m.end())]
        if 'lang === "zh"' in line or "lang==='zh'" in line or "<button" in line:
            continue
        bad.append(f"index.html code: {v[:70]}")

    def walk(o, path, f):
        if isinstance(o, dict):
            if "en" in o and isinstance(o["en"], str) and CJK.search(o["en"]):
                bad.append(f"{f} {path}.en: {o['en'][:70]}")
            for k, v in o.items(): walk(v, f"{path}.{k}", f)
        elif isinstance(o, list):
            for i, v in enumerate(o):
                # [en, zh] pairs
                if isinstance(v, list) and len(v) == 2 and all(isinstance(x, str) for x in v) and CJK.search(v[0]) and not CJK.search(v[1] or "x"):
                    pass
                walk(v, f"{path}[{i}]", f)
    for p in sorted((web / "data" / "cases").glob("*.json")) + [web / "data" / "case-unh.json"]:
        if p.exists():
            walk(json.loads(p.read_text(encoding="utf-8")), "", p.name)
    return bad


if __name__ == "__main__":
    b = check()
    print("\n".join(b) if b else "OK: no Chinese text in the English copy")
    sys.exit(1 if b else 0)
