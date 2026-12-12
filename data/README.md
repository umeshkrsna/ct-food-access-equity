# Input contract

No real source datasets are bundled. The default build is explicitly synthetic. Do not relabel generated demonstration outputs as observed data.

Use CSV files with a header row, UTF-8 encoding, and these required columns. Additional source columns are ignored. Prepare source extracts to this schema and retain a documented transformation log; this is not an automatic adapter for every USDA/Census download.

| Filename | Required columns |
| --- | --- |
| food_access_research_atlas.csv | CensusTract, POP2010, MedianFamilyIncome, PovertyRate, LILATracts_1And10 |
| map_the_meal_gap.csv | FIPS, food_insecurity_rate |
| acs_ct_demographics.csv | FIPS, pct_no_vehicle, pct_snap_recipients |

- Tract IDs: 11-digit strings; county IDs: 5-digit strings. Missing leading zeros are normalized. Fractions, decimal notation, and scientific notation are rejected.
- Population must be a positive integer. Income must be positive. Percentages must be numbers from 0 to 100, not fractions from 0 to 1. LILA is 0 or 1.
- Missing/nonfinite values and duplicate identifiers cause an error. There is no hidden imputation.
- Non-Connecticut rows are excluded. Unknown Connecticut county codes cause an error. All three sources must cover exactly the same selected counties.
- This adapter uses the eight legacy counties and 2010 tract geography. Connecticut's newer nine planning regions are not interchangeable. Reaggregate with a justified crosswalk before mixing those inputs.
- `POP2010` is a historical tract population denominator, not current population. Interpret the resulting weighted means accordingly.

Copy the example manifest to `data/real/manifest.json` and replace every `REPLACE` value with the actual edition, URL, and preparation notes. The manifest records user declarations and hashes; it does not independently authenticate sources.

Primary references checked for this rebuild:

- [USDA download page](https://www.ers.usda.gov/data-products/food-access-research-atlas/download-the-data): 2019 LRAM uses 2010 tract geography; 2025 SRAM uses 2020 tracts.
- [USDA definitions](https://www.ers.usda.gov/data-products/food-access-research-atlas/documentation).
- [Census geography change notice](https://www.govinfo.gov/content/pkg/FR-2022-06-06/html/2022-12063.htm).
- [Feeding America](https://map.feedingamerica.org/) and [Census ACS](https://data.census.gov/): download rights and source vintages must be checked for the actual files used.
