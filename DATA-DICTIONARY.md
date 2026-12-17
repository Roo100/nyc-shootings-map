# Research data dictionary

December 2026 research edition | Documentation revision, December 17, 2026

## Master dataset and combined CSV

The master JSON holds period-specific source totals, assigned totals, raw borough reporting categories and area counts. The combined CSV is the authoritative public tabular companion; its 262 rows and 72 columns were reconciled against the current master. Names below follow actual stored fields or explicitly designated derived variables.

| Field or field family | Definition / denominator | Units / reference period |
|---|---|---|
| `code` / `nta2020` | Unique six-character 2020 NTA code | Text |
| `name` | 2020 NTA name | Text |
| `boro` / `borough` | Geographic borough from NTA boundary | Text |
| `type` / `nta_type` | NYC Planning NTA type code | Source category |
| `annual_2016` … `annual_2025` | Incidents assigned to NTA, calendar year | Count |
| `jan_sep_2016` … `jan_sep_2026` | Incidents assigned to NTA, Jan 1–Sep 30 | Count |
| `annual.cityTotals` / `ytd.cityTotals` | All citywide incidents in respective period, including unmatched | Count |
| `annual.matchedByYear` / `ytd.matchedByYear` | Incidents assigned to NTAs | Count |
| `boroughSourceTotals` | Raw reported source-borough counts by period | Count |
| proposed `borough_harmonized` | Derived borough grouping; PBXN and PBXS map to Bronx | Text; not a current physical field |
| `unmatchedDiagnostics` | Counts grouped by year and assignment failure reason | Count |
| `acs_period` | Fixed ACS five-year estimate period | 2020–2024 |
| `population` | Total population (B03002) | Persons |
| `white_nh`, `black_nh`, `asian_nh`, `other_nh`, `hispanic` | Mutually exclusive non-Hispanic race categories and Hispanic origin | Persons, B03002 |
| `age25plus`, `less_than_hs`, `bachelor_plus` | Education universe and selected attainment counts | Persons age 25+, B15003 |
| `age16plus`, `civilian_labor_force`, `employed`, `unemployed` | Labor force counts and associated population universe | Persons age 16+, B23025 |
| `poverty_universe`, `below_poverty` | Eligible population and number below poverty threshold | Persons, B17001 |
| `*_moe90` | Approximate 90% count margin of error corresponding to estimate | Persons |
| `white_nh_pct`, `black_nh_pct`, `asian_nh_pct`, `hispanic_pct`, `other_nh_pct` | Each count / total population × 100 | Percent |
| `less_than_hs_pct`, `bachelor_plus_pct` | Attainment count / population age 25+ × 100 | Percent |
| `unemployed_pct` | Unemployed / civilian labor force × 100 | Percent |
| `below_poverty_pct` | Below poverty / poverty universe × 100 | Percent |
| `tract_count` | Number of assigned whole 2020 tracts | Count |
| `annual_2021_2025_count_change`, `jan_sep_2025_2026_count_change` | Comparison assigned count − baseline assigned count | Incidents |
| `annual_2021_2025_share_change_pp`, `jan_sep_2025_2026_share_change_pp` | Comparison share − baseline share (each share uses all source incidents) | Percentage points |
| `annual_2021_2025_class`, `jan_sep_2025_2026_class` | Classification under documented rules | Category |

## Spatial results (`research/maps/gi-star-results.csv`)

| Field | Definition |
|---|---|
| `mode` | Annual or matched-period (`ytd`) |
| `year` | Reference year |
| `nta_code`, `nta_name` | 2020 NTA identifier and name |
| `count` | Assigned shooting count in period |
| `z_score` | Getis-Ord Gi* standardized statistic |
| `p_raw` | Two-sided normal-approximation p-value |
| `q_BY` | Benjamini–Yekutieli adjusted p-value by period |
| `classification` | Hot, Cold, or Not significant, according to direction and adjusted threshold; no Cold observations in the current principal results |
| `neighbors_including_self` | Number of areas contributing to local statistic after symmetrizing weights and including self |

## Missing values and presentation conventions

A recorded zero is a valid count. Missing or undefined demographic percentages remain null. Zero baseline count makes percentage count change undefined. Shares use citywide source totals even under dashboard filtering. Assigned totals only include geographically assigned incidents. Percentage-point change and percent count change are separate measures. All count MOEs are approximate; no percentage MOEs are supplied.

The master and combined CSV are retained unchanged in this reconciliation. New harmonized borough summaries would be separate derived outputs, subject to approval.
