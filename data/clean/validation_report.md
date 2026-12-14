# Validation report

Run: 2026-12-14 21:17

| Check | Result | Detail |
| --- | --- | --- |
| hate_crimes_ccaa_motive_2021-2024.csv: expected columns | PASS | Comunidades autónomas / Tipología penal / Ámbito / Calificación / periodo / Total |
| hate_crimes_ccaa_motive_2025.csv: expected columns | PASS | Comunidades autónomas / Tipología penal / Ámbito / Calificación / periodo / Total |
| Hate crimes: no blank values | PASS | 0 blank cells |
| Hate crimes: years 2021-2025 present | PASS | [2021, 2022, 2023, 2024, 2025] |
| Hate crimes: all 19 regions present | PASS | 22 region codes incl. totals |
| Population: 19 regions found | PASS | 19 found |
| Population: all dated 2025-01-01 | PASS | {'2025-01-01'} |
| Population: regions add up to INE national total | PASS | regions 49,128,297 vs national 49,128,297 |
| Trafficking: 19 regions x 7 purposes x 5 years | PASS | 665 rows |
| Trafficking: regional sums vs the report's national totals | NOTE | sex_trafficking 2022: regions 135 vs report 129; sex_trafficking 2024: regions 257 vs report 256; sexual_exploitation 2023: regions 371 vs report 370; sexual_exploitation 2025: regions 398 vs report 397; labour_trafficking 2022: regions 90 vs report 89 (gaps are in the report itself; values rechecked against the PDF) |
| NGOs: no duplicates (same website in the same region, or same name) | PASS | 27 organisations |
| NGOs: regional branches sharing a national website (kept, one row per region) | NOTE | Médicos del Mundo (Cantabria) (medicosdelmundo.org); Stop, formerly Stop Sida (Sevilla) (stopsida.org); Fundación Triángulo (Castilla y León) (fundaciontriangulo.org); Fundación Triángulo (Extremadura) (fundaciontriangulo.org) |
| NGOs: INE codes consistent with region names | PASS |  |
| NGOs: missing websites | NOTE | 5: ALAS A Coruña (Asociación LGTBI+); Kattalingorri; CATS (Comité de Apoyo a las Trabajadoras del Sexo); Bolo-Bolo LGTB Castilla-La Mancha; AMLEGA (Asociación Melillense de Lesbianas, Gays, Transexuales y Bisexuales) |
| Hate crimes 2021: regions + abroad + unknown = national (SOGI) | PASS | 476 + 1 vs 477 |
| Hate crimes 2021: criminal + administrative = total (SOGI, national) | PASS | 477 vs 477 |
| Hate crimes 2022: regions + abroad + unknown = national (SOGI) | PASS | 464 + 0 vs 464 |
| Hate crimes 2022: criminal + administrative = total (SOGI, national) | PASS | 464 vs 464 |
| Hate crimes 2023: regions + abroad + unknown = national (SOGI) | PASS | 529 + 1 vs 530 |
| Hate crimes 2023: criminal + administrative = total (SOGI, national) | PASS | 530 vs 530 |
| Hate crimes 2024: regions + abroad + unknown = national (SOGI) | PASS | 538 + 1 vs 539 |
| Hate crimes 2024: criminal + administrative = total (SOGI, national) | PASS | 539 vs 539 |
| Hate crimes 2025: regions + abroad + unknown = national (SOGI) | PASS | 591 + 0 vs 591 |
| Hate crimes 2025: criminal + administrative = total (SOGI, national) | PASS | 591 vs 591 |
| Join: no missing values in indicators_long.csv | PASS | 893 rows |
| 2x2 split points (medians of the 17 rated regions) | NOTE | risk index 0.206; NGOs per million 0.63; check A 0.272; check B 0.301 |
| 2x2: runs in the priority quadrant match the Google Sheet | PASS | robust priorities: Andalucía, Comunitat Valenciana, País Vasco |
| Index: matches the Google Sheet's Risk index tab | PASS | 17 of 17 regions match |
| NGOs: 27 organisations, Ceuta has none | PASS | 27 organisations; Ceuta 0 |
| Population denominator | NOTE | 2025 population is used for every year 2021-2025 (only 2025 is in data/raw). |
| Coverage | NOTE | CITCO does not say which police forces it covers; the hate-crime portal includes regional and local police. |
