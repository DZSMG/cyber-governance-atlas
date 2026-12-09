"""Study dates, storage paths, request rate and local settings (.env)."""
import os
from pathlib import Path

# Filter filings by filing date.
WINDOW_START = "2023-12-01"
WINDOW_END = "2026-11-30"

# First eligible fiscal year end for Item 1C.
ITEM1C_FIRST_FYE = "2023-12-15"

# Group by fiscal year end. Inline XBRL tagging starts in Y2.
COHORTS = [
    ("Y1", "2023-12-15", "2024-12-14"),
    ("Y2", "2024-12-15", "2025-12-14"),
    ("Y3", "2025-12-15", "2026-12-14"),
]

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
RAW = DATA / "raw"
CACHE = RAW / "cache"
INTERIM = DATA / "interim"
PROCESSED = DATA / "processed"
OUTPUT = DATA / "output"

# Leave headroom below the SEC request limit.
SEC_RATE_PER_SEC = 8.0

SEC_ARCHIVE = "https://www.sec.gov/Archives/edgar/data"
SEC_SUBMISSIONS = "https://data.sec.gov/submissions"
SEC_TICKERS = "https://www.sec.gov/files/company_tickers.json"
WIKI_SP500 = "https://en.wikipedia.org/wiki/List_of_S%26P_500_companies"


# ---- local settings -------------------------------------------------------
# Secrets live only in ROOT/.env (git-ignored); .env.example lists the names.
# Lookup order: a non-empty value in .env, then the process/system environment.
ENV_FILE = ROOT / ".env"


def read_env_file(path=None):
    """Parse KEY=VALUE lines; ignores blanks, comments and an optional 'export '."""
    path = Path(path) if path is not None else ENV_FILE
    out = {}
    if not path.is_file():
        return out
    for line in path.read_text(encoding="utf-8-sig").splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        k, v = line.split("=", 1)
        k = k.strip()
        if k.startswith("export "):
            k = k[7:].strip()
        v = v.strip()
        if len(v) >= 2 and v[0] == v[-1] and v[0] in "\"'":
            v = v[1:-1]
        elif " #" in v:
            v = v.split(" #", 1)[0].rstrip()
        out[k] = v
    return out


def get_setting(name, default=None, env_file=None):
    """Value from .env if set and non-empty, else from the environment, else default."""
    v = read_env_file(env_file).get(name)
    if v:
        return v
    v = os.environ.get(name)
    return v if v else default


class MissingSetting(RuntimeError):
    pass


def require_setting(name, hint="", env_file=None):
    """Like get_setting, but raises a clear error (never echoing any value) when missing."""
    v = get_setting(name, env_file=env_file)
    if not v:
        msg = (f"{name} is not set. Add it to {ENV_FILE.name} in the project root "
               f"(see .env.example) or set it as an environment variable.")
        raise MissingSetting(msg + (f" {hint}" if hint else ""))
    return v


def ensure_dirs():
    for p in (RAW, CACHE, INTERIM, PROCESSED, OUTPUT):
        p.mkdir(parents=True, exist_ok=True)


def cohort_of(report_date: str):
    """Return the cohort for a fiscal year end, or None outside the study window."""
    if not isinstance(report_date, str) or not report_date:
        return None
    for name, lo, hi in COHORTS:
        if lo <= report_date <= hi:
            return name
    return None
