"""Check the English copy of the web page for count-noun agreement and simple grammar slips.

    python scripts/check_en_grammar.py          # exit code 1 and a list when anything is found
    python scripts/check_en_grammar.py --soft   # also print style hints (not failures)

Hard checks (tests/test_en_grammar.py fails on any of them):
  1. a hard-coded "1" followed by a plural count noun, e.g. "1 filings", "1 companies";
  2. in the copy tables (T.en, CT.en), a placeholder followed by a count noun that does not go through the
     plural token, e.g. "{n} filings" instead of "{n} {n|filing|filings}" (DESIGN.md §5.4);
  3. a repeated word ("the the"), a double space, or a space before , ; : . ? !;
  4. "a" before a vowel sound or "an" before a consonant sound (acronyms by letter name: an SEC, a CEO, an 8-K).
Verbatim quotations (text inside “ ” or "", and story quotes) are skipped: they are the company's words.
Text read: T.en and CT.en in the page scripts (web/js/, read through check_en_text.page_source) and every {"en": ...} value in web/data/cases/*.json and case-unh.json.
"""
import json, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
WEB = ROOT / "web"
sys.path.insert(0, str(ROOT / "scripts"))
from check_en_text import block, find_tables, page_source  # noqa: E402

NOUNS = ("filings|companies|incidents|cases|peers|days|years|quarters|weeks|months|mentions|points|pts|words|shares|"
         "sections|reports|filers|firms|practices|sectors|members|hours|employees|customers|people|nodes|examples|amendments")
ONE_PLURAL = re.compile(r"(?<![\d.,$€£−\-/])\b1 (?:[A-Za-z][\w.-]* )?(?:" + NOUNS + r")\b")
PH_NOUN = re.compile(r"\{(\w+)\} (?:[A-Za-z][\w.-]* )?(?:" + NOUNS + r")\b")
REPEAT = re.compile(r"\b([A-Za-z]+)\s+\1\b", re.I)
SPACE_PUNCT = re.compile(r"\S \s*[,;:.?!](?!\d)|  +")
ARTICLE = re.compile(r"(?<![/\w\-.’'])(a|an|A|An) ([A-Za-z0-9][\w.\-]*)")
QUOTED = re.compile(r"“[^”]*”|\"[^\"]*\"|‘[^’]*’(?!\w)")
TAGS = re.compile(r"<[^>]+>")
# words with a vowel letter but a consonant sound, and the reverse
A_OK = re.compile(r"^(one|once|uni|use|usu|uti|eu|ewe|u\.s|u\.k|ubi|ura|uro)", re.I)
AN_OK = re.compile(r"^(hour|honest|honou?r|heir)", re.I)
VOWEL_LETTERS = set("AEFHILMNORSX")  # letter names that start with a vowel sound
REPEAT_OK = {"that that", "had had", "is is"}


def an_wanted(word):
    """True when the word takes "an"."""
    if word[0].isdigit():
        return bool(re.match(r"^(8|11|18|80|800)(?!\d)", word)) or bool(re.match(r"^8\d\d?(?!\d)", word))
    letters = re.match(r"^[A-Z][A-Z0-9&]*\b", word)
    if letters and (len(letters.group(0)) > 1 and not re.match(r"^(NASDAQ|NATO|NIST|LIFO|SAFE)", word)) or re.match(r"^[A-Z](-|$)", word):
        return word[0] in VOWEL_LETTERS
    if A_OK.match(word): return False
    if AN_OK.match(word): return True
    return word[0].lower() in "aeiou"


def clean(s):
    return QUOTED.sub("“…”", TAGS.sub(" ", s)).replace("&amp;", "&").replace("&nbsp;", " ")


def problems(text, where, table=False):
    out = []
    raw = TAGS.sub(" ", text)
    s = clean(text)
    for m in ONE_PLURAL.finditer(s):
        out.append(f"{where}: count agreement: “{m.group(0)}”")
    if table:
        for m in PH_NOUN.finditer(text):
            out.append(f"{where}: placeholder without plural token: “{m.group(0)}”")
    for m in REPEAT.finditer(s):
        if m.group(0).lower() not in REPEAT_OK:
            out.append(f"{where}: repeated word: “{m.group(0)}”")
    for m in SPACE_PUNCT.finditer(TAGS.sub("", text).strip()):
        out.append(f"{where}: spacing: “{m.group(0)}”")
    for m in ARTICLE.finditer(s):
        art, word = m.group(1).lower(), m.group(2)
        if word in ("“…”",): continue
        want_an = an_wanted(word)
        if art == "a" and want_an:
            out.append(f"{where}: “a {word}” should be “an {word}”")
        elif art == "an" and not want_an:
            out.append(f"{where}: “an {word}” should be “a {word}”")
    return out


def table_strings(js):
    for m in re.finditer(r"(\w+): (\"(?:[^\"\\]|\\.)*\")", js):
        yield m.group(1), json.loads(m.group(2))
    for m in re.finditer(r"(\w+): \[((?:\"(?:[^\"\\]|\\.)*\",?\s*)+)\]", js):
        for i, v in enumerate(re.findall(r"\"((?:[^\"\\]|\\.)*)\"", m.group(2))):
            yield f"{m.group(1)}[{i}]", json.loads(f'"{v}"')


def check(web=WEB):
    bad = []
    src = page_source(web)
    for name in ("T", "CT"):
        _, en, _ = find_tables(src, name)
        for k, v in table_strings(en):
            bad += problems(v, f"index.html {name}.en.{k}", table=True)

    def walk(o, path, f):
        if isinstance(o, dict):
            if "en" in o and isinstance(o["en"], str):
                bad.extend(problems(o["en"], f"{f} {path}", table=False))
            for k, v in o.items():
                if k in ("q", "quote", "quotes_raw"):  # verbatim quotations
                    continue
                walk(v, f"{path}.{k}", f)
        elif isinstance(o, list):
            for i, v in enumerate(o):
                walk(v, f"{path}[{i}]", f)
    for p in sorted((web / "data" / "cases").glob("*.json")) + [web / "data" / "case-unh.json"]:
        if p.exists():
            walk(json.loads(p.read_text(encoding="utf-8")), "", p.name)
    return bad


if __name__ == "__main__":
    b = check()
    print("\n".join(b) if b else "OK: no count-agreement or grammar slips found in the English copy")
    sys.exit(1 if b else 0)
