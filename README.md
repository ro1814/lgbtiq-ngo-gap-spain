# Case study: LGBTIQ+ exploitation risk and NGO coverage in Spain

Rodolfo Sánchez · December 2026

**Comunitat Valenciana, Andalucía and the Basque Country are where risk for LGBTIQ+ people overlaps most with a lack of support organisations.** They fall in the high-risk, low-coverage quadrant in all three versions of the index I built from public data for 2021–2025. Murcia has the highest risk of all, but an organisation already works there.

The question: in which of Spain's autonomous communities do the conditions for exploiting LGBTIQ+ people (forced prostitution, drug dealing) meet the thinnest NGO support? No official statistic counts LGBTIQ+ victims of exploitation, so the case combines hate-crime data, trafficking data, population and a directory of organisations I built.

| Deliverable | Where |
| --- | --- |
| Interactive dashboard | [Tableau Public](https://public.tableau.com/views/case-study-ngo-lgbt/Casestudylgbtspain) |
| Code and data | This repository |
| Article for NGOs | [English](article/article_en.md) · [Español](article/article_es.md) (LinkedIn links to come) |

**Tools:** Google Sheets, Python (standard library), Tableau Public. **Data:** Ministry of the Interior hate-crime portal and trafficking report (CITCO), INE population, FRA LGBTIQ Survey III, and my own directory of 27 organisations.

## 1. Ask

**Business task:** identify the autonomous communities where the gap between risk for LGBTIQ+ people and specialised NGO support is widest, so a funder knows where to put its next grant call.

**Scenario:** I play a junior data analyst at a Spanish foundation that funds social projects. The programme director has to decide which regions next year's grants should target.

**Stakeholders:** the programme director, who decides; LGBTIQ+ and anti-trafficking NGOs, who would receive the grants; and readers who work in or donate to the non-profit sector.

**Guiding questions:**

1. Which regions record the most hate crimes based on sexual orientation or gender identity (SOGI) per 100,000 residents?
2. How have trafficking and exploitation in Spain changed from 2021 to 2025, by purpose?
3. How does Spain compare with the EU on the experiences of LGBTIQ+ people?
4. Where are there fewest specialised organisations relative to the level of risk?

## 2. Prepare

No source links LGBTIQ+ identity with exploitation. CITCO's trafficking statistics record victims' sex, age and nationality but not their sexual orientation or gender identity, and none of the 591 SOGI hate crimes in 2025 was recorded under prostitution, trafficking for sexual exploitation, exploitation of begging or drug-trafficking offences. That gap became a finding in itself, and it shaped the design: the case maps where risk conditions and missing support overlap rather than counting LGBTIQ+ victims.

| Source | What I used | Breakdown | Main bias |
| --- | --- | --- | --- |
| [Ministry of the Interior, hate-crime portal](https://estadisticasdecriminalidad.ses.mir.es/publico/portalestadistico/delitosOdio) | Hate crimes by motive, 2021–2025 | Autonomous community | Only incidents known to police; more cases can mean more reporting |
| [CITCO, trafficking report 2021–2025](https://www.interior.gob.es/opencms/export/sites/default/.galleries/galeria-de-prensa/documentos-y-multimedia/balances-e-informes/2025/BALANCE-ESTADISTICO-TSH-2021-2025.pdf) | Victims by purpose, 2021–2025 | Autonomous community | Police operations only; a PDF, typed in by hand |
| [INE, population on 1 January 2025](https://servicios.ine.es/wstempus/js/ES/DATOS_TABLA/56943?date=20250101) | Denominator for rates | Autonomous community | None relevant |
| [FRA, EU LGBTIQ Survey III](https://fra.europa.eu/sites/default/files/fra_uploads/lgbtiq_survey-2024-country_sheet-spain.pdf) | Spain vs EU-27 experiences | National only | Voluntary online survey |
| Own NGO directory | 27 organisations, focus and services | Region and city | Organisations with no web presence are missed |

All public sources are reliable, original, current (2023–2025) and cited (ROCCC); none is comprehensive on its own. The raw data files the scripts read are kept untouched in [`data/raw/`](data/raw/); the PDF reports are not stored in the repo, and [`SOURCES.md`](SOURCES.md) links to each one and records every URL and retrieval date. The portal refused full-table exports, so I exported a selection (all regions, motives and classifications, all offence types combined).

## 3. Process

One Python script ([`scripts/process.py`](scripts/process.py), standard library only) turns [`data/raw/`](data/raw/) into the clean tables in [`data/clean/`](data/clean/). It runs 25 checks and stops if any fails; all pass. It also records 6 informational notes. Every step is logged in [`CHANGELOG.md`](CHANGELOG.md) with row counts.

**Join key:** autonomous community, as its two-digit INE code, plus year.

**Cleaning decisions:**

- **Region names.** Each region was spelled up to four ways across sources ("ASTURIAS (PRINCIPADO DE)", "Asturias, Principado de", "Asturias"). One lookup table maps them all to INE codes, and an unknown name stops the script.
- **Labels.** The two hate-crime files label two categories differently ("TOTAL ámbito" vs "TOTAL ámbitos", "IDEOLOGÍA" vs "IDEOLOGIA"); I merged each pair. The files use ISO-8859-15 encoding, `;` separators and Windows line endings.
- **Population.** The INE response holds 15,600 series; I kept the 19 regions, all ages, both sexes, all nationalities. They add up exactly to INE's national total of 49,128,297.
- **Trafficking.** I typed CITCO's regional tables from the PDF with a page reference for each figure: 133 rows, reshaped to 665. In five purpose-years the regions don't add up to the report's own national total (largest gap: 6 victims). The gaps are in the report, so they stay and are listed.
- **NGO directory.** No duplicates. Regional branches that share a national website (Médicos del Mundo, Stop, Fundación Triángulo) stay as one row per region, because coverage is counted per region.

**Outputs:** a long table in the format `ccaa, year, indicator, value, source` (893 rows), a region-year table (95 rows) and a one-row-per-region summary that carries the index. Each year's rates use the 2025 population, the only year downloaded.

**Key checks:** regions plus abroad plus unknown equal the national SOGI total in every year; criminal plus administrative cases equal the total; the index recomputed from the clean files matches the Google Sheet for all 17 rated regions.

## 4. Analyze

The core of the analysis is a risk index for each region set against its NGO coverage.

**Method.** Two risk measures per region, both yearly averages for 2021–2025 per 100,000 residents: SOGI hate crimes, and victims of sex trafficking, sexual exploitation and forced criminality (the CITCO purposes closest to forced prostitution and drug dealing). Each measure is rescaled from 0 to 1 across the 17 autonomous communities and the index is their plain average. Coverage is directory NGOs per million residents. Both axes are split at the median of the 17 regions (0.206 and 0.63). Ceuta and Melilla are not rated: with about 85,000 residents each, one case in a year moves their rate by more than 1 per 100,000, more than the gap between the lowest and highest region for SOGI hate crimes in 2025.

**Robustness.** I reran the split with 2025 alone (check A) and with all seven exploitation purposes, labour included (check B). A region that stays in the priority quadrant in all three runs is a robust result.

![Three regions are high-risk and under-served in every run](docs/img/risk_coverage_2x2.png)

*Risk index and coverage by autonomous community, 2021–2025 · 17 communities; Ceuta and Melilla not rated*

**Findings, by guiding question:**

1. **SOGI hate crimes.** The Basque Country has the highest rate of the 17 regions, 2.53 per 100,000 a year against an average of 1.06. Nationally, SOGI hate crimes rose from 477 in 2021 to 591 in 2025 (+24%), a quarter of all hate crimes recorded in 2025.
2. **Exploitation trend.** Victims of sex trafficking, sexual exploitation and forced criminality went from 491 in 2021 to 863 in 2025. Forced criminality jumped from 3 in 2024 to 92 in 2025; 67 of them were adult women and 61 were Ukrainian nationals, which points to a few large operations rather than drug dealing.
3. **Spain vs the EU.** In FRA's 2023 survey, Spain is close to the EU-27 average on harassment (53% vs 54%) and attacks in the past five years (12% vs 13%), but well above it on the sense that violence has increased (75% vs 59%) and that prejudice has grown (66% vs 53%).
4. **Coverage gap.** Comunitat Valenciana, Andalucía and the Basque Country are priorities in all three runs, for different reasons. Comunitat Valenciana and Andalucía have high exploitation rates (2.05 and 2.35 victims per 100,000 a year, against 1.32 nationally) and the lowest coverage (0.18 and 0.23 NGOs per million). The Basque Country's score comes from hate crimes; it records almost no exploitation (0.32). Cataluña, Canarias and Castilla y León are priorities in two of three runs. Murcia has the highest index (0.565), driven by exploitation, but sits exactly on the coverage median.

## 5. Share

The findings go out in three forms, each for a different reader.

- **[Tableau Public dashboard](https://public.tableau.com/views/case-study-ngo-lgbt/Casestudylgbtspain)**, for the funder's team: a risk map, the risk-vs-coverage scatter, the 2x2 grid listing the regions in each quadrant, the trafficking trend by purpose, and Spain against the EU-27. The repo's [`scripts/tableau_extracts.py`](scripts/tableau_extracts.py) rebuilds its six data files and [`dashboard/TABLEAU_BUILD.md`](dashboard/TABLEAU_BUILD.md) documents every sheet.
- **Article** for NGOs and donors, in Spanish and English, for LinkedIn. It opens with the three regions and ends with a call to action.
- **This case study and the repo**, for anyone who wants to check the method.

## 6. Act

Five recommendations for the foundation. Each one names the data point it rests on and who can act.

1. **Focus the next grant call on Comunitat Valenciana, Andalucía and the Basque Country.** They are the only regions in the priority quadrant in all three runs. Fund existing local NGOs to add outreach for LGBTIQ+ people in prostitution rather than opening new offices. In the Basque Country, whose score rests on hate crimes rather than exploitation, start with a needs assessment. *Who:* the programme director, with the regional LGBTI federations.
2. **Scale what already works in Murcia.** It has the highest risk index (0.565) and exploitation rate (2.67 victims per 100,000 a year), and its one directory NGO, CATS, already serves sex workers across Murcia, Alicante, Albacete and Almería. Fund CATS for several years to grow and add LGBTIQ+-specific outreach. *Who:* the foundation and CATS.
3. **Watch Cataluña, Canarias and Castilla y León.** Each is a priority in two of three runs; in Canarias, sex-trafficking victims rose from 2 in 2022 to 53 in 2025. Rerun the index with the 2026 figures and a fuller directory. *Who:* the foundation's research team.
4. **Pair LGBTIQ+ NGOs with anti-trafficking NGOs in each priority region.** Only 3 of the 8 directory entries that work on exploitation are LGBTIQ+ organisations. Referral protocols, cross-training and safe shelter places for trans people. *Who:* pairs of NGOs, with coordination funded.
5. **Ask for the data that is missing.** Push for the draft organic law against trafficking, which the government had not sent to parliament as of June 2026, to include voluntary, anonymous recording of victims' sexual orientation and gender identity, and for the Interior Ministry to split forced criminality by activity. *Who:* coalitions such as FELGTBI+ and the Spanish Network against Trafficking in Persons.

## Limitations and data ethics

- **Overlap, not proof.** The index shows where risk conditions and missing support coincide. It does not show that the victims in these regions are LGBTIQ+.
- **Detected is not real.** Hate-crime and trafficking figures only count cases that reach the police. In the FRA survey, only 14% of LGBTIQ+ people in Spain who suffered a physical or sexual attack reported it to the police.
- **More reports can mean better recording.** The Basque Country's hate-crime rate may partly reflect how its regional police record cases.
- **A relative index.** It ranks regions against each other; it does not measure a safe level.
- **A first-pass directory.** Coverage counts organisations, not their size or reach.
- **Fixed denominator.** All years use the 2025 population.
- **Aggregate data only.** No data about individual victims or service users was collected; the directory holds organisation data only.
- **Precise terms.** Trafficking, sexual exploitation and sex work are different things and are kept apart throughout.

## Next steps

- Complete the NGO directory, starting with the five organisations that still have no website on record.
- Rerun the index when the 2026 figures are published.
- Add FRA figures on homelessness and financial hardship from FRA's data explorer.
- Rebuild the cleaning and joins in SQL (BigQuery) alongside the Python version.

## Reproduce the analysis

Python 3.10+, standard library only.

```
python3 scripts/process.py          # data/raw/ -> data/clean/, runs the 25 checks
python3 scripts/tableau_extracts.py # data/clean/ -> dashboard/data/ for Tableau
```

`process.py` exits with an error if any check fails and writes [`data/clean/validation_report.md`](data/clean/validation_report.md).

## Repository structure

```
lgbtiq-ngo-gap-spain/
├── README.md              # this case study
├── LICENSE                # MIT, for the code
├── SOURCES.md             # every source, URL, retrieval date and terms
├── CHANGELOG.md           # every cleaning step, with row counts
├── data/
│   ├── raw/               # original downloads, never edited
│   │   └── manual/        # tables typed from PDFs, and the NGO directory
│   └── clean/             # joined tables, region summary, validation report
├── scripts/
│   ├── process.py         # cleaning, joins, risk index, checks
│   └── tableau_extracts.py
├── dashboard/             # Tableau build guide and its data files
├── article/               # article drafts (ES and EN) and chart images
└── docs/img/              # images used in this README
```


## Licence

- **Code** (`scripts/`): [MIT](LICENSE).
- **Writing, charts and my own data** (this README, `article/`, `docs/`, `dashboard/TABLEAU_BUILD.md`, the NGO directory in `data/raw/manual/ngo_directory.csv`, and the derived files in `data/clean/` and `dashboard/data/`): [Creative Commons Attribution 4.0 (CC BY 4.0)](https://creativecommons.org/licenses/by/4.0/). Credit: Rodolfo Sánchez. Derived files also need the original sources credited, as listed in [`SOURCES.md`](SOURCES.md).
- **Third-party data** (the downloads in `data/raw/` and the figures typed from them in `data/raw/manual/`): not covered by either licence. Each file stays under its publisher's terms (Ministry of the Interior, INE, FRA, regional governments); see [`SOURCES.md`](SOURCES.md).