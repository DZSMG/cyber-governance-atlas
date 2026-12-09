"""Build the static GitHub Pages site from web/ into _site/ (standard library only).

    python scripts/build_pages_site.py            # writes _site/
    python scripts/build_pages_site.py --out DIR

What it does:
- index.html = a full HTML document: doctype + charset + viewport + the body of web/index.html
  (web/index.html is written as an Artifact page, which the host wraps; GitHub Pages does not).
- copies web/data/ as is (pre-built data, prices only as indices rebased to 100).
- copies nothing else: no dev pages, screenshots, backups or old versions.
It runs no data collection and needs no API key, so the site can be opened without rerunning the pipeline.
"""
import argparse
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
WEB = ROOT / "web"
# Same shape as the local preview page (scripts/make_dev_html.py): the parser puts the page's own
# <title>, <meta> and <style> into <head> and the rest into <body>.
HEAD = ('<!doctype html>\n<meta charset="utf-8">\n'
        '<meta name="viewport" content="width=device-width, initial-scale=1">\n')


def build(out: Path) -> list[str]:
    if out.exists():
        shutil.rmtree(out)
    out.mkdir(parents=True)
    body = (WEB / "index.html").read_text(encoding="utf-8").lstrip("﻿")
    (out / "index.html").write_text(HEAD + body, encoding="utf-8", newline="")
    shutil.copytree(WEB / "data", out / "data")
    (out / ".nojekyll").write_text("", encoding="utf-8")
    return sorted(str(p.relative_to(out)).replace("\\", "/") for p in out.rglob("*") if p.is_file())


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=str(ROOT / "_site"))
    files = build(Path(ap.parse_args().out))
    print(f"_site: {len(files)} files")


if __name__ == "__main__":
    main()
