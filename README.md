# Cyber Governance Atlas

**English** | [简体中文](README.zh-CN.md)

![Home page of the Cyber Governance Atlas (English, light theme)](docs/img/homepage-en.jpg)

**An independent, personal data analysis and visualization project.** It reads what U.S. listed companies say about cybersecurity in their annual reports (10-K, Item 1C) and incident reports (8-K, Item 1.05), turns that text into comparable figures, and shows the results on an interactive bilingual website.

### [<u>Open the report</u>](https://dzsmg.github.io/cyber-governance-atlas/?lang=en)

**The charts are large. For the best experience, open the report in a desktop browser.** No installation is required. Switch between English and Chinese or between light and dark themes.

## What the filings tell us

The sample starts with 2,542 companies in the iShares Russell 3000 ETF holdings on 4 December 2026. Across three filing cohorts, 6,948 Item 1C sections were usable. The headline figures use one section per company, the latest usable one for each of 2,433 companies. Two come from an earlier cohort.

- **Who leads cybersecurity?** 1,162 companies (47.8%) mention a chief information security officer, while 1,046 (43.0%) identify a CISO as the lead. The rules identify a single management reporting line for 792 (32.6%).
- **How often does the board hear about cybersecurity?** 1,080 companies (44.4%) describe briefings at least quarterly.
- **How much wording carries over?** 1,208 of 2,369 comparable pairs (51.0%) exceed 0.95 similarity. The other 64 companies have no comparable pair.
- **What do incident disclosures say?** The 35 Item 1.05 records cover 34 issuers. Twelve describe a material event at the start of the record. Six describe a material financial impact at that point. The Cencora amendment links to the original disclosure.

## Explore the evidence

Select a finding to jump to its chart. Pin an industry comparison, open a year-by-year breakdown or filter incidents by the initial assessment. Search a company to compare it with peers, follow its SEC filing link or copy a comparison URL. [Open Microsoft’s comparison](https://dzsmg.github.io/cyber-governance-atlas/?lang=en&co=MSFT&peer=auto#benchmark) or [read with reduced motion](https://dzsmg.github.io/cyber-governance-atlas/?lang=en&motion=reduce).

## Data sources

[SEC EDGAR](https://www.sec.gov/edgar) (10-K, 8-K and XBRL tags; public records), [iShares IWV holdings](https://www.ishares.com/) (the sample list), [Tiingo](https://www.tiingo.com/) (daily prices, shown only as indices rebased to 100), a [TradingView](https://www.tradingview.com/) widget loaded in your browser, company logos for identification, and briefly quoted news and government sources, each linked where used. Logos are their owners' trademarks; Tiingo and TradingView data keep their own terms, and raw prices are not published.

## Methods and limitations

Python extracts filing sections and applies 24 rules. The original evaluation used 150 hand-labelled filings, with 100 for development and 50 held out. The report distinguishes 16 measures suitable for conclusions, seven to interpret cautiously and one withheld. The three-year panel covers 2,146 companies. The later two cohorts contain 4,441 valid filings for the XBRL materiality flag, including 194 positive flags (4.4%).

The results are **provisional**. Reporting lines for 876 companies await review. The report marks those profiles and links to original filings. One person labelled the original sample, so inter-rater agreement remains unmeasured. A missing match may reflect wording or extraction limits. These measures describe disclosure. They cannot establish operational security.

Item 1.05 does not capture all cyber disclosures. A separate review of Items 8.01 and 7.01 identified 344 filings at 128 companies, including follow-ups. These cannot simply be added to the case count. Prices provide context only.

## Build the published snapshot locally

GitHub Actions builds a static D3 site from the versioned files in `web/`. With Python 3, run these commands from the repository root. Use a fresh output directory because the builder replaces its output.

```bash
python scripts/build_pages_site.py --out _site
python scripts/prepublish_check.py _site
python -m http.server 8765 --bind 127.0.0.1 --directory _site
```

Open [the local report](http://127.0.0.1:8765/?lang=en). No data collection or keys are needed for this build. D3 and fonts load over the network. To embed the styles, scripts and data in one HTML file, run `python scripts/build_pages_site.py --single report.html`. Recomputing the research requires the original extracts and intermediate tables, which are outside this repository.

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
