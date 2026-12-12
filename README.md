# Connecticut Food Access Equity Dashboard

A Python workflow for preparing Connecticut food-access data for visualization in Tableau.

## What is in this repository

- [pipeline.py](pipeline.py): loading, cleaning, geographic aggregation, merging, descriptive comparisons, and CSV export.
- [requirements.txt](requirements.txt): Python dependencies.

A Tableau workbook, published dashboard, original source CSVs, and measured stakeholder outcomes are not included in the current repository.

## Run

```bash
git clone https://github.com/umeshkrsna/ct-food-access-equity.git
cd ct-food-access-equity
pip install -r requirements.txt
python pipeline.py
```

## Real data and demonstration data

The loader checks these paths independently:

| Input | Expected file |
| --- | --- |
| USDA ERS Food Access Research Atlas | `data/food_access_research_atlas.csv` |
| Feeding America Map the Meal Gap | `data/map_the_meal_gap.csv` |
| ACS demographic data | `data/acs_ct_demographics.csv` |

**If a file is missing, that input is replaced with synthetic demonstration data.** A run can therefore mix real and synthetic inputs. The synthetic USDA generator creates 10,847 records; this is a demonstration size, not a verified count of Connecticut census tracts.

Source references:
- [USDA ERS](https://www.ers.usda.gov/data-products/food-access-research-atlas/)
- [Feeding America](https://map.feedingamerica.org/)
- [U.S. Census Bureau](https://data.census.gov/)

The input adapters expect the column names used in the script. Downloaded source files may need preparation before they match this schema.

## Workflow

1. Load each CSV or its synthetic fallback.
2. Normalize geographic identifiers and numeric columns.
3. Fill missing income values using county medians and assign income quintiles.
4. Aggregate tract-level inputs to county-level summaries.
5. Merge county food-insecurity measures and demographic fields.
6. Produce descriptive demographic comparisons.
7. Write the output CSVs.

## Outputs

| File | Content |
| --- | --- |
| `output/ct_food_insecurity_cleaned.csv` | Cleaned tract-level records |
| `output/ct_county_summary.csv` | County-level merged table |
| `output/ct_equity_gaps.csv` | Demographic comparison table |

## Interpretation limits

- The county food-insecurity percentages in the synthetic generator are hard-coded demonstration values. They are not verified findings from a source-data run.
- `step6_equity` assigns `insecurity_rate_pct` from a hard-coded dictionary, even when real input CSVs are present. These values must not be presented as estimated household rates or adjusted statistical findings.
- The demographic tract selection uses a 25% threshold. That does not establish a majority population.
- The field named `weighted_median_income` is calculated using a weighted mean of input income values; it is not a statistical weighted median.
- The current code does not fit a model that controls for county or establish causality.
- County/geographic definitions and dataset vintages should be reconciled before a real-data analysis is published.

The previous README's numerical findings and adjusted equity-gap claim are not retained as verified results.

## Portfolio

The project demonstrates data preparation, geographic information design, and an intended Tableau storytelling workflow. Add the actual workbook or published dashboard and a source-data provenance record before making dashboard-result claims.
