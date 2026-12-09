from src.curate import board_reporting_freq, cyber_term_density
from src.features import reports_to
from src.tenk import extract_item1c


def test_reports_to_compound_titles_and_new_phrasings():
    assert reports_to("Our CISO reports directly to our Chief Legal and Administrative Officer and Secretary.") == "Legal"
    assert reports_to("Our CISO reports to our Chief Technology and AI Officer and oversees a team.") == "CTO"
    assert reports_to("Our CISO reports to our chief security officer (CSO), who leads security.") == "CSO"
    assert reports_to("Led by our Director of Information Security, a direct report to the Chief Information Officer.") == "CIO"
    assert reports_to("Our VP of Information Security reports to our Senior Vice President, IT.") == "Other executive"
    assert reports_to("The CISO reports to the Chief Information Officer, who reports to the CEO.") == "CIO"
    assert reports_to("We maintain a cybersecurity program.") == "Unspecified"

RISK_TEXT = "Our business faces many risks including market, credit and liquidity risk. " * 60
SECTION = "Item 1C. Cybersecurity\nOur CISO leads our cybersecurity program and information security team. " * 1 + \
    "We assess cybersecurity threats and report to the Audit Committee. " * 20


def test_extractor_skips_quoted_cross_reference_in_risk_factors():
    text = ("Item 1A. Risk Factors\n" + RISK_TEXT + 'See “Item 1C. Cybersecurity” for more.\n' + RISK_TEXT +
            "\n" + SECTION + "\nItem 2. Properties\nWe lease offices.")
    seg, status = extract_item1c(text)
    assert status == "ok"
    assert seg.startswith("Item 1C. Cybersecurity\nOur CISO")
    assert "liquidity" not in seg


def test_extractor_ignores_running_page_header_inside_section():
    body = "We assess cybersecurity threats and report to the Audit Committee. " * 20
    text = ("Item 1C. Cybersecurity\n" + body + "\n12\nPart I - Item 1C. Cybersecurity\n" + body +
            "\nItem 2. Properties\nWe lease offices.")
    seg, status = extract_item1c(text)
    assert status == "ok"
    assert len(seg.split()) > 400  # Both halves kept.


def test_board_reporting_freq_highest_frequency_wins():
    text = ("Our CISO briefs the Audit Committee quarterly on cybersecurity. "
            "The full Board receives an annual update.")
    assert board_reporting_freq(text) == "quarterly_or_more"


def test_board_reporting_freq_ignores_annual_report_and_non_board_sentences():
    text = ("This Annual Report on Form 10-K describes our program. "
            "Employees complete annual training. The Board periodically reviews cybersecurity reports.")
    assert board_reporting_freq(text) == "periodic_unspecified"


def test_board_reporting_freq_not_mentioned():
    assert board_reporting_freq("We maintain a cybersecurity program.") == "not_mentioned"
    assert board_reporting_freq("") == "not_mentioned"


def test_cyber_term_density():
    assert cyber_term_density("cybersecurity risk " * 10) == 500.0
    assert cyber_term_density("") == 0.0
