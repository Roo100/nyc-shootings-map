# Source and research inventory

Visualizing Uneven Public Safety | December 2026 research edition

Documentation revision: December 17, 2026

## Statistical and geographic sources

| Source | Reference period | Use / verification |
|---|---|---|
| [NYPD Shootings (2006–Present), 5ucz-vwe8](https://data.cityofnewyork.us/resource/5ucz-vwe8) | Annual 2016–2025; Jan–Sep 2016–2026 | Incident-level source, distinct from the victim-level dataset; frozen December 5 extract |
| [Official bulk export](https://data.cityofnewyork.us/api/v3/views/5ucz-vwe8/export.csv?accessType=DOWNLOAD) | December 5, 2026 extract | SHA-256 recorded in master; current live extract may differ |
| [NYC Planning 2020 NTAs, 9nt8-h7nd](https://data.cityofnewyork.us/d/9nt8-h7nd) | 2020 geography | 262 statistical areas; boundary digest recorded in master |
| [2020 tract-to-NTA/CDTA equivalency, hm78-6dwm](https://data.cityofnewyork.us/d/hm78-6dwm) | 2020 geography | 2,327 tracts; crosswalk digest recorded in demographic validation |
| [ACS summary files](https://www.census.gov/programs-surveys/acs/data/summary-file.html) | 2020–2024 five-year | B03002, B15003, B23025, B17001; direct table links and checksums in demographic validation |
| [NYPD Bronx patrol structure announcement](https://www.nyc.gov/site/nypd/news/PR008/commissioner-tisch-launches-new-patrol-boroughs-bronx-north-bronx-south) | May 20, 2026 | Confirms PBXN and PBXS definitions and administrative change |

## Research files

- [Authoritative shooting master](data/nta2020-research.json)
- [Combined shooting and demographic CSV](research/demographics/nta2020_shooting_acs2024_companion.csv)
- [ACS aggregate CSV](research/demographics/nta2020_acs2024.csv) and [JSON](research/demographics/nta2020_acs2024.json)
- [Demographic validation](research/demographics/validation.json), [citywide benchmarks](research/demographics/citywide-benchmark.json), [crosswalk](research/demographics/tract_to_nta.csv)
- [Gi* results](research/maps/gi-star-results.csv), [spatial validation](research/maps/validation.json), [map directory](research/maps/)
- [2020 NTA rebuild](scripts/rebuild-nta2020.py), [ACS aggregation](scripts/build-nta2020-demographics.py), [spatial statistics/maps](scripts/build-spatial-maps.py), [browser acceptance test](tests/browser-acceptance.mjs)

## Scholarly references

Weisburd, D., Bushway, S., Lum, C., & Yang, S.-M. (2004). Trajectories of crime at places: A longitudinal study of street segments in the city of Seattle. *Criminology, 42*(2), 283–321. https://doi.org/10.1111/j.1745-9125.2004.tb00521.x (Pagination follows the OJP bibliographic record; publisher final pagination should be checked before a formal APA submission.)

Peterson, R. D., & Krivo, L. J. (2010). *Divergent social worlds: Neighborhood crime and the racial-spatial divide*. Russell Sage Foundation. https://www.russellsage.org/publications/book/divergent-social-worlds

Braga et al. (2019). Hot spots policing of small geographic areas effects on crime. *Campbell Systematic Reviews, 15*(3), e1046. https://doi.org/10.1002/cl2.1046 (Full author list to be confirmed before formal bibliography publication.)

Bowers, K., Johnson, S., Guerette, R., Summers, L., & Poynton, S. (2011). Spatial displacement and diffusion of benefits among geographically focused policing initiatives. *Campbell Systematic Reviews, 7*(1). https://doi.org/10.4073/csr.2011.3

These references inform interpretation of crime concentrations, neighborhood inequality and intervention-related questions. The research does not test their intervention effects or assert equivalence between street segments and NTAs.

## Research editions and access

- [December 2026 research page](https://roo100.github.io/nyc-shooting-redistribution-research-2026.html)
- [Dashboard](https://roo100.github.io/nyc-shootings-map/)
- [Historical brief](https://roo100.github.io/nyc-shooting-redistribution-brief.html) (retain unchanged)
- Authoritative presentation: `Leigertwood_Visualizing_Uneven_Public_Safety_Research_Refresh_December_2026.pptx` (20 slides; recovered from saved files; not yet hosted).
- Referenced Excel companion: `Leigertwood_NYC_Shooting_Redistribution_2020_NTA_December_2026.xlsx` (not recovered; do not substitute older workbook).
- Legacy 2010 NTA methodology preserved at [`archive/2010-nta/DATA-METHODS.md`](archive/2010-nta/DATA-METHODS.md); older snapshots remain historical.

The dashboard deployment completed successfully on December 5, 2026 ([run 47581339289](https://github.com/Roo100/nyc-shootings-map/actions/runs/47581339289)). A historical [browser acceptance test](https://github.com/Roo100/nyc-shootings-map/actions/runs/47580608580) passed on a prior branch commit. The deployed commit was verified against main in the prior audit. Current anonymous live-browser rendering and download behavior remain unverified.
