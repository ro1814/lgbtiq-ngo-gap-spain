#!/usr/bin/env python3
"""Shape the clean data for the Tableau Public dashboard.

Reads data/clean/ (run scripts/process.py first) and data/raw/manual/,
writes dashboard/data/. Standard library only.  python3 scripts/tableau_extracts.py

  regions.csv                  one row per region: map, scatter and tooltips
  quadrants.csv                the 2x2 as four cells with the region names in each
  trafficking_national.csv     victims by purpose and year (CITCO national totals)
  trafficking_by_region.csv    victims by region, purpose and year
  hate_crimes_by_region.csv    SOGI and all-motive hate crimes by region and year
  fra_spain_vs_eu27.csv        FRA LGBTIQ Survey III, Spain vs EU-27, long format
"""
import csv
import statistics
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CLEAN = ROOT / "data" / "clean"
MANUAL = ROOT / "data" / "raw" / "manual"
OUT = ROOT / "dashboard" / "data"

# Names Tableau may geocode (Spanish and English), plus ISO 3166-2 codes
GEO = {
    "01": ("Andalucía", "Andalusia", "ES-AN"), "02": ("Aragón", "Aragon", "ES-AR"),
    "03": ("Principado de Asturias", "Asturias", "ES-AS"), "04": ("Illes Balears", "Balearic Islands", "ES-IB"),
    "05": ("Canarias", "Canary Islands", "ES-CN"), "06": ("Cantabria", "Cantabria", "ES-CB"),
    "07": ("Castilla y León", "Castile and León", "ES-CL"), "08": ("Castilla-La Mancha", "Castile-La Mancha", "ES-CM"),
    "09": ("Cataluña", "Catalonia", "ES-CT"), "10": ("Comunitat Valenciana", "Valencian Community", "ES-VC"),
    "11": ("Extremadura", "Extremadura", "ES-EX"), "12": ("Galicia", "Galicia", "ES-GA"),
    "13": ("Comunidad de Madrid", "Community of Madrid", "ES-MD"), "14": ("Región de Murcia", "Region of Murcia", "ES-MC"),
    "15": ("Comunidad Foral de Navarra", "Navarre", "ES-NC"), "16": ("País Vasco", "Basque Country", "ES-PV"),
    "17": ("La Rioja", "La Rioja", "ES-RI"), "18": ("Ceuta", "Ceuta", "ES-CE"), "19": ("Melilla", "Melilla", "ES-ML"),
}
PURPOSE_LABEL = {
    "sex_trafficking": "Sex trafficking", "sexual_exploitation": "Sexual exploitation",
    "labour_trafficking": "Labour trafficking", "labour_exploitation": "Labour exploitation",
    "forced_marriage": "Forced marriage", "forced_criminality": "Forced criminality", "forced_begging": "Forced begging",
}
IN_INDEX = {"sex_trafficking", "sexual_exploitation", "forced_criminality"}


def read(path):
    with open(path, encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def write(name, header, rows):
    OUT.mkdir(parents=True, exist_ok=True)
    with open(OUT / name, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(header)
        w.writerows(rows)
    print(f"{name}: {len(rows)} rows")


def main():
    summ = read(CLEAN / "region_summary.csv")
    rated = [r for r in summ if r["risk_index"] != ""]
    risk_med = statistics.median(float(r["risk_index"]) for r in rated)
    cov_med = statistics.median(float(r["ngos_per_million"]) for r in rated)
    top = max(rated, key=lambda r: float(r["risk_index"]))["ine_code"]

    def group(r):
        if r["risk_index"] == "":
            return "Not rated"
        return {"3": "Priority in all 3 runs", "2": "Priority in 2 of 3 runs"}.get(r["runs_in_priority_of_3"], "Other regions")

    rows = []
    for r in summ:
        es, en, iso = GEO[r["ine_code"]]
        g = group(r)
        rated_flag = int(g != "Not rated")
        risk_level = ("High risk" if float(r["risk_index"]) >= risk_med else "Lower risk") if rated_flag else ""
        cov_level = ("Low coverage" if float(r["ngos_per_million"]) < cov_med else "Higher coverage") if rated_flag else ""
        label = int(g.startswith("Priority") or r["ine_code"] == top)
        rows.append([r["ine_code"], r["region"], es, en, iso, "Spain", r["population_2025"],
                     r["sogi_per_100k_avg_2021_2025"], r["victims_relevant_per_100k_avg_2021_2025"],
                     r["ngos_in_directory"], r["ngos_per_million"], r["ngos_focus_exploitation"],
                     r["ngos_focus_addiction"], r["risk_index"], r["risk_rank"], r["quadrant"],
                     r["runs_in_priority_of_3"], g, risk_level, cov_level, rated_flag, label,
                     round(risk_med, 3), round(cov_med, 2)])
    write("regions.csv", ["ine_code", "region", "region_es", "region_en", "iso_3166_2", "country", "population_2025",
                          "sogi_per_100k", "exploitation_victims_per_100k", "ngos", "ngos_per_million",
                          "ngos_exploitation", "ngos_addiction", "risk_index", "risk_rank", "quadrant",
                          "runs_in_priority_of_3", "priority_group", "risk_level", "coverage_level",
                          "rated_in_index", "label_on_chart", "risk_median", "coverage_median"], rows)

    cells = []
    for rl in ("High risk", "Lower risk"):
        for cl in ("Low coverage", "Higher coverage"):
            names = [x[1] for x in rows if x[18] == rl and x[19] == cl]
            names.sort(key=lambda n: -float(next(x[13] for x in rows if x[1] == n)))
            name = {("High risk", "Low coverage"): "Priority: high risk, low coverage",
                    ("High risk", "Higher coverage"): "High risk, higher coverage",
                    ("Lower risk", "Low coverage"): "Lower risk, low coverage",
                    ("Lower risk", "Higher coverage"): "Lower risk, higher coverage"}[(rl, cl)]
            cells.append([rl, cl, name, len(names), "\n".join(names)])
    write("quadrants.csv", ["risk_level", "coverage_level", "quadrant", "n_regions", "regions_by_risk"], cells)

    nat = read(MANUAL / "citco_national_totals_typed.csv")
    key = {v: k for k, v in PURPOSE_LABEL.items()}
    write("trafficking_national.csv", ["year", "purpose", "victims", "used_in_index"],
          [[y, r["Purpose"], int(r[str(y)]), int(key[r["Purpose"]] in IN_INDEX)]
           for r in nat for y in range(2021, 2026)])

    write("trafficking_by_region.csv", ["ine_code", "region", "region_es", "year", "purpose", "victims", "used_in_index"],
          [[r["ine_code"], r["region"], GEO[r["ine_code"]][0], r["year"], PURPOSE_LABEL[r["purpose"]], r["victims"],
            int(r["purpose"] in IN_INDEX)] for r in read(CLEAN / "trafficking_long.csv")])

    write("hate_crimes_by_region.csv", ["ine_code", "region", "region_es", "year", "sogi", "all_motives", "sogi_per_100k"],
          [[r["ine_code"], r["region"], GEO[r["ine_code"]][0], r["year"], r["hate_crimes_sogi"],
            r["hate_crimes_all_motives"], r["sogi_per_100k"]] for r in read(CLEAN / "region_year.csv")])

    fra = read(MANUAL / "fra_spain_vs_eu27_typed.csv")
    write("fra_spain_vs_eu27.csv", ["section", "indicator", "geography", "pct", "fra_direction", "in_dashboard"],
          [[r["section"], r["indicator"], g, int(r[c]) / 100, r["fra_direction"], int(r["in_dashboard"])]
           for r in fra for g, c in (("Spain", "spain_pct"), ("EU-27", "eu27_pct"))])


if __name__ == "__main__":
    main()
