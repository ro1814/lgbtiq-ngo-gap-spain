# Changelog

## 2026-12-10
- Created the repo structure (`data/raw`, `data/clean`, `sql`, `dashboard`, `article`).
- Downloaded the raw sources listed in `SOURCES.md` into `data/raw/`. No changes made to any file.
- Hate-crime exports use a selection (offence type "Total general", all regions, motives and classifications) because the portal refuses full-table downloads ("límite de memoria").

## 2026-12-10 — Clean and join (scripts/process.py)
- Added `data/raw/manual/`: the hand-typed tables, exported unchanged from the Google Sheet. `citco_victims_by_region_typed.csv` (133 rows: 19 regions x 7 purposes), `citco_national_totals_typed.csv` (7 purposes) and `ngo_directory.csv` (27 organisations).
- Region names: 4 spellings per region across the sources (portal upper case such as "ASTURIAS (PRINCIPADO DE)", INE's "Asturias, Principado de", the sheet's "Asturias") mapped to the two-digit INE code in one table in the script. An unknown name stops the run.
- Hate crimes: read as ISO-8859-15 with `;` separators and Windows line endings. Unified two labels that differ between the files: "TOTAL ámbito" / "TOTAL ámbitos" -> `all_motives`, "IDEOLOGÍA" / "IDEOLOGIA" -> `ideology`. 3,432 + 858 rows -> 4,290 rows in `hate_crimes_long.csv`; national, abroad and unknown rows kept for the checks.
- Population: 15,600 series in the INE response filtered to the 19 regions, all ages, both sexes, all nationalities. Regions add up to INE's national total (49,128,297).
- Trafficking: 133 typed rows -> 665 rows in long format. 5 purpose-years where the regions don't add up to the report's own national total (largest: sex trafficking 2022, 135 vs 129); kept as typed and listed in the validation report.
- NGO directory: no duplicates. 4 regional branches share a national website (Médicos del Mundo, Stop, Fundación Triángulo x2); kept, one row per region. Website addresses normalised (scheme, www, trailing slash). 5 organisations still have no website.
- Joined everything into `indicators_long.csv` (893 rows: ccaa, year, indicator, value, source), `region_year.csv` (95 rows) and `region_summary.csv` (19 rows).
- The risk index recomputed from the clean files matches the Google Sheet for all 17 rated regions. 29 checks, 0 failed: see `data/clean/validation_report.md`.

## 2026-12-10 — Risk index and 2x2 (scripts/process.py)
- `region_summary.csv` now carries the full Phase 4 result: the main risk index, its rank and quadrant, plus check A (2025 only) and check B (all seven exploitation purposes), each with its own quadrant, and `runs_in_priority_of_3`.
- Split points (medians of the 17 rated regions): risk index 0.206, NGOs per million 0.63, check A 0.272, check B 0.301.
- Robust priorities (priority quadrant in all 3 runs): Andalucía, Comunitat Valenciana, País Vasco. In 2 of 3: Canarias, Castilla y León, Cataluña. Matches the Google Sheet's Risk index tab. 31 checks, 0 failed.

## 2026-12-10 — Tableau kit
- Downloaded the FRA EU LGBTIQ Survey III country sheet for Spain to `data/raw/` and typed its 20 Spain vs EU-27 figures into `data/raw/manual/fra_spain_vs_eu27_typed.csv` (checked against the PDF's text). 8 are flagged for the dashboard.
- Added `scripts/tableau_extracts.py`: writes 6 Tableau-ready files to `dashboard/data/` (regions 19 rows, quadrants 4, trafficking national 35, trafficking by region 665, hate crimes by region 95, FRA 40).
- Added `dashboard/TABLEAU_BUILD.md`: sheet-by-sheet build guide, colours, checks before publishing.

## 2026-12-13 — Dashboard published
- Tableau Public: https://public.tableau.com/views/case-study-ngo-lgbt/Casestudylgbtspain

## 2026-12-14 — Repo ready for GitHub
- `README.md` is now the full English case study (Ask to Act, findings, limitations, next steps), exported from the case-study doc, plus how to reproduce and the repo structure.
- Added `article/article_en.md` and `article/article_es.md` (the LinkedIn article drafts) and `docs/img/risk_coverage_2x2.png`.
- Added `.gitignore` (.DS_Store, Python caches, virtual environments).
- Added `LICENSE` (MIT, for the code) and a Licence section in the README: CC BY 4.0 for the writing, charts and own data; third-party data stays under its publishers' terms.
