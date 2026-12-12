# Measures and decisions

The question is where access barriers warrant closer investigation. Intended readers include analysts, community organizations, and hiring reviewers assessing the workflow. The included outputs are a demonstration, not a policy recommendation.

## Calculations

- LILA tract share = 100 × count of tracts flagged `LILATracts_1And10=1` / number of tracts.
- Population living in LILA tracts = 100 × sum of tract population in flagged tracts / sum of all tract population. This is not a direct count of people with low access.
- Mean tract income = sum of tract median family income × tract population / sum of tract population. This is neither a county median nor a household-income distribution estimate.
- Mean tract poverty percentage is population-weighted. Input reference years and denominators need review before source-data analysis.
- Food insecurity, vehicle access, and SNAP percentages are read from the declared county inputs; none are estimated from tract race or income. No race-specific rates are fabricated.
- Income groups use fixed tract-income bands below $40k, $40k–$70k, and $70k+. These are illustrative descriptive bands, not official income eligibility thresholds. Empty bands have null percentages.

## Visual decisions

County rankings answer which areas differ on the selected measure. A scatter plot supports comparison of income and access without implying causality. Exact values appear in a semantic table. Filters highlight one county while preserving the wider comparison. Income groups remain statewide and are labelled as such.

White, forest green, slate text, and an orange selection marker extend the portfolio's restrained visual direction. A serif main heading gives the study a distinct editorial voice; Segoe UI keeps dense controls and tabular data readable. No fabricated geographic boundaries or map image is used. The dashboard is code-native and the screenshots are actual browser captures.

## Evidence and limits

The source tests include a hand-calculated weighted-income example where the result is $40,000, a 50% tract share, and a 25% population share. They also cover ID normalization, invalid inputs, reproducibility, missing joins, and geography rejection. Browser checks exercise filters, reset, selection export, page rendering, console health, and mobile overflow.

The original 2025 project's source datasets and Tableau workbook remain unavailable. This December 2026 implementation is a new portfolio extension. It provides reproducible engineering evidence; it does not establish real-world improvement or original user testing. Source-input runs should also inspect uncertainty, source comparability, denominator differences, and geographic coverage.
