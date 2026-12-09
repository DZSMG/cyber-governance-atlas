"""Offline tests for src/overrides.py: manual codes replace auto codes, auto values are kept, source is marked."""
import pandas as pd

from src import overrides


def _setup(tmp_path, monkeypatch):
    mat = tmp_path / "m.csv"
    mat.write_text("incident_id,first_105_code,last_code,financial_first,financial_last,first_105_url,last_url\n"
                   "INC1,material,not_material,undetermined,not_material,u1,u3\n", encoding="utf-8")
    flags = tmp_path / "f.csv"
    flags.write_text("case_id,incident_id,accession,level,field,manual_value,basis\n"
                     "X,INC1,,event,mentions_ransomware,True,inferred_from_description\n"
                     "X,INC1,A-1,disclosure,prior_incident_mentioned,True,stated_in_filing\n", encoding="utf-8")
    monkeypatch.setattr(overrides, "MAT_FILE", mat)
    monkeypatch.setattr(overrides, "FLAG_FILE", flags)


def test_apply_events(tmp_path, monkeypatch):
    _setup(tmp_path, monkeypatch)
    e = pd.DataFrame({"incident_id": ["INC1", "INC2"], "materiality_first": ["none", "none"],
                      "materiality_last": ["none", "undetermined"], "mentions_ransomware": [False, False]})
    out = overrides.apply_events(e)
    a, b = out.iloc[0], out.iloc[1]
    assert (a.materiality_first, a.materiality_last, a.materiality_source) == ("material", "not_material", "manual")
    assert (a.materiality_first_auto, a.financial_first) == ("none", "undetermined")
    assert bool(a.mentions_ransomware) and a.mentions_ransomware_basis == "inferred_from_description"
    assert (b.materiality_last, b.materiality_source, b.mentions_ransomware_source) == ("undetermined", "auto", "auto")
    assert e.materiality_first.tolist() == ["none", "none"]   # input not modified


def test_apply_disclosures(tmp_path, monkeypatch):
    _setup(tmp_path, monkeypatch)
    d = pd.DataFrame({"accession": ["A-1", "A-2"], "prior_incident_mentioned": [False, False]})
    out = overrides.apply_disclosures(d)
    assert out.prior_incident_mentioned.tolist() == [True, False]
    assert out.prior_incident_mentioned_source.tolist() == ["manual", "auto"]


def _filings():
    # INC1: three filings (first, middle amendment, last); INC2: one filing, no manual code
    return pd.DataFrame({
        "incident_id": ["INC1", "INC1", "INC1", "INC2"], "url": ["u1", "u2", "u3", "v1"],
        "accession": ["a1", "a2", "a3", "b1"],
        "filing_date": ["2025-01-01", "2025-01-10", "2025-02-01", "2025-03-01"],
        "is_first_disclosure": [True, False, False, True], "disclosure_item": ["1.05"] * 4,
        "materiality_statement": ["none", "none", "none", "undetermined"], "mentions_ransomware": [False] * 4})


def test_apply_filings(tmp_path, monkeypatch):
    _setup(tmp_path, monkeypatch)
    ev = _filings()
    out = overrides.apply_filings(ev).set_index("url")
    assert out.materiality_statement.tolist() == ["material", "none", "not_material", "undetermined"]
    assert out.materiality_source.tolist() == ["manual", "auto", "manual", "auto"]
    assert out.financial_statement.tolist() == ["undetermined", "", "not_material", ""]
    assert out.materiality_statement_auto.tolist() == ["none", "none", "none", "undetermined"]
    assert out.mentions_ransomware.tolist() == [True, True, True, False]      # incident-level flag, every filing
    assert out.mentions_ransomware_auto.tolist() == [False] * 4
    assert ev.materiality_statement.tolist() == ["none", "none", "none", "undetermined"]   # input not modified


def test_materiality_by_basis(tmp_path, monkeypatch):
    from src import analysis
    _setup(tmp_path, monkeypatch)
    t = analysis.materiality_by_basis(overrides.apply_filings(_filings()))
    get = lambda f, b, c: t[(t.filing == f) & (t.basis == b) & (t.code == c)][["n", "n_manual"]].values.tolist()
    assert get("first", "determination", "material") == [[1, 1]]
    assert get("first", "determination", "undetermined") == [[1, 0]]
    assert get("last", "determination", "not_material") == [[1, 1]]
    assert get("first", "financial", "uncoded") == [[1, 0]]       # INC2 has no financial code
    assert get("last", "financial", "not_material") == [[1, 1]]
    assert analysis.materiality_by_basis(_filings().iloc[:0]).empty
