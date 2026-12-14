# Building the dashboard in Tableau Public

Five sheets on one dashboard, in the reading order from Phase 5 of the case study: map, scatter, 2x2, trend, Spain vs EU. Every file you need is in `dashboard/data/`. Rebuild them at any time with:

```
python3 scripts/process.py && python3 scripts/tableau_extracts.py
```

Expect about 2 hours the first time. You need the free **Tableau Public** desktop app and a Tableau Public account. Workbooks saved there are public. All data here is public and aggregate (no individual victims or service users).

## Colours (same as the doc's 2x2 chart)

| Use | Colour |
| --- | --- |
| Priority in all 3 runs | `#1F5FBF` (blue) |
| Priority in 2 of 3 runs | `#9DB9E6` (light blue) |
| Other regions | `#BDBDBD` (grey) |
| Not rated (Ceuta, Melilla) | `#E6E6E6` (light grey) |
| Map, risk index | sequential, one blue hue, light to dark |
| Spain vs EU-27 | Spain `#1F5FBF`, EU-27 `#BDBDBD` |

## 1. Connect the data

1. Open Tableau Public. **Connect > To a File > Text file** and choose `dashboard/data/regions.csv`.
2. Add the others as separate data sources (**Data > New Data Source**, same steps): `quadrants.csv`, `trafficking_national.csv`, `fra_spain_vs_eu27.csv`. No joins are needed: each sheet uses one source.
3. In `regions.csv`, check the data types: `ine_code` as **String** (keeps the leading zero), `risk_index`, `ngos_per_million` and the rates as **Number (decimal)**.

## 2. Sheet "Map: risk index"

1. Right-click `region_es` > **Geographic Role > State/Province**.
2. **Map > Edit Locations**: set **Country/Region** to *Fixed: Spain*. If any region shows as unrecognised, match it by hand in the same dialog. If Spanish names don't match, try `region_en` instead.
3. Double-click `region_es` to draw the map; change the mark type to **Map** (filled).
4. Drag `risk_index` to **Color** (aggregation: Average). Edit colours: sequential, one blue hue.
5. Ceuta and Melilla have no index and show without colour; that is intended. Mention it in the caption.
6. Tooltip: `<region>` / Risk index `<risk_index>` (rank `<risk_rank>` of 17) / `<ngos>` directory NGOs, `<ngos_per_million>` per million / `<quadrant>`.

## 3. Sheet "Scatter: risk vs coverage"

1. Filter `rated_in_index` = 1 (drops Ceuta and Melilla).
2. **Columns**: `risk_index` (Average). **Rows**: `ngos_per_million` (Average). **Detail**: `region`.
3. **Color**: `priority_group`, with the colours above.
4. Labels on the regions the finding rests on only. Create a calculated field **Label**: `IF [label_on_chart] = 1 THEN [region] END` and drag it to **Label**.
5. Median lines: from the **Analytics** pane drag **Reference Line** onto each axis. Value: `risk_median` and `coverage_median` (Average), Scope: Table, line dashed grey, label "Median". (Or use Median of the axis measure: same result, 0.206 and 0.63.)
6. Axis titles: "Risk index (0-1)" and "Directory NGOs per million residents".

## 4. Sheet "2x2: where to act"

Uses `quadrants.csv`.

1. **Columns**: `risk_level`. **Rows**: `coverage_level`.
2. Sort by hand so the layout matches the scatter: columns *Lower risk*, *High risk*; rows *Higher coverage* on top, *Low coverage* below. The priority cell is then bottom-right.
3. Mark type **Square**. **Color**: `quadrant` (priority cell `#1F5FBF`, the others light grey). **Text**: `n_regions` and `regions_by_risk`.
4. Format the text so the count is bold and the names sit underneath, one per line.

## 5. Sheet "Trafficking trend"

Uses `trafficking_national.csv`.

1. **Columns**: `year` as a continuous dimension. **Rows**: `victims` (Sum). **Color**: `purpose`.
2. Emphasise the purposes used in the index (`used_in_index` = 1: sex trafficking, sexual exploitation, forced criminality) in blue shades and put the other four in grey. Optionally filter to `used_in_index` = 1 and show all seven in a tooltip sheet.
3. Annotate 2025 on forced criminality: "92 victims, up from 3; 61 were Ukrainian nationals, so likely a few large operations" (**Annotate > Point**).
4. Title note: data runs 2021-2025 (the CITCO report starts in 2021, not 2020 as first planned).

## 6. Sheet "Spain vs EU-27"

Uses `fra_spain_vs_eu27.csv`.

1. Filter `in_dashboard` = 1 (8 indicators on violence, harassment, discrimination, reporting and perceived intolerance).
2. **Rows**: `section`, `indicator`. **Columns**: `pct` (Average), formatted as a percentage with 0 decimals.
3. Mark type **Circle**. **Color**: `geography`. This gives a dot for Spain and one for the EU-27 on each line.
4. Caption: Spain is close to the EU average on experiences of violence and discrimination, but well above it on the sense that violence and intolerance are rising (75% vs 59%; 66% vs 53%).
5. The FRA country sheet has no figures on homelessness or financial hardship; those exist only in FRA's data explorer. Leave them out or add them later from there.

## 7. The dashboard

1. **Dashboard > New Dashboard**, size **Fixed**, 1200 x 1100 px.
2. Title (text object): "Three regions are high-risk and under-served in every run". Subtitle: "Comunitat Valenciana, Andalucía and País Vasco. Risk = SOGI hate crimes and exploitation victims per 100,000, 2021-2025; coverage = directory NGOs per million residents."
3. Layout, top to bottom: map (left) and scatter (right); 2x2 (left) and trend (right); Spain vs EU-27 across the full width.
4. **Dashboard > Actions > Add Action > Highlight**: source sheets map and scatter, target the same two, on the `region` field. Hovering a region on one highlights it on the other.
5. Footer (small text): "Sources: Ministerio del Interior (hate-crime portal; CITCO Balance 2021-2025), INE (population 1 Jan 2025), FRA EU LGBTIQ Survey III (2023), own NGO directory (Dec 2026). Ceuta and Melilla not rated (population under 100,000). Method and code: <https://public.tableau.com/views/case-study-ngo-lgbt/Casestudylgbtspain?:language=en-US&publish=yes&:sid=&:redirect=auth&:display_count=n&:origin=viz_share_link>."

## 8. Check before publishing

| Where | Expected |
| --- | --- |
| Scatter, Comunitat Valenciana | risk 0.512, 0.18 NGOs per million |
| Scatter, Murcia | highest risk, 0.565, on the coverage median line (0.63) |
| Median lines | 0.206 (risk), 0.63 (coverage) |
| 2x2 priority cell | 6 regions, listed CV, País Vasco, Andalucía, Cataluña, Canarias, Castilla y León |
| Trend, forced criminality 2025 | 92 |
| Spain vs EU-27, harassed past year | 53% vs 54% |

## 9. Publish

1. **File > Save to Tableau Public As**, sign in, name it "LGBTIQ+ risk and NGO coverage in Spain, 2021-2025".
2. On the published page, add a description and the repo link.
3. Paste the public URL into this folder's `README.md` and into Phase 5 of the case-study doc, then tick "Build the dashboard".
