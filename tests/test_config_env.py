"""Local settings: .env first, then the environment; missing keys fail clearly; values never echoed."""
import json
import subprocess
import sys
from pathlib import Path

import pytest

from src import config
from src.config import MissingSetting, get_setting, read_env_file, require_setting

ROOT = Path(__file__).resolve().parents[1]
FAKE = "TESTKEY0123456789"


def test_env_file_wins_over_environment(tmp_path, monkeypatch):
    f = tmp_path / ".env"
    f.write_text(f"# c\nALPHAVANTAGE_API_KEY={FAKE}\nexport QUOTED='a b'\nEMPTY=\n", encoding="utf-8")
    monkeypatch.setenv("ALPHAVANTAGE_API_KEY", "FROM_ENV")
    assert get_setting("ALPHAVANTAGE_API_KEY", env_file=f) == FAKE
    assert read_env_file(f)["QUOTED"] == "a b"


def test_empty_env_value_falls_back_to_environment(tmp_path, monkeypatch):
    f = tmp_path / ".env"
    f.write_text("SEC_USER_AGENT=\n", encoding="utf-8")
    monkeypatch.setenv("SEC_USER_AGENT", "Test test@example.com")
    assert get_setting("SEC_USER_AGENT", env_file=f) == "Test test@example.com"
    monkeypatch.delenv("SEC_USER_AGENT")
    assert get_setting("SEC_USER_AGENT", "dflt", env_file=f) == "dflt"


def test_missing_file_uses_environment(tmp_path, monkeypatch):
    monkeypatch.setenv("X_ONLY_ENV", "v")
    assert get_setting("X_ONLY_ENV", env_file=tmp_path / "nope.env") == "v"


def test_require_setting_error_is_clear(tmp_path, monkeypatch):
    monkeypatch.delenv("ALPHAVANTAGE_API_KEY", raising=False)
    with pytest.raises(MissingSetting) as e:
        require_setting("ALPHAVANTAGE_API_KEY", env_file=tmp_path / "nope.env")
    assert "ALPHAVANTAGE_API_KEY" in str(e.value) and ".env.example" in str(e.value)


def _fp(tmp_path, monkeypatch):
    sys.path.insert(0, str(ROOT / "scripts"))
    import fetch_prices as fp
    monkeypatch.setattr(fp, "require_setting", lambda name, **k: FAKE)
    monkeypatch.setattr(fp, "OUT", tmp_path / "out")
    monkeypatch.setattr(fp, "CACHE", tmp_path / "cache")
    return fp


def _all_text(root):
    return "".join(p.read_text(encoding="utf-8") for p in root.rglob("*") if p.is_file())


def test_alphavantage_never_prints_key(tmp_path, monkeypatch, capsys):
    """Fake session that refuses; neither output nor files hold the key."""
    fp = _fp(tmp_path, monkeypatch)

    class R:
        status_code = 200
        def json(self):
            return {"Information": "premium endpoint"}

    seen = {}
    class S:
        def get(self, url, params=None, headers=None, timeout=None):
            seen.update(params or {}); return R()
    fp.main(["--source", "alphavantage", "--cases", "UNH", "--pause", "0"], session=S())
    out = capsys.readouterr()
    assert seen.get("apikey") == FAKE            # the key is sent to the API ...
    assert FAKE not in out.out + out.err          # ... but never printed or written
    assert FAKE not in _all_text(tmp_path)


def test_tiingo_token_only_in_header(tmp_path, monkeypatch, capsys):
    """Token goes in the Authorization header only: not in URL, params, output, cache or web files."""
    import datetime as dt
    fp = _fp(tmp_path, monkeypatch)
    calls = []

    class R:
        status_code = 200
        def __init__(self, sym):
            self.sym = sym
        def json(self):
            d, rows, p = dt.date(2023, 12, 1), [], 100.0
            while d <= dt.date(2024, 9, 30):
                if d.weekday() < 5:
                    p *= 1.001; rows.append({"date": d.isoformat() + "T00:00:00.000Z", "adjClose": round(p, 4), "close": p})
                d += dt.timedelta(days=1)
            return rows

    class S:
        def get(self, url, params=None, headers=None, timeout=None):
            calls.append((url, dict(params or {}), dict(headers or {})))
            return R(url.split("/")[-2])

    assert fp.main(["--cases", "UNH", "--pause", "0"], session=S(), today=dt.date(2026, 12, 8)) == 0
    out = capsys.readouterr()
    assert len(calls) == 3                                    # UNH, SPY, XLV
    for url, params, headers in calls:
        assert FAKE not in url and FAKE not in json.dumps(params)
        assert headers["Authorization"] == f"Token {FAKE}"
    assert FAKE not in out.out + out.err
    assert FAKE not in _all_text(tmp_path)
    case = json.loads((tmp_path / "out" / "UNH.json").read_text(encoding="utf-8"))
    assert case["base"] == "2024-02-22" and case["source"] == "Tiingo"
    assert set(case["series"]) == {"UNH", "SPY", "XLV"}
    base_val = dict(map(tuple, case["series"]["UNH"]))["2024-02-22"]
    assert base_val == 100.0                                 # rebased, no raw prices
    # second run is served from the cache: no network calls
    calls.clear()
    fp.main(["--cases", "UNH", "--pause", "0"], session=S(), today=dt.date(2026, 12, 8))
    assert calls == []


def test_trading_window_counts_trading_days():
    sys.path.insert(0, str(ROOT / "scripts"))
    import fetch_prices as fp
    rows = [(f"2024-01-{d:02d}", 1.0) for d in range(1, 32)] + [(f"2024-02-{d:02d}", 1.0) for d in range(1, 30)]
    a, b0, b, complete = fp.trading_window(rows, "2024-01-31", pre=30, post=29)
    assert (a, b0, b, complete) == ("2024-01-01", "2024-01-31", "2024-02-29", True)
    assert fp.trading_window(rows, "2024-02-20", pre=5, post=120)[3] is False   # window still open


def test_secrets_are_git_ignored_and_example_has_no_values():
    gi = (ROOT / ".gitignore").read_text(encoding="utf-8").splitlines()
    for pat in (".env", "sec api.txt", "*api*.txt", "web/shots/"):
        assert pat in gi
    ex = read_env_file(ROOT / ".env.example")
    assert {"ALPHAVANTAGE_API_KEY", "SEC_USER_AGENT"} <= set(ex)
    assert all(v == "" for v in ex.values())
    # every variable in .env is documented in .env.example
    assert set(read_env_file(config.ENV_FILE)) <= set(ex)


@pytest.mark.parametrize("name", ["ALPHAVANTAGE_API_KEY", "TIINGO_API_KEY"])
def test_project_files_hold_no_key(name):
    """No real key in web/, the price cache, scripts, tests or docs (only .env may hold it)."""
    key = get_setting(name)
    if not key:
        pytest.skip("no key configured")
    roots = [ROOT / "web", ROOT / "data" / "raw" / "prices_cache", ROOT / "scripts", ROOT / "src", ROOT / "tests"]
    for r in roots:
        for p in r.rglob("*"):
            if p.is_file() and p.suffix in {".html", ".json", ".js", ".csv", ".py", ".md", ".ps1", ".txt"}:
                assert key not in p.read_text(encoding="utf-8", errors="ignore"), p.name
