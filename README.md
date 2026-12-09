# Cyber Governance Atlas

**English** | [简体中文](README.zh-CN.md)

![Home page of the Cyber Governance Atlas (English, light theme)](docs/img/homepage-en.png)

**An independent, personal data analysis and visualization project.** It reads what U.S. listed companies say about cybersecurity in their annual reports (10-K, Item 1C) and incident reports (8-K, Item 1.05), turns that text into comparable figures, and shows the results on an interactive bilingual website.

### [<u>Open the Link</u>](https://dzsmg.github.io/cyber-governance-atlas/)

No install and no code needed. It opens in any modern browser, on desktop or phone, in English or Chinese, light or dark.

## What it answers

1. **Who is accountable?** Do companies say who leads cybersecurity, and to whom that person reports?
2. **What do they actually do?** Which practices (frameworks, testing, vendor checks, insurance) do they describe?
3. **What happens when something goes wrong?** How do companies word their incident reports?

## Key findings

Sample: 2,542 companies (the iShares Russell 3000 ETF holdings of 4 Dec 2026), with 6,948 usable Item 1C sections and 35 incident reports. All figures are on the website with their sources.

- **Two-thirds do not state the reporting line:** only 32.5% say whom their security lead reports to.
- **Fewer than half name a CISO (47.8%);** 57.7% cite the NIST framework; about 72% describe a vendor or third-party risk program.
- **Half re-file nearly the same text:** 50.7% of latest Item 1C sections are over 95% identical to the year before.
- **Only 4.4% tag cyber risk as material** in their XBRL data.
- **Incident case pages are descriptive only.** Across 34 cases with price charts, the median two-day move around the first report was −1.0%. This does not show cause and effect.

Figures marked "caution" on the site come from rules that are less reliable; treat them as rough.

## Data sources

[SEC EDGAR](https://www.sec.gov/edgar) (10-K, 8-K and XBRL tags; public records), [iShares IWV holdings](https://www.ishares.com/) (the sample list), [Tiingo](https://www.tiingo.com/) (daily prices, shown only as indices rebased to 100), a [TradingView](https://www.tradingview.com/) widget loaded in your browser, company logos for identification, and briefly quoted news and government sources, each linked where used. Logos are their owners' trademarks; Tiingo and TradingView data keep their own terms, and raw prices are not published.

## Methods

1. Collect every 10-K for the sample, cut out Item 1C, and find cybersecurity 8-Ks.
2. Code each Item 1C for 24 features with fixed written rules.
3. Check the rules against 150 hand-labelled filings (100 to develop, 50 to test, scored once).
4. Grade features: 17 **usable**, 7 **use with caution**.
5. Build each incident page from the company's own filings, with quotes checked word for word against SEC copies.
6. Show share prices as context only: no event study and no forecasts.

## Tech

Python (pandas, scikit-learn, SciPy, pytest) for the pipeline; a static HTML page with D3.js charts; GitHub Actions publishes it to GitHub Pages. The workflow collects no data and uses no keys.

## Limitations

- One person did the labelling, so agreement between labellers is not measured.
- The test set is small (50 filings) and the rules miss some mentions.
- The sample is a single-day snapshot, and incident pages are examples, not a representative sample.
- Annual and incident reports are written for different purposes and cannot be compared one-to-one.

## Rebuild it yourself (optional)

Most readers can skip this. You need your own SEC contact header (`SEC_USER_AGENT`) and, for price charts only, your own Tiingo key. Copy `.env.example` to `.env` and never commit it. A full rebuild downloads about 40 GB.

```bash
pip install -r requirements.txt
python -m pytest -q
python run_all.py --step all --limit 10
python build_curated.py --rules v3
python build_web_data.py
python -m http.server 8765 --directory web
```

Then open `http://127.0.0.1:8765/index.html`. Raw downloads and intermediate tables are not stored in this repository; the commands above regenerate them.

## Feedback

Corrections are welcome (wrong figures, broken links, misread filings). See [CONTRIBUTING.md](CONTRIBUTING.md) or open an issue. Author: [@DZSMG](https://github.com/DZSMG).

## License

Code and original content are released under the [MIT License](LICENSE). It does **not** cover third-party material, which keeps its own terms: SEC filings and quoted text, Tiingo data and the TradingView widget, news articles, and company names and logos (their owners' trademarks).

## Disclaimer

- **Education and portfolio use only. Not investment advice.** Nothing here recommends buying, selling or holding any security.
- **No forecasts.** Nothing predicts future share prices or company results. Past price moves do not indicate future performance.
- **Descriptive, not causal.** Incident pages and price charts describe what happened around each disclosure; they do not claim a disclosure caused a price move.
- **Public data, possibly imperfect.** Data may contain errors, omissions or delays, and rule-based coding can be wrong. Check the original filings before relying on any figure.
- **Not professional advice.** Nothing here is legal, compliance, accounting or consulting advice.
- **Trademarks.** Company names and logos belong to their owners and are used only for identification. This project is not affiliated with, sponsored by or endorsed by any company or data provider shown.
