"""Build the static GitHub Pages site from web/ into _site/ (standard library only).

    python scripts/build_pages_site.py                    # writes _site/
    python scripts/build_pages_site.py --out DIR
    python scripts/build_pages_site.py --single FILE      # one self-contained page (claude.ai Artifact preview)

What it does:
- index.html = a full HTML document: doctype + charset + viewport + web/index.html
  (web/index.html has no <!doctype>/<head>, so the claude.ai Artifact host can wrap it; GitHub Pages does not).
- copies web/css/ and web/js/ (the page's own styles and scripts, linked with relative paths, so the site works
  under /cyber-governance-atlas/ or any other sub-path) and web/data/ as is (prices only as indices rebased to 100).
- copies nothing else: no dev pages, screenshots, backups or old versions.
- --single writes index.html with every css/*.css and js/*.js reference replaced by the file's contents
  (<style> / <script>), for hosts that take one HTML file. Data files are still fetched from data/.
It runs no data collection and needs no API key, so the site can be opened without rerunning the pipeline.
"""
import argparse
import re
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
WEB = ROOT / "web"
ASSET_DIRS = ("css", "js")
HEAD = ('<!doctype html>\n<meta charset="utf-8">\n'
        '<meta name="viewport" content="width=device-width, initial-scale=1">\n')
CSS_LINK = re.compile(r'<link rel="stylesheet" href="(css/[\w.\-]+\.css)">')
JS_SRC = re.compile(r'<script src="(js/[\w.\-]+\.js)"></script>')


def page() -> str:
    return (WEB / "index.html").read_text(encoding="utf-8").lstrip("﻿")


def assets(html: str) -> list[str]:
    """Local css/js files the page references, in order."""
    return CSS_LINK.findall(html) + JS_SRC.findall(html)


def inline(html: str) -> str:
    """Replace each local stylesheet link and script src with the file's contents."""
    read = lambda rel: (WEB / rel).read_text(encoding="utf-8").lstrip("﻿")
    html = CSS_LINK.sub(lambda m: f"<style>\n{read(m.group(1))}</style>", html)
    # a literal "</script" inside a script would end the element early
    return JS_SRC.sub(lambda m: "<script>\n" + read(m.group(1)).replace("</script", "<\\/script") + "</script>", html)


def build(out: Path) -> list[str]:
    if out.exists():
        shutil.rmtree(out)
    out.mkdir(parents=True)
    body = page()
    missing = [a for a in assets(body) if not (WEB / a).is_file()]
    if missing:
        raise SystemExit(f"index.html references missing files: {missing}")
    (out / "index.html").write_text(HEAD + body, encoding="utf-8", newline="")
    for d in ASSET_DIRS:
        shutil.copytree(WEB / d, out / d)
    shutil.copytree(WEB / "data", out / "data")
    (out / ".nojekyll").write_text("", encoding="utf-8")
    return sorted(str(p.relative_to(out)).replace("\\", "/") for p in out.rglob("*") if p.is_file())


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=str(ROOT / "_site"))
    ap.add_argument("--single", help="write one self-contained HTML file (css/js inlined) to this path and stop")
    a = ap.parse_args()
    if a.single:
        Path(a.single).write_text(inline(page()), encoding="utf-8", newline="")
        print(f"{a.single}: css/js inlined")
        return
    files = build(Path(a.out))
    print(f"_site: {len(files)} files")


if __name__ == "__main__":
    main()
