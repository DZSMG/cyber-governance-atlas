import importlib.util
import re
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("check_en_text", ROOT / "scripts" / "check_en_text.py")
chk = importlib.util.module_from_spec(spec)
spec.loader.exec_module(chk)


def test_english_copy_has_no_chinese():
    assert chk.check() == []


def test_checker_catches_chinese_in_english_copy(tmp_path):
    web = tmp_path / "web"
    (web / "data" / "cases").mkdir(parents=True)
    src = chk.page_source()  # index.html with web/js/*.js inlined
    src = src.replace('"brand": "Cyber Governance Atlas"', '"brand": "网络安全治理图谱"', 1)
    (web / "index.html").write_text(src, encoding="utf-8")
    shutil.copy(ROOT / "web" / "data" / "cases" / "MSFT.json", web / "data" / "cases" / "MSFT.json")
    (web / "data" / "cases" / "BAD.json").write_text('{"h1": {"en": "联合健康", "zh": "联合健康"}}', encoding="utf-8")
    bad = chk.check(web)
    assert any("T.en" in b for b in bad) and any("BAD.json" in b for b in bad)


def test_case_library_labels_follow_language_switch():
    # the static case-library labels used to be set once, so a zh -> en switch left them in Chinese
    src = (ROOT / "web" / "js" / "cases.js").read_text(encoding="utf-8")
    body = src[src.index("function cards() {"):src.index("/* ---- logos and the hover panel")]
    assert 'querySelectorAll("[data-c]")' in body
    assert "deep_badge" not in body and '"deep"' not in body
