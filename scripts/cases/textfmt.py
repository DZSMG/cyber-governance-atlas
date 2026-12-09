"""English count agreement for generated case text (DESIGN.md §5.4), the Python twin of plural() in web/index.html."""


def plural(n, one, many=None):
    """plural(1, "filing") -> "filing"; plural(0 or 2, "filing") -> "filings"; irregulars: plural(2, "company", "companies")."""
    return one if abs(n) == 1 else (many or one + "s")


def count(n, one, many=None):
    """count(1, "annual report") -> "1 annual report"."""
    return f"{n} {plural(n, one, many)}"
