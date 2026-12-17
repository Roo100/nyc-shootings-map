# Research validation record

December 16–17, 2026 | Approved documentation; review branch implementation

## Completed checks

| Test | Result | Basis |
|---|---|---|
| All annual counts | 10,271 source and assigned | Recomputed master area sums by year |
| January–September 2026 | 489 source, 485 assigned | Master counts and unmatched diagnostics |
| Combined CSV | 262 unique areas, 72 fields | CSV structure |
| Annual and matched count cells | 5,502 of 5,502 agree | Combined CSV compared to master |
| Spatial result counts | 1,048 of 1,048 agree | Gi* CSV compared to master |
| Annual classification totals | 100 improved, 47 redistribution, 25 worsened, 16 equal positive, 74 zero both | Recomputed on unrounded shares |
| Matched classification totals | 73 improved, 1 redistribution, 59 worsened, 30 equal positive, 99 zero both | Recomputed on unrounded shares |
| Principal hotspot counts | 26, 24, 26, 16; persistent 19 and 14 | Gi* CSV classifications, four periods |
| ACS coverage | 2,327 tracts; 262 NTAs; 48 zero-population areas | Existing repository validation record |
| ACS benchmark agreement | Nine measures match at published precision | Existing benchmark record; no independent new neighborhood audit |
| Bronx codes | PBXN = Bronx North; PBXS = Bronx South | Official May 20, 2026 NYPD announcement |
| Bronx derived source total | 101 + 91 = 192; 2025 = 260 | Saved master and official command definitions |
| Historical dashboard deployment | Success on December 5, 2026 | GitHub Pages run 47581339289 |
| Authoritative presentation | 20-slide edition recovered; slides 15–20 checked in prior audit | Saved presentation content |

## Discrepancy and resolution register

| ID | Finding | Proposed resolution |
|---|---|---|
| VS-001 | Active methods still describe 2010 NTAs | Archive original bytes and update active methods |
| VS-002 | Superseded assignment counts | Use 2020 master reconciliation |
| VS-003 | Methods say demographics withheld | Document fixed ACS estimates and limitations |
| VS-004 | Stale deployment wording | Distinguish successful historical deployment from independent live access |
| VS-005 | Legacy demographic code remains in dashboard | Preserve for now; remove only after dependency and regression testing |
| VS-006 | Fewer shootings metric and policy summary count only Improved | Count all visible areas with comparison < baseline; state how many also have a higher share |
| VS-007 | Bronx patrol commands split in source labels | Document derived harmonization; do not overwrite source labels |
| VS-008 | Excel companion not recovered; presentation not hosted | Retain verified CSV; locate and validate original workbook before publishing; separately approve deck hosting |
| VS-009 | Filtered assigned totals can be mistaken for citywide totals | Explicitly label both, report unmatched difference; undefined filtered percent change for zero baseline |

## Isolated JavaScript check

The proposed functions passed a local syntax and synthetic-fixture test for the fewer-incidents metric, redistribution-only filtering, unchanged citywide totals, unmatched difference and zero-baseline N/A. This does not validate full dashboard rendering or interaction.

## Full-browser regression acceptance criteria

- Default Jan–Sep 2025–2026: 163 plotted NTAs, 553/485 assigned displayed counts, 553/489 source totals, 74 areas with fewer incidents, one redistribution area; four unmatched comparison records.
- Annual 2021–2025: 188 plotted NTAs, 1,562/688 assigned and source totals, 147 areas with fewer incidents, 47 redistribution areas.
- Filtering changes assigned totals and counts shown, but never the citywide denominators. Redistribution-only filter must include all visible redistribution areas in the fewer-incidents metric.
- Zero baseline filtered totals show N/A for percentage change. Equal positive counts remain separate; zero in both periods are not plotted.
- Verify borough filters, year defaults, chart point detail, ACS null handling, reset and both desktop/mobile viewports. Preserve no-live-incident-API requirement in existing tests.
- After approved branch implementation, test repository links and current live pages in a signed-out browser, including downloads and mobile rendering.

## Outstanding checks

The source extract was not downloaded anew, and the frozen snapshot has not been independently rebuilt from raw incident records during this review. No new Gi* model was fitted; stored result counts and classifications were reconciled. Individual ACS neighborhood estimates, original ArcGIS hotspot parameters, record-level borough agreement, live anonymous browser functionality and the referenced Excel workbook remain outstanding. Current anonymous retrieval of the dashboard and research page failed through the web retrieval service; this does not prove a public access failure.

Documentation and dashboard revisions are prepared on the review branch. No merge into main or ArcGIS change is authorized at this stage.
