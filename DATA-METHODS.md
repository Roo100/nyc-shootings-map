# Data provenance and validation — December 5, 2026

## Scope

The unit of analysis is a shooting incident recorded by the NYPD, aggregated to the 2010 Neighborhood Tabulation Area (NTA) geography. The dashboard offers two mutually exclusive modes: full calendar years 2016–2025 and January 1–September 30 for each year 2016–2026. Default: 2025 versus 2026 matched periods. The full-year default remains 2021 versus 2025.

## Sources

- NYPD Shootings (2006–Present): https://data.cityofnewyork.us/d/5ucz-vwe8
- Official bulk export: https://data.cityofnewyork.us/api/v3/views/5ucz-vwe8/export.csv?accessType=DOWNLOAD
- 2010 NTA boundary layer: https://github.com/nycehs/NYC_geography/blob/master/NTA.geo.json
- Full-year snapshot generated: 2026-12-05T22:13:17.231Z
- Matched-period snapshot generated: 2026-12-05T22:16:30.924Z
- Chart rendering: local Chart.js 4.4.1 (MIT license in vendor/).

## Reconciliation

| Year | Full-year source | Full-year spatially assigned | Jan–Sep source | Jan–Sep spatially assigned |
|---|---:|---:|---:|---:|
| 2016 | 997 | 997 | 784 | 784 |
| 2017 | 789 | 789 | 601 | 601 |
| 2018 | 754 | 754 | 573 | 573 |
| 2019 | 777 | 777 | 608 | 608 |
| 2020 | 1532 | 1532 | 1162 | 1162 |
| 2021 | 1562 | 1562 | 1195 | 1195 |
| 2022 | 1294 | 1294 | 1043 | 1043 |
| 2023 | 974 | 974 | 759 | 759 |
| 2024 | 904 | 904 | 693 | 693 |
| 2025 | 688 | 687 | 553 | 552 |
| 2026 | — | — | 489 | 485 |

Totals are internally reconciled against the retrieved bulk export. This is not a claim that all historic annual counts have been independently audited. The 2025 full-year benchmark is 688; the January–September 2025 and 2026 benchmarks are 553 and 489. Unmatched records remain in the citywide denominator. A location cannot be inferred for unmatched records.

## Interpretation

For each neighborhood, share = neighborhood incident count divided by all citywide source incidents in the selected period. Redistribution means a lower absolute count but a larger citywide share. Classification uses unrounded shares. Equal-count neighborhoods are a separate category. Areas with zero incidents in both selected periods are not plotted. Citywide counts are not population-normalized rates and do not establish causal relationships or residents' experiences of safety.

## Demographic status

Previously embedded figures are not used in the interface because their reference year and coverage are not sufficiently documented. Race/ethnicity, employment and educational attainment must be reintroduced only with verified source, reference period, population universe and compatible geographic units. Candidate historical sources: https://data.cityofnewyork.us/d/rnsn-acs2 and https://data.cityofnewyork.us/d/8cwr-7pqn. The 2010 and 2020 NTA geographies are not interchangeable.

## Reproducibility

Snapshot scripts are in scripts/. Browser tests are in tests/. The stored snapshots permit the chart and filters to load without calling the live NYPD API or an external chart CDN. Future updates must retain matched reporting windows and verify the completeness of the cutoff period before publication.
