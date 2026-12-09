import sys

import pandas as pd
import pytest

from src import analysis, config, events, features, tenk
from tests.fake_sec import BODY_1C, FakeClient, tenk_html


def test_extract_item1c_skips_toc_and_hidden():
    text, status = tenk.extract_item1c(tenk.html_to_text(tenk_html()))
    assert status == "ok"
    assert "Chief Information Security Officer" in text
    assert "HIDDEN" not in text
    assert "We own buildings" not in text


def test_extract_not_found():
    assert tenk.extract_item1c("nothing here")[1] == "not_found"


def test_iwv_equities_share_classes_and_ambiguous_symbols(tmp_path):
    from src.universe import build_universe
    holdings = tmp_path / "holdings.csv"
    holdings.write_text('Fund Holdings as of,"Dec 04, 2026"\n'
                        'Ticker,Name,Sector,Asset Class,Exchange\n'
                        'BRK B,Berkshire,Financials,Equity,NYSE\n'
                        'BRK.A,Berkshire,Financials,Equity,NYSE\n'
                        'XY,Ambiguous,Energy,Equity,NYSE\n'
                        '-,Right,Energy,Equity,NO MARKET (E.G. UNLISTED)\n'
                        'USD,Cash,Cash,Cash,Other\n\nLegal notice\n')
    mapping = tmp_path / "mapping.csv"
    mapping.write_text("ticker,cik\nBRK-B,1\nBRK-A,1\nXY,2\nXY,3\n")
    issuers, missing = build_universe(None, holdings, "russell3000", mapping)
    assert issuers[["cik", "tickers", "holdings_date"]].values.tolist() == [
        ["0000000001", "BRK-A|BRK-B", "2026-12-04"]]
    assert set(missing.reason) == {"missing_ticker", "unmapped_or_ambiguous"}
    assert issuers.in_sp500.isna().all()


def test_efts_requires_issuer_and_always_keeps_item_105():
    from src import efts
    candidates = pd.DataFrame({"accessionNumber": ["a", "b", "c"], "cik": ["1", "2", "3"],
                               "has_105": [True, False, False]})
    hits = pd.DataFrame({"accession": ["b", "c"], "cik": ["3", "3"]})
    assert efts.apply_prefilter(candidates, hits).accessionNumber.tolist() == ["a", "c"]
    with pytest.raises(ValueError, match="Incomplete EDGAR search"):
        efts.search(FakeClient(), "2026-01-01", "2026-01-01", ["1"], ["cyberattack"])


def test_20f_preserves_short_section_boundary():
    text = "Item 16K. Cybersecurity. See risk factors. Part III " + "buildings " * 100
    result, status = tenk.extract_item1c(text, tenk.START_16K, tenk.END_16K)
    assert status == "too_short"
    assert result.endswith("See risk factors.")


def test_cyd_facts_flags_and_continuation():
    facts = {f["element"]: f for f in tenk.parse_cyd_facts(tenk_html())}
    assert facts["CybersecurityRiskManagementThirdPartyEngagedFlag"]["value"] is True
    assert facts["CybersecurityRiskMateriallyAffectedOrReasonablyLikelyToMateriallyAffectRegistrantFlag"]["value"] is False
    assert facts["CybersecurityRiskRoleOfManagementTextBlock"]["text"] == "Management part one. Management part two."


def test_feature_coding():
    f = features.code_text(tenk.html_to_text(BODY_1C))
    assert f["lead_role"] == "CISO" and f["reports_to"] == "CIO"
    assert f["board_audit_committee"] and f["freq_quarterly"] and f["fw_nist"] and f["fw_iso27001"]
    assert f["third_party_assessor"] and f["pen_testing"] and f["tabletop"] and f["cyber_insurance"]
    assert f["cert_cissp_cism"] and f["no_material_effect_statement"]
    assert f["leader_years_experience"] == 20
    assert not f["board_risk_committee"]


def test_cyber_score_ignores_forward_looking():
    from tests.fake_sec import EIGHTK_801_NOISE, EIGHTK_801_CYBER
    assert events.cyber_score(tenk.html_to_text(EIGHTK_801_NOISE))[0] == 0
    assert events.cyber_score(tenk.html_to_text(EIGHTK_801_CYBER))[0] >= 2


@pytest.fixture
def offline_pipeline(tmp_path, monkeypatch):
    for name in ["DATA", "RAW", "CACHE", "INTERIM", "PROCESSED", "OUTPUT"]:
        monkeypatch.setattr(config, name, tmp_path / name.lower())
    import importlib
    import run_all
    for m in ("src.tenk", "src.features", "src.analysis"):
        monkeypatch.setattr(importlib.import_module(m), "INTERIM", tmp_path / "interim")
    monkeypatch.setattr(run_all, "P", tmp_path / "processed")
    monkeypatch.setattr(run_all, "O", tmp_path / "output")
    fake = FakeClient()
    monkeypatch.setattr(run_all, "SECClient", lambda: fake)
    def run(step, *args):
        monkeypatch.setattr(sys, "argv", ["run_all.py", "--step", step, *(args or ("--universe", "sp500"))])
        run_all.main()

    return run, run_all.P, run_all.O, fake


def test_russell_pipeline_keeps_outputs_and_reviews_separate(offline_pipeline, tmp_path):
    run, processed, output, _ = offline_pipeline
    holdings = tmp_path / "iwv.csv"
    holdings.write_text('Fund Holdings as of,"Dec 04, 2026"\n'
                        'Ticker,Name,Sector,Asset Class,Exchange\n'
                        'AAA,Alpha,Tech,Equity,NYSE\nBBB B,Beta,Health,Equity,NYSE\n')
    run("all", "--universe-csv", str(holdings), "--full-8k-scan")
    scope = processed / "russell3000"
    assert len(pd.read_csv(scope / "russell3000_universe.csv")) == 2
    assert set(pd.read_csv(scope / "cyber_8k_events.csv").disclosure_item) == {1.05}
    assert (output / "russell3000" / "events_by_sector.csv").exists()
    assert not (processed / "sp500_universe.csv").exists()


def test_full_pipeline(offline_pipeline):
    run, P, O, fake = offline_pipeline
    run("all")

    uni = pd.read_csv(P / "sp500_universe.csv", dtype={"cik": str})
    assert len(uni) == 2 and set(uni["tickers"]) == {"AAA", "BBB-A|BBB-B"}

    idx = pd.read_csv(P / "filings_index.csv", dtype={"cik": str})
    assert "0002-24-000020" in set(idx["accessionNumber"])  # Historical page
    assert "0001-22-000009" not in set(idx["accessionNumber"])  # Outside the window

    tk = pd.read_csv(P / "tenk_item1c.csv", dtype={"cik": str})
    assert set(tk["cohort"]) == {"Y1", "Y2", "Y3"}
    assert (tk["status"] == "ok").all()
    y2 = tk[tk.cohort == "Y2"].iloc[0]
    assert bool(y2["xbrl_CybersecurityRiskManagementThirdPartyEngagedFlag"]) is True

    ev = pd.read_csv(P / "cyber_8k_events.csv", dtype={"cik": str})
    assert set(ev["accession"]) == {"0001-25-000002", "0001-25-000004"}
    a105 = ev[ev.accession == "0001-25-000002"].iloc[0]
    assert a105["mentions_ransomware"] and a105["operational_disruption"] and a105["data_exfiltration"]
    assert a105["materiality_statement"] == "undetermined"
    assert a105["earnings_8k_within_7d"]
    assert a105["is_first_disclosure"] and not ev[ev.accession == "0001-25-000004"].iloc[0]["is_first_disclosure"]
    candidates = pd.read_csv(P / "cyber_8k_candidates.csv")
    b801 = candidates[candidates.accession == "0002-25-000010"].iloc[0]
    assert b801["needs_manual_review"] and b801["third_party_involved"]

    for f in ["governance_by_sector.csv", "feature_changes.csv", "boilerplate_similarity.csv",
              "xbrl_text_consistency.csv", "events_by_sector.csv", "governance_vs_incident.csv",
              "validation_sample_to_label.csv", "reports_to_shares.csv"]:
        assert (O / f).exists(), f
    es = pd.read_csv(O / "events_by_sector.csv").set_index("gics_sector")
    assert es.loc["Information Technology", "share_105"] == 1.0
    sim = pd.read_csv(O / "boilerplate_similarity.csv")
    assert sim["yoy_similarity"].dropna().iloc[0] > 0.9
    assert all(u.endswith("index.json") for u in fake.missing), fake.missing


def test_review_decisions_precede_grouping_and_survive_reruns(offline_pipeline):
    run, processed, output, _ = offline_pipeline
    run("all")
    review_path = processed / "event_reviews.csv"
    reviews = pd.read_csv(review_path)
    reviews["decision"] = reviews.accession.map({"0002-25-000010": "accepted", "0002-24-000020": "rejected"})
    reviews.to_csv(review_path, index=False)
    saved = review_path.read_bytes()
    run("events")
    run("analysis")
    assert review_path.read_bytes() == saved
    confirmed = pd.read_csv(processed / "cyber_8k_events.csv")
    assert set(confirmed.accession) == {"0001-25-000002", "0001-25-000004", "0002-25-000010"}
    assert pd.read_csv(output / "events_by_month.csv").n_incidents.sum() == 2
    reviews["decision"] = "rejected"
    reviews.to_csv(review_path, index=False)
    run("analysis")
    assert pd.read_csv(output / "events_by_month.csv").n_incidents.sum() == 1


def test_zero_events_replace_previous_statistics(offline_pipeline):
    run, processed, output, _ = offline_pipeline
    run("all")
    index_path = processed / "filings_index.csv"
    index = pd.read_csv(index_path, dtype=str)
    index.loc[index.form.str.startswith("8-K"), "items"] = "2.02"
    index.to_csv(index_path, index=False)
    run("events")
    run("analysis")
    assert pd.read_csv(processed / "cyber_8k_candidates.csv").empty
    assert pd.read_csv(processed / "cyber_8k_events.csv").empty
    for name in ["events_by_month", "events_features_by_item", "events_materiality"]:
        assert pd.read_csv(output / f"{name}.csv").empty
    sectors = pd.read_csv(output / "events_by_sector.csv")
    assert sectors.n_incidents.tolist() == [0, 0]
    assert sectors.n_companies.sum() == 2
    assert pd.read_csv(output / "governance_vs_incident.csv").incident_rate_with.eq(0).all()


def test_short_item_stops_before_properties():
    short = "Item 1C. Cybersecurity. See our risk factors."
    text, status = tenk.extract_item1c(short + " Item 2. Properties. " + "buildings " * 100)
    assert (text, status) == (short, "too_short")


def test_rejected_filing_cannot_link_two_incidents(offline_pipeline):
    run, processed, output, _ = offline_pipeline
    run("all")
    path = processed / "cyber_8k_candidates.csv"
    candidates = pd.read_csv(path, dtype={"cik": str, "disclosure_item": str})
    chain = candidates[candidates.disclosure_item.eq("1.05")].iloc[[0, 0, 0]].copy()
    chain["accession"] = ["first", "bridge", "last"]
    chain["filing_date"] = ["2025-01-01", "2025-04-11", "2025-07-20"]
    chain["disclosure_item"] = ["1.05", "8.01", "1.05"]
    chain["needs_manual_review"] = [False, True, False]
    chain.to_csv(path, index=False)
    for decision, count in [("rejected", 2), ("accepted", 1)]:
        pd.DataFrame([{"accession": "bridge", "decision": decision}]).to_csv(
            processed / "event_reviews.csv", index=False)
        run("analysis")
        assert pd.read_csv(output / "events_by_month.csv").n_incidents.sum() == count


def test_legacy_candidates_survive_review_migration(offline_pipeline):
    run, processed, _, _ = offline_pipeline
    run("all")
    path = processed / "cyber_8k_candidates.csv"
    legacy = pd.read_csv(path, dtype=str)
    legacy.assign(incident_id="old").to_csv(processed / "cyber_8k_events.csv", index=False)
    path.unlink()
    run("analysis")
    assert set(pd.read_csv(path).accession) == set(legacy.accession)
    assert set(pd.read_csv(processed / "cyber_8k_events.csv").disclosure_item) == {1.05}


def test_toc_does_not_disable_unbounded_body_fallback():
    body = "Item 1C. Cybersecurity. " + "controls " * 100
    text, status = tenk.extract_item1c("Item 1C. Cybersecurity. Item 2. Properties. " + body)
    assert status == "ok_no_end_marker"
    assert text == body.strip()


@pytest.mark.parametrize("statuses", [["ok", "too_short"], ["too_short"]])
def test_sample_uses_eligible_population(statuses):
    rows = pd.DataFrame([dict(cik="01", ticker="A", accession=str(i), cohort="Y1",
                              lead_role="CISO", reports_to="CEO", status=status)
                         for i, status in enumerate(statuses)])
    sample = analysis.validation_sample(rows)
    assert sample.accession.tolist() == rows.loc[rows.status.eq("ok"), "accession"].tolist()
    assert "manual_lead_role" in sample


def test_v2_analysis_uses_v2_inputs_and_overrides_without_touching_inputs(offline_pipeline, tmp_path, monkeypatch):
    from src import overrides
    run, P, O, _ = offline_pipeline
    run("all")
    ev = pd.read_csv(P / "cyber_8k_events.csv", dtype={"cik": str})
    first = ev[ev.is_first_disclosure].iloc[0]
    mat = tmp_path / "mat.csv"
    pd.DataFrame([{"incident_id": first.incident_id, "first_105_url": first.url, "first_105_code": "material",
                   "financial_first": "not_material", "last_url": first.url, "last_code": "material",
                   "financial_last": "not_material"}]).to_csv(mat, index=False)
    flags = tmp_path / "flags.csv"
    flags.write_text("case_id,incident_id,accession,level,field,manual_value,basis\n", encoding="utf-8")
    monkeypatch.setattr(overrides, "MAT_FILE", mat)
    monkeypatch.setattr(overrides, "FLAG_FILE", flags)
    v1_out = {f.name: f.read_bytes() for f in O.glob("*.csv")}
    for name in ("tenk_item1c", "governance_features"):
        (P / f"{name}_v2.csv").write_bytes((P / f"{name}.csv").read_bytes())
    inputs = {f.name: f.read_bytes() for f in P.glob("*.csv")}

    run("analysis")                                   # auto -> v2, because the _v2 files exist
    assert {f.name: f.read_bytes() for f in P.glob("*.csv")} == inputs           # no input rewritten
    assert {n: (O / n).read_bytes() for n in v1_out} == v1_out                    # v1 outputs untouched
    m = pd.read_csv(O / "events_materiality_v2.csv")
    assert m.set_index("materiality_statement").loc["material", "n"] == 1         # was "undetermined" (auto)
    b = pd.read_csv(O / "events_materiality_by_basis_v2.csv")
    row = b[(b.filing == "first") & (b.basis == "financial") & (b.code == "not_material")].iloc[0]
    assert (row.n, row.n_manual) == (1, 1)
    filings = pd.read_csv(O / "events_filings_v2.csv")
    assert set(filings.materiality_source) == {"manual", "auto"}
    for f in ["governance_by_sector_v2.csv", "boilerplate_similarity_v2.csv", "governance_vs_incident_v2.csv"]:
        assert (O / f).exists(), f

    run("analysis", "--universe", "sp500", "--analysis-input", "v1")              # explicit fallback to old inputs
    assert pd.read_csv(O / "events_materiality.csv").set_index("materiality_statement").index.tolist() == \
        sorted(pd.read_csv(P / "cyber_8k_events.csv").query("is_first_disclosure").materiality_statement.unique())


def test_auto_analysis_ignores_stale_v2_files_when_10k_tables_are_rebuilt(offline_pipeline):
    import run_all
    run, P, O, _ = offline_pipeline
    run("all")
    for name in ("tenk_item1c", "governance_features"):
        (P / f"{name}_v2.csv").write_bytes((P / f"{name}.csv").read_bytes())
    assert run_all.analysis_inputs(P, "auto", True)[2] == "_v2"
    assert run_all.analysis_inputs(P, "auto", True, refreshed_10k=True)[2] == ""
    assert run_all.analysis_inputs(P, "v1", True)[2] == ""
    assert run_all.analysis_inputs(P, "v2", False)[3] is False


def test_v3_analysis_inputs_prefer_v3_then_v2(tmp_path):
    import pytest
    import run_all
    P = tmp_path
    with pytest.raises(SystemExit):
        run_all.analysis_inputs(P, "v3", True)
    for f in ("tenk_item1c_v2.csv", "governance_features_v2.csv"):
        (P / f).write_text("x")
    assert run_all.analysis_inputs(P, "auto", True)[2] == "_v2"
    (P / "governance_features_v3.csv").write_text("x")
    assert run_all.analysis_inputs(P, "auto", True) == ("tenk_item1c_v2.csv", "governance_features_v3.csv", "_v3", True)
    assert run_all.analysis_inputs(P, "v2", True)[1] == "governance_features_v2.csv"
    assert run_all.analysis_inputs(P, "auto", True, refreshed_10k=True)[2] == ""
