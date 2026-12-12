"""Candidate invariants, with no live filings or network dependency."""
from types import SimpleNamespace

import pandas as pd
import pytest

from scripts import build_s2
from src import s2


def example():
    return pd.DataFrame(dict(cik=["01", "01", "02", "03"], cohort=["Y2","Y10","Y2","Y1"],
                             is_latest=[False, True, True, True],
                             text_usable=[True, False, True, False]))


def test_main_and_strict():
    d = example().iloc[::-1]
    assert s2.select_sample(d, "main").index.tolist() == [0, 2]
    assert s2.select_sample(d, "strict").index.tolist() == [2]


def test_duplicate_not_silently_dropped():
    d = example()
    with pytest.raises(ValueError, match="repeated"):
        s2.select_sample(pd.concat([d, d.iloc[:1]]), "main")


def test_stale_latest():
    d = example()
    d.loc[0, "is_latest"] = True
    with pytest.raises(ValueError, match="latest"):
        s2.select_sample(d, "main")


def test_thresholds():
    gt, ge = s2.flags(pd.Series([.9499, .95, .9501, .99, None]))
    assert list(gt[:4]) == [False, False, True, True]
    assert list(ge[:4]) == [False, False, False, True]
    assert pd.isna(gt[4]) and pd.isna(ge[4])
    with pytest.raises(ValueError):
        s2.flags(pd.Series([1.01]))


def test_denominator():
    d = pd.DataFrame(dict(cik=list("12345"), cohort=["Y1","Y2","Y2","Y3","Y3"],
                          text_usable=[True, True, True, True, False],
                          xbrl_a=[True,True,None,False,True], proxy=[True,False,True,True,False]))
    row = s2.tag_table(d, [("xbrl_a","proxy","sample")], ["Y2","Y3"]).iloc[0]
    assert (row.k,row.n,row.missing,row.Y2_n,row.Y3_n) == (1,2,1,1,1)
    assert (row.both_true,row.xbrl_only,row.text_only,row.both_false) == (0,1,1,0)


def test_unmapped_is_not_verified():
    r = SimpleNamespace(accession="new", lead_role="CSO", reports_to="CISO")
    assert s2.adjudicate(r, [])[:3] == ("CSO", "Unspecified", "pending_mapping")


def test_no_override_without_evidence():
    r = SimpleNamespace(accession=s2.AIR, lead_role="CISO", reports_to="Unspecified", cik="0000001750")
    with pytest.raises(ValueError, match="evidence"):
        s2.adjudicate(r, [])


def test_board_is_not_supervisor():
    assert not s2.screen("Our CISO reports to the Board quarterly.", "CISO")
    assert "pronoun" in s2.screen("The CSO, who reports to the CEO.", "CSO")
    assert "compound" in s2.screen("The CISO and CIO report to the CSO.", "CSO")
    assert "group_subject" in s2.screen("Our functions report to our CISO.", "CSO")


def test_no_issuer_merge():
    c = dict(id="A", ticker="A", cik="001", filed="2025-01-01",
             src={"k8":"https://www.sec.gov/Archives/example"})
    def key(ident):
        r = SimpleNamespace(incident_id=ident, cik="001", ticker="A", first_filing_date=c["filed"])
        return s2.link_event(r, c)["event_key"]
    assert key("a") != key("b")


def test_no_overwrite(tmp_path, monkeypatch):
    monkeypatch.setattr(build_s2, "ROOT", tmp_path / "repo")
    with pytest.raises(ValueError):
        build_s2.fresh("s2_../../data")
    build_s2.fresh("s2_round")
    with pytest.raises(FileExistsError):
        build_s2.fresh("s2_round")
