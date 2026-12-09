"""Pre-publish check: scan the files that would go into the public repository (or a built site) for
secrets and private details. Any hit fails the run (exit code 1).

    python scripts/prepublish_check.py            # scan the repository publish set (see REPO_INCLUDE below)
    python scripts/prepublish_check.py _site      # scan a built site folder (used by .github/workflows/pages.yml)

It reports only WHERE a hit is (file, line) and WHAT KIND it is. It never prints the matched text, so a key
cannot leak into a log. Checks:
  - key files by name (.env, *api*.txt, *key*.txt, *.key, *.pem)
  - key-shaped strings: assignments like api_key=..., token=..., Authorization headers, Tiingo-style
    40-hex tokens, Alpha Vantage-style 16-char keys next to "apikey"
  - the actual values of TIINGO_API_KEY / ALPHAVANTAGE_API_KEY / SEC_USER_AGENT, if set in the environment
    or in a local .env (compared in memory, never printed)
  - e-mail addresses (placeholders such as example.com / noreply are allowed)
  - the name and e-mail inside SEC_USER_AGENT, and any extra words in PREPUBLISH_PRIVATE (comma-separated)
  - local absolute paths (drive letters such as D:\\ or C:\\, /Users/<name>, /home/<name>) and the current OS user name
"""
import getpass
import os
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

# What goes into the repository (mirrors docs/REPO_PLAN.md). Paths relative to ROOT.
REPO_INCLUDE = [
    "README.md", "README.zh-CN.md", "LICENSE", "CONTRIBUTING.md", ".env.example", ".gitignore",
    "requirements.txt", "run_all.py", "build_curated.py", "build_web_data.py", "reextract_tenk.py",
    "validate_with_sec_api.py", ".github", "src", "scripts", "tests", "docs/img", "docs/PIPELINE.zh-CN.md",
    "docs/REPO_PLAN.md", "web/index.html", "web/css", "web/js", "web/DESIGN.md", "web/case-unh.html", "web/data",
    "data/curated", "data/processed", "data/labels", "data/cases", "data/reference",
    "data/output/russell3000",
]
REPO_EXCLUDE_DIRS = {"__pycache__", ".pytest_cache", "full_8k_scan_20261208", "_site", "_trash"}
TEXT_EXT = {".py", ".md", ".txt", ".json", ".csv", ".html", ".css", ".js", ".yml", ".yaml", ".toml", ".cfg", ".ini",
            ".ps1", ".mjs", ".example", ".gitignore", ""}
BAD_NAMES = [re.compile(p, re.I) for p in (r"^\.env$", r"^\.env\..*local$", r".*api.*\.txt$", r".*key.*\.txt$",
                                           r".*\.key$", r".*\.pem$")]
PATTERNS = [
    ("key assignment", re.compile(r"(?i)\b(api[_-]?key|apikey|access[_-]?token|secret|token)\b\s*[:=]\s*['\"]?[A-Za-z0-9_\-]{16,}")),
    ("authorization header", re.compile(r"(?i)authorization\s*[:=]\s*['\"]?(token|bearer)\s+[A-Za-z0-9_\-\.]{16,}")),
    ("Tiingo-style token", re.compile(r"(?i)(tiingo[^\n]{0,40}?)\b[0-9a-f]{40}\b")),
    ("Alpha Vantage-style key", re.compile(r"(?i)apikey=[A-Z0-9]{16}\b")),
    ("e-mail address", re.compile(r"\b[A-Za-z0-9._%+\-]+@[A-Za-z0-9.\-]+\.[A-Za-z]{2,}\b")),
    ("local Windows path", re.compile(r"(?<![A-Za-z])[A-Za-z]:\\\\?[A-Za-z0-9_\-. ]")),
    ("local user path", re.compile(r"(?i)(/Users/|/home/)[A-Za-z0-9_\-.]+")),
]
# Reviewed exceptions: (file, kind) -> reason. Keep this list short and explain every entry.
ALLOW = {
    ("data/cases/meta/COIN/8k_1.txt", "e-mail address"): "company investor-relations address quoted from a public SEC filing",
}
SELF = {Path(__file__).resolve(), (ROOT / "tests" / "test_prepublish_check.py").resolve()}
EMAIL_OK =re.compile(r"(?i)@(example\.(com|org|net)|users\.noreply\.github\.com|noreply\.)|^git@")


def private_values():
    """Values compared in memory only. Never printed."""
    env = dict(os.environ)
    dot = ROOT / ".env"
    if dot.exists():
        for line in dot.read_text(encoding="utf-8", errors="ignore").splitlines():
            if "=" in line and not line.lstrip().startswith("#"):
                k, v = line.split("=", 1)
                if v.strip() and not env.get(k.strip()):
                    env[k.strip()] = v.strip().strip('"').strip("'")
    vals = []
    for k in ("TIINGO_API_KEY", "ALPHAVANTAGE_API_KEY"):
        if env.get(k) and len(env[k]) >= 8:
            vals.append(("key value from " + k, env[k]))
    ua = env.get("SEC_USER_AGENT", "")
    for part in re.split(r"[\s<>()\"']+", ua):
        if len(part) >= 3 and part.lower() not in {"name", "email"}:
            vals.append(("private detail from SEC_USER_AGENT", part))
    for w in filter(None, (s.strip() for s in env.get("PREPUBLISH_PRIVATE", "").split(","))):
        vals.append(("private word from PREPUBLISH_PRIVATE", w))
    try:
        user = getpass.getuser()
        if len(user) >= 3:
            vals.append(("OS user name", user))
    except Exception:
        pass
    return vals


def iter_files(paths):
    for p in paths:
        if p.is_file():
            yield p
        elif p.is_dir():
            for dp, dn, fn in os.walk(p):
                dn[:] = [d for d in dn if d not in REPO_EXCLUDE_DIRS]
                for f in fn:
                    yield Path(dp) / f


def scan(paths, base):
    hits = []
    privs = private_values()
    for f in iter_files(paths):
        rel = str(f.relative_to(base)).replace("\\", "/") if f.is_relative_to(base) else str(f)
        if any(rx.match(f.name) for rx in BAD_NAMES) and f.name != ".env.example":
            hits.append((rel, 0, "key or secrets file by name"))
            continue
        if f.suffix.lower() not in TEXT_EXT or f.stat().st_size > 60 * 1024 * 1024:
            continue
        try:
            text = f.read_text(encoding="utf-8", errors="ignore")
        except OSError:
            continue
        # The checker and its test contain the patterns themselves; for them only the private-value check runs.
        own = f.resolve() in SELF
        for i, line in enumerate(text.splitlines(), 1):
            for kind, rx in ([] if own else PATTERNS):
                for m in rx.finditer(line):
                    if kind == "e-mail address" and EMAIL_OK.search(m.group(0)):
                        continue
                    if (rel, kind) in ALLOW:
                        continue
                    hits.append((rel, i, kind))
            low = line.lower()
            for kind, v in privs:
                if v.lower() in low:
                    hits.append((rel, i, kind))
    return hits


def main(argv):
    if argv:
        paths = [Path(a).resolve() for a in argv]
        base = paths[0] if len(paths) == 1 and paths[0].is_dir() else Path.cwd()
    else:
        paths = [ROOT / p for p in REPO_INCLUDE if (ROOT / p).exists()]
        base = ROOT
    hits = scan(paths, base)
    seen = set()
    for rel, line, kind in hits:
        if (rel, line, kind) in seen:
            continue
        seen.add((rel, line, kind))
        print(f"HIT  {rel}:{line}  {kind}")
    print(f"{len(seen)} hit(s) in {len({h[0] for h in seen})} file(s)" if seen else "OK: no secrets or private details found")
    return 1 if seen else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
