# Sources

Every file in `data/raw/` is an untouched download. Never edit it by hand; cleaning happens in `data/clean/` and is logged in `CHANGELOG.md`.

Retrieved: 2026-12-10 (built-in browser, Madrid).

## Files in data/raw/

| File | Source | What it is | Format |
| --- | --- | --- | --- |
| `hate_crimes_ccaa_motive_2025.csv` / `.px` | Ministerio del Interior, Portal Estadístico de Criminalidad, table 06001_2525.px | Hate crimes and incidents (hechos conocidos), 2025. Selection: all 21 autonomous communities and cities + national total (incl. abroad/unknown), offence type "Total general", all 13 motives, all 3 classifications | CSV separated by `;`, encoding ISO-8859-15; PC-Axis |
| `hate_crimes_ccaa_motive_2021-2024.csv` / `.px` | Same portal, table Datos62124/06001.px | Same selection, 2021-2024 | Same as above |
| `ine_ecp_56943_population_2025-01-01.json` | INE, Estadística Continua de Población, table 56943, via API `servicios.ine.es/wstempus/js/ES/DATOS_TABLA/56943?date=20250101` | Resident population on 1 Jan 2025 by autonomous community, age, sex and nationality (full table for that date; the case uses Total / all ages / both sexes) | JSON (INE Tempus3 API) |
| `citco_balance_tsh_2021_2025.pdf` | CITCO, Ministerio del Interior, *Trata y explotación de seres humanos en España. Balance estadístico 2021-2025* | Victims and arrests by purpose, sex, age, nationality and autonomous community | PDF, 47 pages |
| `galicia_informe_incidentes_odio_2024.pdf` | Xunta de Galicia, igualdade.xunta.gal | Regional hate-incident report, 2024 data | PDF |
| `euskadi_informe_incidentes_odio_2024.pdf` | Gobierno Vasco, bideoak2.euskadi.eus | Hate incidents in Euskadi, 2024 | PDF |
| `fra_lgbtiq_survey_iii_country_sheet_spain.pdf` | EU Agency for Fundamental Rights (FRA), EU LGBTIQ Survey III, country data for Spain (fieldwork 2023, published May 2024) | Spain vs EU-27 percentages on openness, discrimination, violence, reporting, intolerance, health and schooling | PDF, 3 pages |
| `madrid_observatorio_informe_lgtbifobia_2024.pdf` | Observatorio Madrileño contra la LGTBIfobia, contraelodio.org | LGTBIphobia incidents in Madrid, 2024 | PDF |

Not downloaded (national context only): ILGA-Europe Rainbow Map, TGEU Trans Murder Monitoring. FRA figures on homelessness and financial hardship are only in FRA's interactive data explorer and are not included.

## Data that is not a download

These live in `data/raw/manual/`, exported unchanged from the Google Sheet *LGBTIQ+ NGO directory - Spain* on 2026-12-10:

- `citco_victims_by_region_typed.csv` and `citco_national_totals_typed.csv`
- `ngo_directory.csv`
- `fra_spain_vs_eu27_typed.csv`: the 20 figures in the FRA country sheet, typed from the PDF on 2026-12-10 and checked against its text. Indicator wording is shortened.


- **CITCO victims by region** were typed by hand from the PDF (no machine-readable version exists) into the `Trafficking victims` tab of the Google Sheet *LGBTIQ+ NGO directory - Spain*, with the printed page number for each figure. Check rows compare each purpose with the report's national totals; the small gaps are in the report itself.
- **NGO directory**: built by hand from NGO websites and federations, `Directory` tab of the same sheet. Organisation data only, never data about the people they serve.

## URLs

- Hate crimes portal: https://estadisticasdecriminalidad.ses.mir.es/sec/jaxiPx/Tabla.htm?path=/Datos6/l0/&file=06001_2525.px and https://estadisticasdecriminalidad.ses.mir.es/sec/jaxiPx/Tabla.htm?path=/Datos62124/l0/&file=06001.px
- INE API: https://servicios.ine.es/wstempus/js/ES/DATOS_TABLA/56943?date=20250101
- CITCO: https://www.interior.gob.es/opencms/export/sites/default/.galleries/galeria-de-prensa/documentos-y-multimedia/balances-e-informes/2025/BALANCE-ESTADISTICO-TSH-2021-2025.pdf
- Galicia: https://igualdade.xunta.gal/sites/default/files/media/document/2026/07/informe-incidentes-odio-datos-2024_0.pdf
- Euskadi: https://bideoak2.euskadi.eus/2025/06/18/news_102728/Informe_Incidentes_de_odio_en_Euskadi_2024.pdf
- Madrid: https://contraelodio.org/wp/wp-content/uploads/2025/06/INFORME-LGTBIFOBIA-2024_compressed.pdf

## Licences and terms of use (to confirm before publishing the repo)

These files are not covered by the repo's MIT or CC BY 4.0 licences: each stays under its publisher's terms.

- INE: check the reuse conditions in INE's legal notice (aviso legal) and cite "Fuente: INE".
- Ministerio del Interior (portal and CITCO): check the reuse conditions in the ministry's legal notice; cite the portal or report by name.
- Regional reports: cite each publisher; check each site's terms before redistributing the PDFs in a public repo. If in doubt, keep the PDFs out of git and link to them instead.
