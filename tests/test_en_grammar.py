"""English count agreement and grammar: every count goes through plural()."""
import importlib.util
import json
import re
import shutil
import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("check_en_grammar", ROOT / "scripts" / "check_en_grammar.py")
chk = importlib.util.module_from_spec(spec)
spec.loader.exec_module(chk)
SRC = chk.page_source()  # index.html with web/js/*.js inlined


def js_helpers():
    a = SRC.index("const plural = ")
    b = SRC.index("\n", SRC.index("const pluralTokens = "))
    return SRC[a:b]


def run_js(body):
    node = shutil.which("node")
    if not node:
        pytest.skip("node not installed")
    out = subprocess.run([node, "-e", js_helpers() + "\n" + body], capture_output=True, text=True, encoding="utf-8", check=True)
    return json.loads(out.stdout)


def test_reader_copy_checks_quoted_and_unquoted_keys():
    entries = dict(chk.table_strings('{"first": "{n} filings", second: "Another entry"}'))
    assert entries == {"first": "{n} filings", "second": "Another entry"}
    assert chk.problems(entries["first"], "first", table=True)


def test_english_copy_is_clean():
    assert chk.check() == []


def test_plural_by_count():
    got = run_js('console.log(JSON.stringify([0, 1, 2, 35, "1", "1,204", "−1", "+1", 1.5, "–", null].map(n => plural(n, "company", "companies")).concat([plural(1, "filing"), plural(2, "filing")])))')
    assert got == ["companies", "company", "companies", "companies", "company", "companies", "company", "company",
                   "companies", "companies", "companies", "filing", "filings"]


def table_entry(table, key):
    m = re.search(r'\b' + re.escape(key) + r'"?: ("(?:[^"\\]|\\.)*")', SRC[SRC.index(f"const {table} = {{"):])
    return json.loads(m.group(1))


@pytest.mark.parametrize("table,key,var,expect", [
    ("CT", "filings", "n", {0: "0 filings", 1: "1 filing", 2: "2 filings", 12: "12 filings"}),
    ("CT", "cases_hint", "n", {1: "1 record shown", 2: "2 records shown"}),
    ("T", "companies_n", "n", {0: "0 companies", 1: "1 company", 2: "2 companies", 1204: "1204 companies"}),
    ("T", "ro_few", "n", {1: "Only 1 company,", 3: "Only 3 companies,"}),
    ("T", "ro_gap", "d", {1: "1 point against", "−1": "−1 point against", 4: "4 points against"}),
    ("T", "higher_than", "n", {1: "of 1 peer", 9: "of 9 peers"}),
    ("T", "s6_p", "incMat", {1: "1 describes a material event", 7: "7 describe a material event"}),
    ("T", "s6_p", "incFin", {1: "1 describes a material financial impact", 3: "3 describe a material financial impact"}),
    ("T", "c6_p", "incidents", {1: "1 record covers", 2: "2 records cover"}),
    ("T", "pts", "gapSmall", {1: "point", 6: "points"}),
])
def test_copy_strings_follow_the_count(table, key, var, expect):
    s = table_entry(table, key)
    for n, want in expect.items():
        body = f"const s = {json.dumps(s)}; const v = {json.dumps({var: n})};" \
               "console.log(JSON.stringify(pluralTokens(s, k => v[k] != null ? v[k] : 5).replace(/\\{(\\w+)\\}/g, (m, k) => v[k] != null ? v[k] : 5)))"
        assert want in run_js(body), (key, n)


def test_checker_catches_hard_coded_and_untokened_counts(tmp_path):
    web = tmp_path / "web"
    (web / "data" / "cases").mkdir(parents=True)
    src = SRC.replace('filings: "{n} {n|filing|filings}",', 'filings: "{n} filings",', 1)
    (web / "index.html").write_text(src, encoding="utf-8")
    (web / "data" / "cases" / "BAD.json").write_text(json.dumps({"dek": {"en": "It made 1 filings and a error.", "zh": "x"}}), encoding="utf-8")
    bad = chk.check(web)
    assert any("CT.en.filings" in b and "plural token" in b for b in bad)
    assert any("BAD.json" in b and "1 filings" in b for b in bad)
    assert any("an error" in b for b in bad)


def test_python_plural_helper():
    spec2 = importlib.util.spec_from_file_location("textfmt", ROOT / "scripts" / "cases" / "textfmt.py")
    m = importlib.util.module_from_spec(spec2)
    spec2.loader.exec_module(m)
    assert [m.plural(n, "filing") for n in (0, 1, 2)] == ["filings", "filing", "filings"]
    assert m.count(1, "annual report") == "1 annual report" and m.count(3, "company", "companies") == "3 companies"
