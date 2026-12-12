"""Build the static GitHub Pages site from web/ into _site/ (standard library only).

    python scripts/build_pages_site.py                    # writes _site/
    python scripts/build_pages_site.py --out DIR
    python scripts/build_pages_site.py --single FILE      # one self-contained page (claude.ai Artifact preview)

What it does:
- index.html = a full HTML5 document: <head> with description, social tags and favicon, then web/index.html in <body>
  (web/index.html has no <!doctype>/<head>, so the claude.ai Artifact host can wrap it; GitHub Pages does not).
- copies web/css/ and web/js/ (the page's own styles and scripts, linked with relative paths, so the site works
  under /cyber-governance-atlas/ or any other sub-path) and web/data/ as is (prices only as indices rebased to 100).
- copies nothing else: no dev pages, screenshots, backups or old versions.
- --single writes index.html with every css/*.css and js/*.js reference replaced by the file's contents
  (<style> / <script>), for hosts that take one HTML file. The review copy embeds JSON. D3 and fonts still use the original CDNs.
It runs no data collection and needs no API key, so the site can be opened without rerunning the pipeline.
"""
import argparse
import re
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
WEB = ROOT / "web"
ASSET_DIRS = ("css", "js")
DESCRIPTION = ("How U.S. listed companies describe cybersecurity governance in their SEC filings: "
               "an interactive English and Chinese data report.")
ICON = ("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 32 32'%3E"
        "%3Crect x='7' y='5' width='6' height='22' rx='1' fill='%231f3a68'/%3E"
        "%3Crect x='19' y='5' width='6' height='22' rx='1' fill='%23c9822c'/%3E%3C/svg%3E")
HEAD = (
    '<!doctype html>\n<html lang="en">\n<head>\n<meta charset="utf-8">\n'
    '<meta name="viewport" content="width=device-width, initial-scale=1">\n'
    f'<meta name="description" content="{DESCRIPTION}">\n'
    '<meta property="og:type" content="website">\n'
    '<meta property="og:title" content="Cyber Governance Atlas">\n'
    f'<meta property="og:description" content="{DESCRIPTION}">\n'
    '<meta name="twitter:card" content="summary">\n'
)
BODY_START = '<a class="skip-link"'
HOST_ONLY = re.compile(r'<meta name="claude:[^>]*>\r?\n')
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


def document(fragment: str) -> str:
    """Wrap the page fragment in <html>/<head>/<body>, add the favicon, and drop the artifact-host meta tags."""
    fragment = HOST_ONLY.sub("", fragment).replace('<link rel="icon" href="data:,">', f'<link rel="icon" href="{ICON}">')
    head, sep, body = fragment.partition(BODY_START)
    if not sep:
        raise SystemExit(f"index.html: cannot find {BODY_START}")
    return HEAD + head + "</head>\n<body>\n" + sep + body.rstrip() + "\n</body>\n</html>\n"


def portable() -> str:
    blocks = []
    for f in sorted((WEB / "data").rglob("*.json")):
        path = f.relative_to(WEB).as_posix()
        text = f.read_text(encoding="utf-8-sig").replace("<", "\\u003c")
        blocks.append(f'<script type="application/json" id="asset-{path}">{text}</script>')
    return inline(document(page())).replace('<script src="https://cdnjs.', "\n".join(blocks) + '\n<script src="https://cdnjs.', 1)


def build(out: Path) -> list[str]:
    if out.exists():
        shutil.rmtree(out)
    out.mkdir(parents=True)
    body = page()
    missing = [a for a in assets(body) if not (WEB / a).is_file()]
    if missing:
        raise SystemExit(f"index.html references missing files: {missing}")
    (out / "index.html").write_text(document(body), encoding="utf-8", newline="")
    for d in ASSET_DIRS:
        shutil.copytree(WEB / d, out / d)
    shutil.copytree(WEB / "data", out / "data")
    (out / ".nojekyll").write_text("", encoding="utf-8")
    return sorted(str(p.relative_to(out)).replace("\\", "/") for p in out.rglob("*") if p.is_file())


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=str(ROOT / "_site"))
    ap.add_argument("--single", help="write one self-contained HTML file (css/js/data inlined) to this path and stop")
    a = ap.parse_args()
    if a.single:
        Path(a.single).write_text(portable(), encoding="utf-8", newline="")
        print(f"{a.single}: css/js/data inlined")
        return
    files = build(Path(a.out))
    print(f"_site: {len(files)} files")


if __name__ == "__main__":
    main()
