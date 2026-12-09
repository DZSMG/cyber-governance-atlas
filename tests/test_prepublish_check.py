"""Tests for scripts/prepublish_check.py. All secrets below are fake, built at run time."""
import importlib.util
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("prepublish_check", ROOT / "scripts" / "prepublish_check.py")
pc = importlib.util.module_from_spec(spec)
spec.loader.exec_module(pc)


def _scan(tmp_path, monkeypatch, files, env=None):
    for k in ("TIINGO_API_KEY", "ALPHAVANTAGE_API_KEY", "SEC_USER_AGENT", "PREPUBLISH_PRIVATE"):
        monkeypatch.delenv(k, raising=False)
    for k, v in (env or {}).items():
        monkeypatch.setenv(k, v)
    monkeypatch.setattr(pc, "ROOT", tmp_path)            # no real .env is read
    monkeypatch.setattr(pc.getpass, "getuser", lambda: "zz")  # too short to count
    for name, text in files.items():
        p = tmp_path / name
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(text, encoding="utf-8")
    return {(h[0], h[2]) for h in pc.scan([tmp_path], tmp_path)}


def test_clean_files_pass(tmp_path, monkeypatch):
    hits = _scan(tmp_path, monkeypatch, {"a.md": "Contact: name@example.com\nSee data/prices/index.json\n"})
    assert hits == set()


def test_key_file_names_fail(tmp_path, monkeypatch):
    hits = _scan(tmp_path, monkeypatch, {".env": "X=1\n", "my api key.txt": "x\n", ".env.example": "X=\n"})
    kinds = {h for h in hits}
    assert (".env", "key or secrets file by name") in kinds
    assert ("my api key.txt", "key or secrets file by name") in kinds
    assert not any(h[0] == ".env.example" for h in hits)


def test_key_patterns_fail_and_are_not_printed(tmp_path, monkeypatch, capsys):
    fake = "ab" * 20
    hits = _scan(tmp_path, monkeypatch, {"c.py": f'TIINGO = "tiingo token {fake}"\napi_key = "{"Q" * 20}"\n'})
    assert ("c.py", "Tiingo-style token") in hits and ("c.py", "key assignment") in hits
    monkeypatch.setattr(pc, "REPO_INCLUDE", ["c.py"])
    assert pc.main([]) == 1
    out = capsys.readouterr().out
    assert fake not in out and "Q" * 20 not in out


def test_env_values_and_private_details(tmp_path, monkeypatch):
    key = "k" * 12 + "9" * 12
    hits = _scan(tmp_path, monkeypatch,
                 {"d.json": f'{{"x": "{key}"}}\n', "e.md": "Written by Jane Placeholder\n"},
                 env={"TIINGO_API_KEY": key, "SEC_USER_AGENT": "Jane Placeholder jane@example.com"})
    assert ("d.json", "key value from TIINGO_API_KEY") in hits
    assert ("e.md", "private detail from SEC_USER_AGENT") in hits


def test_real_email_and_local_paths_fail(tmp_path, monkeypatch):
    hits = _scan(tmp_path, monkeypatch, {"f.md": "mail someone@realmail.test\nsee D:\\work\\x and /Users/someone/x\n"})
    assert ("f.md", "e-mail address") in hits
    assert ("f.md", "local Windows path") in hits and ("f.md", "local user path") in hits


def test_built_site_passes():
    """The site the Pages workflow publishes (web/index.html + web/data) must be clean."""
    import subprocess, sys, tempfile
    with tempfile.TemporaryDirectory() as d:
        subprocess.run([sys.executable, str(ROOT / "scripts" / "build_pages_site.py"), "--out", d + "/site"], check=True)
        idx = (Path(d) / "site" / "index.html").read_text(encoding="utf-8")
        assert idx.startswith("<!doctype html>") and '<meta charset="utf-8">' in idx[:200]
        assert (Path(d) / "site" / "data" / "prices" / "index.json").exists()
        assert (Path(d) / "site" / "css" / "base.css").exists() and (Path(d) / "site" / "js" / "main.js").exists()
        hits = [h for h in pc.scan([Path(d) / "site"], Path(d) / "site") if h[2] != "OS user name"]
        assert hits == []
