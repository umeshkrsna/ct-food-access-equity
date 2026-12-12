# Connecticut Food Access Equity Dashboard

A runnable Python analysis and interactive browser dashboard for exploring food access, income, and transportation. The December 2026 rebuild adds validation, explicit provenance, reproducible exports, and a complete dashboard to the earlier pipeline.

![Dashboard preview — synthetic demonstration](evidence/dashboard-desktop.jpg)

## Open or run

Download [docs/index.html](docs/index.html) and open it in a browser. Everything is embedded; no server, account, CDN, or API key is needed. GitHub's file view displays source; download the file to use the dashboard.

Rebuild with Python 3.10 or newer. No packages are required:

```bash
python pipeline.py --demo
python build_dashboard.py
python -m unittest discover -s tests -v
```

The dashboard offers county and metric filters, county rankings, income/access comparison, income-group summaries, exact-value tables, and a CSV download for the selection. It works on desktop and mobile. The explanatory table accompanies the chart for keyboard and screen-reader access.

## Data status

**The committed dashboard uses 96 synthetic tracts in eight legacy counties, generated with seed 42. These are not actual Connecticut measurements, actual Census tract identifiers, or evidence of stakeholder impact.** Food-insecurity and transport percentages are synthetic too. The original source files and Tableau workbook were not supplied. This is a browser dashboard, not a claimed Tableau workbook.

Real input mode never substitutes synthetic records. See [data/README.md](data/README.md), [data/manifest.example.json](data/manifest.example.json), and [methodology](METHODOLOGY.md).

```bash
python pipeline.py --data-dir data/real --manifest data/real/manifest.json --out output-real
python build_dashboard.py --input output-real/dashboard.json --out dashboard-real.html
```

## Evidence you can inspect

| Artifact | Purpose |
| --- | --- |
| [Dashboard](docs/index.html) | Complete interactive application; download to open |
| [County CSV](output/counties.csv) | Dashboard-ready data; also importable into Tableau or Power BI |
| [Tract CSV](output/tracts.csv) | Reproducible cleaned demonstration records |
| [Income groups](output/income_groups.csv) | Derived descriptive comparison |
| [Provenance](output/provenance.json) | Demonstration status, seed, and declared geography |
| [Unit tests](tests/test_pipeline.py) | Duplicates, missing joins, numeric bounds, weighting, geographic mismatch |
| [Browser checks](evidence/browser-qa.json) | Recorded filter, export, and responsive checks |
| [Evidence run](evidence/run.json) | Actual test results, commands, output hashes, environment |

## What changed from v1

The previous implementation is preserved at [legacy/pipeline_v1.py](legacy/pipeline_v1.py) for reference. The new entry point removes silent real/synthetic mixing and hard-coded racial insecurity statistics; distinguishes tract shares from population shares; names weighted income correctly; and rejects unsupported geography, malformed numbers, duplicate IDs, and incomplete county joins.

## Free hosting

The standalone dashboard is ready for GitHub Pages: repository **Settings → Pages → Deploy from a branch → main → /docs**. This commit prepares the dashboard; it does not enable Pages or claim a live URL. Check `docs/index.html` after rebuilding before replacing a published copy.

## Interpretation

This work demonstrates analytical engineering and information design. LILA is an area-level flag; it does not diagnose any household. Cross-sectional plots establish no causal relationship. Validate geography and reference years before using source data for a real decision. No clinical, customer, or policy outcomes are asserted.
