"""The page keeps structure, styles and scripts apart (2026-12-09): web/index.html holds markup and references only;
styles live in web/css/, scripts in web/js/ (DESIGN.md §9)."""
import importlib.util
import re
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
WEB = ROOT / "web"
HTML = (WEB / "index.html").read_text(encoding="utf-8")
spec = importlib.util.spec_from_file_location("build_pages_site", ROOT / "scripts" / "build_pages_site.py")
bps = importlib.util.module_from_spec(spec)
spec.loader.exec_module(bps)


def test_index_has_no_inline_styles_or_scripts():
    assert "<style" not in HTML
    assert not re.search(r"<script(?![^>]*\bsrc=)[^>]*>", HTML), "inline <script> block"
    assert not re.search(r"\sstyle=\"", HTML), "style= attribute"
    assert not re.search(r"\son[a-z]+=\"", HTML), "inline event handler"
    assert len(HTML) < 40_000


def test_referenced_assets_exist_and_none_are_orphans():
    refs = bps.assets(HTML)
    assert refs, "no css/js references"
    for r in refs:
        assert not r.startswith("/"), r          # relative, so the site works under any sub-path
        assert (WEB / r).is_file(), r
    on_disk = {f"{d}/{p.name}" for d in ("css", "js") for p in (WEB / d).iterdir() if p.is_file()}
    assert on_disk == set(refs)


def test_load_order():
    js = re.findall(r'<script src="([^"]+)"', HTML)
    assert js[0].endswith("d3.min.js") and js[-1] == "js/main.js"
    assert js.index("js/core.js") < js.index("js/i18n-text.js") < js.index("js/i18n.js") < js.index("js/cases.js") < js.index("js/charts.js")
    css = re.findall(r'<link rel="stylesheet" href="(css/[^"]+)"', HTML)
    assert css[0] == "css/base.css" and css[-1] == "css/responsive.css"


def test_scripts_parse_together():
    """The files share one global script scope; a duplicate top-level name would throw at load time."""
    node = shutil.which("node")
    if not node:
        pytest.skip("node not installed")
    body = '"use strict";\n' + "\n".join((WEB / r).read_text(encoding="utf-8").replace('"use strict";', "", 1)
                                         for r in bps.assets(HTML) if r.endswith(".js"))
    subprocess.run([node, "--check", "-"], input=body, text=True, encoding="utf-8", check=True, capture_output=True)


def test_single_file_build_inlines_everything(tmp_path):
    out = tmp_path / "one.html"
    subprocess.run([sys.executable, str(ROOT / "scripts" / "build_pages_site.py"), "--single", str(out)], check=True, capture_output=True)
    one = out.read_text(encoding="utf-8")
    assert bps.assets(one) == []
    assert one.count("<style>") == len([r for r in bps.assets(HTML) if r.endswith(".css")])
    assert "const T = {" in one and "function start(site, cos)" in one
