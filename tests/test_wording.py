import importlib.util
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("check_wording", ROOT / "scripts" / "check_wording.py")
cw = importlib.util.module_from_spec(spec)
spec.loader.exec_module(cw)


def test_reader_facing_text_has_no_forecast_causal_or_advice_wording():
    assert cw.check() == []


def test_checker_catches_forbidden_wording():
    assert cw.scan_text("Share prices will rise after a disclosure.")
    assert cw.scan_text("The disclosure caused the price to fall.")
    assert cw.scan_text("Investors should buy the stock.")
    assert cw.scan_text("预计股价将会上涨。")
    assert cw.scan_text("该披露导致股价下跌。")


def test_checker_skips_negated_wording():
    assert not cw.scan_text("This does not show that a disclosure caused a price move.")
    assert not cw.scan_text("No forecasts: nothing here predicts future prices.")
    assert not cw.scan_text("这不说明因果，也不作预测。")
    assert not cw.scan_text("不构成买入或卖出建议。")
