**English** | [简体中文](README.zh-CN.md)

# Cyber Governance Atlas

**An independent, personal data analysis and visualization project.** It reads what U.S. listed companies say about cybersecurity in their annual reports (10-K, Item 1C) and in their incident reports (8-K, Item 1.05), turns that text into comparable figures, and presents the results as an interactive bilingual website.

![Home page of the Cyber Governance Atlas (English, light theme)](docs/img/homepage-en.png)

*Home page, first screen (version 9, 9 Dec 2026).*

## Contents

- [View online](#view-online)
- [At a glance](#at-a-glance)
- [Questions and main findings](#questions-and-main-findings)
- [Using the website](#using-the-website)
- [Data sources](#data-sources)
- [Tools used](#tools-used)
- [How the analysis works](#how-the-analysis-works)
- [Limitations](#limitations)
- [Local review (optional)](#local-review-optional)
- [Repository layout](#repository-layout)
- [Contributing and feedback](#contributing-and-feedback)
- [License](#license)
- [Disclaimer](#disclaimer)

## View online

**Website:** [https://dzsmg.github.io/cyber-governance-atlas/](https://dzsmg.github.io/cyber-governance-atlas/)

Open the link in any modern browser. You do not need to install anything or run any code: all the data the website uses is already built and stored in this repository.

## At a glance

| Item | Value | Where the number comes from |
|---|---|---|
| Companies in the sample | 2,542 (2,444 with a 10-K) | `web/data/site.json` → `summary` |
| Item 1C sections read | 6,948 usable, of 7,100 filings | `web/data/site.json` → `summary` |
| Companies in the "latest filing" view | 2,433 | `web/data/site.json` → `summary.latest` |
| 10-K filing dates covered | 23 Jan 2024 – 30 Nov 2026 | `data/curated/russell3000_v3/disclosures.csv` |
| Incident reports (Item 1.05 8-K) | 35, first filed 18 Dec 2023 – 23 Sep 2026 | `data/curated/russell3000_v3/events.csv` |
| Hand-labelled filings used to check the coding | 150 (100 development, 50 test) | `data/labels/split_v4.csv` |

The sample is the holdings list of the iShares Russell 3000 ETF (IWV) as of 4 Dec 2026, used as a stand-in for the Russell 3000 index.

## Questions and main findings

The project asks three plain questions:

1. **Who is accountable?** Do companies say who leads cybersecurity and to whom that person reports?
2. **What do they actually do?** Which practices (frameworks, testing, vendor checks, insurance and so on) do they describe?
3. **What happens when something goes wrong?** How do companies word their incident reports, and how does that wording change over time?

What the data show. Every figure below is checked against the files listed. Figures for features marked "use with caution" are flagged.

- **Two-thirds do not state the reporting line.** Only 32.5% of the 2,433 companies say whom their security lead reports to; 67.5% do not. (Home page, Exhibit 1; `web/data/site.json`.)
- **Fewer than half name a CISO:** 47.8%. **57.7% cite the NIST framework.** (Exhibit 1.)
- **About 72% describe a vendor or third-party risk program** (72.3% of the 2,431 latest filings with usable text). (`data/curated/russell3000_v3/disclosures.csv`, `is_latest` and `text_usable` rows.)
- **Half re-file nearly the same text:** 50.7% of companies' latest Item 1C is over 95% identical to the previous year's. (Exhibit 1.)
- **Only 4.4% tag cyber risk as material** in their machine-readable XBRL data. (Exhibit 1.)
- **At least 22.5% mention a past incident.** This feature is marked "use with caution": the rule misses some mentions, so the true share is likely higher. (`web/data/site.json` → `summary.prior_incident`; `data/labels/feature_tiers_v3_rev1.csv`.)
- **Incident case studies.** The 35 incidents each have a page; 34 of them include a share-price chart (the 35th, COR-2, is a pointer to the COR page). These pages are descriptive only. Across the 34, the median move over the two trading days around the first incident report was −1.0%, and 24 companies did worse than their sector fund. These figures do not show cause and effect: the sample is small, and other news often moved the price at the same time. (Computed from `web/data/prices/`: close the day before the filing to close the day after.)

## Using the website

- **Language and theme:** use the EN / 中文 switch and the sun icon at the top right. The two languages show the same content.
- **Sections:** the top menu jumps to each part: who leads, board oversight, company size, change over time, XBRL tags, incidents, an outside benchmark and conclusions.
- **Exhibits:** every chart has a numbered title, a plain-language headline and a source line underneath. Hover over a bar or point to see the exact value and sample size.
- **Incident pages:** open any company in the Incidents section. Each page has a timeline of the company's own filings, quotes taken word for word from those filings with links to the SEC, a "materiality" track showing how the company described the impact, and, where available, a cost chart and a share-price chart.
- **Caution tags:** a figure tagged "caution" comes from a feature whose automatic coding is less reliable. Read it as a rough indication.

## Data sources

| Source | What it provides | Terms |
|---|---|---|
| [SEC EDGAR](https://www.sec.gov/edgar) | 10-K, 10-Q and 8-K filings, Inline XBRL cybersecurity tags (`cyd`), SEC comment letters | U.S. government public records. Automated access follows the SEC's fair-access policy and needs a contact header, which each user sets for themselves. |
| [iShares IWV holdings](https://www.ishares.com/) | The list of companies used as the sample | Published fund holdings; used only to define the sample. |
| [Tiingo](https://www.tiingo.com/) | Daily adjusted closing prices for the case-page charts | Data comes from Tiingo. The site shows only indices rebased to 100; raw prices are not published or offered for download. Check Tiingo's terms before any public release. |
| [TradingView](https://www.tradingview.com/) widget | The "share price" card in the Benchmark section, on the GitHub Pages site only | Loaded from TradingView in your browser and shown with TradingView's credit; prices may be delayed. Nothing from it is stored in this repository. |
| Company websites and Wikipedia / Wikimedia Commons | Company logos on the incident pages | Logos are their owners' trademarks and are shown for identification only. |
| Reuters, Bloomberg, AP, CNBC, S&P Global (via bylined reposts) | Dated news context and intraday price figures on case pages | Only quoted briefly, with the byline, date and a link. |
| Government sources (e.g. CISA, Federal Register, state attorneys general, U.S. Department of Justice decisions as reported in filings) | Official context for specific incidents | Public records, linked at the point of use. |

## Tools used

- **Python** (3.10 or later; built with 3.14): pandas, requests, BeautifulSoup and lxml for collecting and parsing filings; scikit-learn and SciPy for text similarity and statistics; Pillow for logo images; pytest for tests.
- **SQLite** for a local copy of the processed data (`data/item1c.sqlite`).
- **A static website**: a single HTML page with charts drawn in D3.js. It needs no server-side code. On every update, a GitHub Actions workflow (`.github/workflows/pages.yml`) publishes the page and its pre-built data to GitHub Pages. The workflow does not collect any data and uses no keys.

## How the analysis works

1. **Collect.** Fetch every 10-K for the sample companies from SEC EDGAR, cut out Item 1C, and read the XBRL cybersecurity tags. Find cybersecurity 8-K reports, including all Item 1.05 filings.
2. **Code the text with rules.** A fixed set of written rules marks each Item 1C for 24 features, such as "names a CISO", "states the reporting line" or "cites NIST".
3. **Check the rules against people.** 150 filings were labelled by hand and split into 100 for developing the rules and 50 for testing. The rules were frozen (version `rules-v3 750621f`) before they were scored once on the test set.
4. **Grade each feature.** On that test, 17 features were graded **usable** and 7 **use with caution** (`data/labels/feature_tiers_v3_rev1.csv`). The site labels caution features wherever they appear.
5. **Describe incidents case by case.** Each incident page is built from the company's own filings. Quotes are checked word for word against the SEC copies by a script. Changes in how materiality is described are hand-coded and kept separate from the automatic coding.
6. **Share prices as context only.** Price charts show the company, the S&P 500 fund (SPY) and a sector fund, all rebased to 100 on the first disclosure day. There is no event study, no "abnormal return" estimate and no statistical test.

## Limitations

- **One person did the labelling.** There is no second labeller yet, so agreement between labellers has not been measured.
- **Small, non-random checks.** The test set has 50 filings; features with few positive examples are graded "caution" at best.
- **The rules miss things.** For example, the "mentions a past incident" rule under-counts, and several incident pages note where a company named its incident in Item 1C but the rule did not catch it. The site explains these cases in text and does not alter the coded data.
- **Annual and incident reports use different wording.** The 10-K and the 8-K are written for different purposes, so they cannot be compared one-to-one.
- **The sample is a snapshot.** Company membership comes from a single holdings list dated 4 Dec 2026, not from the index as it stood each year.
- **News figures and closing prices differ.** Media often quote intraday moves; the charts use daily closing prices. Case pages say which is which.
- **Incident pages cover only 35 incidents,** and 34 have price charts. They are examples, not a representative sample.

## Local review (optional)

**Most readers can skip this section.** The website above is enough to see every result. These steps are only for people who want to check the work themselves by rebuilding the data from the original sources.

To do so you need:

- your **own** SEC contact details for `SEC_USER_AGENT` (the SEC asks automated users to identify themselves; nobody's details are included in this repository);
- your **own** Tiingo API key, only if you want to rebuild the price charts (please check Tiingo's terms);
- time and disk space: the full download from SEC EDGAR is about 40 GB and takes many hours.

Steps:

1. Install Python 3.10 or later, then install the packages:

   ```bash
   pip install -r requirements.txt
   ```

2. Copy `.env.example` to `.env` and fill in your own values. Never commit `.env` or any key file; `.gitignore` already excludes them.
   - `SEC_USER_AGENT`: the contact header the SEC requires for automated requests, in the form "Name email". Set it to your own details.
   - `TIINGO_API_KEY`: only needed to rebuild the price charts.
3. Run the tests, which use offline fixtures:

   ```bash
   python -m pytest -q
   ```

4. Rebuild the data. A trial run on 10 companies comes first; the full run downloads tens of gigabytes and takes a long time.

   ```bash
   python run_all.py --step all --limit 10
   python run_all.py --step all
   python build_curated.py --rules v3
   python build_web_data.py
   ```

5. View the site locally:

   ```bash
   python -m http.server 8765 --directory web
   ```

   Then open `http://127.0.0.1:8765/index.html`.

Detailed notes on each pipeline step (in Chinese) are kept in [docs/PIPELINE.zh-CN.md](docs/PIPELINE.zh-CN.md). What is and is not stored in this repository is listed in [docs/REPO_PLAN.md](docs/REPO_PLAN.md).

## Repository layout

```text
item1c-pipeline/
├── README.md, README.zh-CN.md   this overview, in two languages
├── LICENSE                      MIT license
├── .github/workflows/pages.yml  publishes the website to GitHub Pages (no data collection, no keys)
├── run_all.py                   main pipeline: sample → filings → Item 1C → features → 8-K events → analysis
├── build_curated.py             builds the cleaned tables in data/curated/
├── build_web_data.py            builds the website data in web/data/
├── src/                         pipeline code (SEC client, text extraction, feature rules)
├── scripts/                     checks, labelling tools and case-page builders (scripts/cases/)
├── tests/                       automated tests
├── web/
│   ├── index.html               the website (one page, D3 charts)
│   ├── DESIGN.md                design rules for the page
│   └── data/                    data the page loads (prices only as rebased indices)
├── data/                        local data; raw downloads and caches are not committed
│   ├── labels/                  hand labels, test split and feature grades
│   └── curated/                 cleaned tables used by the website
└── docs/                        screenshots and the detailed pipeline notes
```

## Contributing and feedback

This is a personal project, but corrections are welcome, especially wrong figures, broken source links or misread filings. See [CONTRIBUTING.md](CONTRIBUTING.md). Contact: open an issue on this repository, or reach the author through the GitHub profile [@DZSMG](https://github.com/DZSMG).

Author: DZSMG.

## License

The code and the original content of this repository (the analysis, text, charts and hand labels) are released under the [MIT License](LICENSE).

The MIT License does **not** cover third-party material, which keeps its own terms or belongs to its owners:

- SEC filings and the text quoted from them (public records);
- share-price data from Tiingo, shown only as rebased indices, and the TradingView widget;
- news articles, which are only linked and briefly quoted;
- company names and logos, which are their owners' trademarks.

See [Data sources](#data-sources) for each source's terms.

## Disclaimer

- **For education and portfolio purposes only.** This project is not investment advice, and it does not recommend buying, selling or holding any security.
- **No forecasts.** Nothing here predicts future share prices or company results. Past price movements do not indicate future performance.
- **Public data, possibly imperfect.** All data come from public sources and may contain errors, omissions or delays. Check the original filings before relying on any figure.
- **Automatic coding can be wrong.** Features are coded by rules and checked on a small hand-labelled sample. Figures marked "caution" should be read with particular care.
- **Descriptive, not causal.** Incident pages and price charts describe what happened around each disclosure. They do not claim that a disclosure caused a price move.
- **Trademarks.** Company names and logos belong to their owners and are used only to identify the companies. This project is not affiliated with, sponsored by or endorsed by any company shown or any data provider.
- **Not professional advice.** Nothing here is legal, compliance, accounting or consulting advice.
