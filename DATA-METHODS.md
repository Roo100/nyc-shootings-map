# Data and methodology

**Visualizing Uneven Public Safety: Shooting Distribution and Redistribution in New York City, 2016–2026**

Raven O'Joy Leigertwood | John Jay College of Criminal Justice | December 2026 research edition

Documentation reconciliation: December 17, 2026. The original 2010 NTA methodology is preserved unchanged under [`archive/2010-nta/DATA-METHODS.md`](archive/2010-nta/DATA-METHODS.md). The original research brief and presentation remain historical records.

## Research design and scope

The research examines the distribution of recorded shooting incidents across New York City, changes in neighborhood counts and proportional shares of citywide incidents, and the persistence of spatial concentrations. The unit of observation is a recorded shooting incident; counts are aggregated to 2020 Neighborhood Tabulation Areas (NTAs). NTAs are statistical geographies defined by NYC Department of City Planning and approximate neighborhoods. The analysis retains 262 statistical areas, including areas with no resident population.

The annual series covers January 1–December 31, 2016–2025. The matched-period series covers January 1–September 30 of each year, 2016–2026. Principal comparisons are full-year 2021 versus 2025 and matched January–September 2025 versus 2026. The incomplete 2026 year is excluded from full-year comparisons. The original December 5 snapshot is retained; no new incident records are introduced by this reconciliation.

## Source data and geographic assignment

The master dataset is [`data/nta2020-research.json`](data/nta2020-research.json), generated December 5, 2026 at 22:30:13 UTC from the NYPD Shootings (2006–Present) incident dataset (`5ucz-vwe8`) and NYC Planning 2020 NTA boundaries (`9nt8-h7nd`). The original source SHA-256 is `93acc635998152705f7ad55b71737578ba42332dffe5622ad6c4f9ea2887d09e`; boundary SHA-256 is `6d8f5ee8654ad1ffd6ea3975d50287102b2e98375c641bcd9dc23705a82edfc8`. The master SHA-256 recorded in the demographic and spatial validation files is `cdc2ae473551de112e30bd98ac6287443e053ea53bad163d11e1e0856d3e8422`.

The rebuild script checks source fields, unique incident keys, valid geographic features and geographic coverage. Shapely point-in-polygon assignment includes points covered by polygon boundaries. The coordinate order is corrected only when the original order falls outside the specified NYC bounds and the swapped order lies within them (longitude −74.5 to −73.5; latitude 40.3 to 41.1, exclusive endpoints). When multiple polygons cover a point, an interior match takes precedence, followed by reported borough and stable NTA code ordering. The current master records no boundary ties. Records outside the boundaries remain unassigned.

| Year | Annual source | Annual assigned | Jan–Sep source | Jan–Sep assigned |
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
| 2025 | 688 | 688 | 553 | 553 |
| 2026 | — | — | 489 | 485 |

All 10,271 annual records are assigned. Four matched-period 2026 records are outside the NTA boundaries. These remain in citywide source totals and share denominators. Their NTA locations cannot be inferred. The December 2026 counts represent the saved source extract; a future extract may contain revisions.

## Borough reporting harmonization

On May 20, 2026, NYPD announced implementation of Patrol Borough Bronx North (PBXN) and Patrol Borough Bronx South (PBXS). The saved source reporting categories contain 101 PBXN and 91 PBXS incidents for January–September 2026. For a derived geographic-borough summary, map Bronx, PBXN and PBXS to Bronx, using case-insensitive matching; retain the original labels and counts. The combined source count is 192 (2025: 260; change −68, −26.2%). This derived reporting summary does not reassign any incident to an NTA. The geographic borough field used for dashboard filters is supplied by the 2020 NTA boundaries. Record-level agreement between reported patrol commands and geographic assignment has not been independently tested in this review. See the [official NYPD announcement](https://www.nyc.gov/site/nypd/news/PR008/commissioner-tisch-launches-new-patrol-boroughs-bronx-north-bronx-south).

## Count and share comparisons

For NTA i and period t, the share is 100 × assigned incident count(i,t) / citywide source total(t). Absolute change is comparison count minus baseline count. Share change is the difference between unrounded percentage shares, expressed in percentage points. Percentage count change uses the baseline count as denominator when positive; a zero baseline makes percentage change undefined.

| Category | Rule |
|---|---|
| Improved | Count falls and citywide share does not rise |
| Redistribution | Count falls and citywide share rises |
| Worsened | Count rises |
| Equal positive counts | Identical positive counts in both periods |
| Zero in both periods | Both counts are zero |

The dashboard excludes areas with zero counts in both selected periods from the scatter plot. All 262 areas remain in the master data and classification tables. The number of areas with fewer incidents includes Improved and Redistribution. Filtered totals represent assigned incidents in the displayed NTAs; citywide source totals include unmatched records and remain unchanged by filters.

## Exploratory spatial statistics

The Getis-Ord Gi* results use symmetric binary eight-nearest projected centroid neighbor weights, including self, with a two-sided normal approximation and Benjamini–Yekutieli adjustment by period at q ≤ .05. Sensitivity checks use four and twelve nearest neighbors. The four period results are retained as exploratory local spatial statistics. This specification is distinct from the original ArcGIS Optimized Hot Spot Analysis; equivalence has not been demonstrated. Persistent hotspots are areas significant as high-count clusters in both compared periods. No cold spots are reported under the principal specification. The published results files contain 1,048 area-period observations.

## Demographic context

The fixed 2020–2024 American Community Survey (ACS) five-year estimates are aggregated from 2,327 whole 2020 census tracts using the official tract-to-2020-NTA equivalency. Race and Hispanic origin use B03002 (total population), education B15003 (age 25 and older), labor force B23025 (civilian labor force for unemployment), and poverty B17001 (population for whom poverty status is determined). Counts and approximate 90% count margins of error are retained. The count MOE approximation uses the root sum of squares of component MOEs across disjoint cells and tracts; covariance is unavailable. Percentage MOEs have not been computed. Undefined percentages, including those for zero eligible populations, remain null. Forty-eight zero-population areas are retained. Median household income is excluded because aggregation of tract medians does not produce a valid NTA median.

Nine citywide benchmark comparisons are recorded as matching at published precision. Individual neighborhood estimates have not been independently verified against NYC Planning profiles. The demographic reference period is fixed across all shooting-year selections. These contextual measures do not describe individual victims or offenders.

## Interpretation and reproducibility

Counts are not population-adjusted rates or measures of perceived safety. Redistribution describes relative concentration under the stated rules; it does not establish causal displacement, intervention effects or individual offending. Results depend on the selected geographic unit and spatial weights.

The combined CSV contains 262 records and 72 fields. Scripts, source digests and validation records are linked in the source inventory. Older 2010 NTA snapshots and methodology are historical materials; they are not substitutes for the current master dataset. The latest 20-slide presentation is the designated presentation edition. Its referenced Excel companion remains unrecovered and must be reconciled before hosting.

See `DATA-DICTIONARY.md`, `source-inventory.md`, `VALIDATION.md` and `CHANGELOG.md`.
