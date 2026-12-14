#!/usr/bin/env python3
"""Clean and join the case-study sources by autonomous community and year.

Reads only data/raw/ (never edits it) and writes data/clean/.
Standard library only. Run from anywhere:  python3 scripts/process.py

Outputs (data/clean/):
  regions.csv               19 autonomous communities and cities, INE code, population, rated flag
  hate_crimes_long.csv      every region x year x motive x classification from the portal exports
  trafficking_long.csv      CITCO victims by region x year x purpose (typed from the PDF)
  ngos_clean.csv            NGO directory, deduplicated, with focus-area flags
  indicators_long.csv       the join: ccaa, year, indicator, value, source (Phase 3 long format)
  region_year.csv           one row per region and year, counts and rates per 100,000
  region_summary.csv        one row per region: 2021-2025 averages, NGO coverage, risk index
  validation_report.md      every check this script ran and its result
"""
import csv
import json
import statistics
import sys
import unicodedata
from datetime import datetime, timezone, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RAW = ROOT / "data" / "raw"
MANUAL = RAW / "manual"
CLEAN = ROOT / "data" / "clean"
YEARS = [2021, 2022, 2023, 2024, 2025]

# ---------------------------------------------------------------------------
# Region names -> INE code. Every source spells regions differently; this is
# the one place that reconciles them. An unknown name stops the script.
# ---------------------------------------------------------------------------
REGIONS = [
    ("01", "Andalucía", ["ANDALUCIA"]),
    ("02", "Aragón", ["ARAGON"]),
    ("03", "Asturias", ["ASTURIAS", "ASTURIASPRINCIPADODE", "PRINCIPADODEASTURIAS"]),
    ("04", "Illes Balears", ["ILLESBALEARS", "BALEARSILLES", "BALEARES", "ISLASBALEARES"]),
    ("05", "Canarias", ["CANARIAS", "ISLASCANARIAS"]),
    ("06", "Cantabria", ["CANTABRIA"]),
    ("07", "Castilla y León", ["CASTILLAYLEON"]),
    ("08", "Castilla-La Mancha", ["CASTILLALAMANCHA"]),
    ("09", "Cataluña", ["CATALUNA", "CATALUNYA"]),
    ("10", "Comunitat Valenciana", ["COMUNITATVALENCIANA", "COMUNIDADVALENCIANA", "CVALENCIANA"]),
    ("11", "Extremadura", ["EXTREMADURA"]),
    ("12", "Galicia", ["GALICIA"]),
    ("13", "Madrid", ["MADRID", "MADRIDCOMUNIDADDE", "COMUNIDADDEMADRID"]),
    ("14", "Murcia", ["MURCIA", "MURCIAREGIONDE", "REGIONDEMURCIA"]),
    ("15", "Navarra", ["NAVARRA", "NAVARRACOMUNIDADFORALDE", "COMUNIDADFORALDENAVARRA"]),
    ("16", "País Vasco", ["PAISVASCO", "EUSKADI"]),
    ("17", "La Rioja", ["LARIOJA", "RIOJALA"]),
    ("18", "Ceuta", ["CEUTA", "CIUDADAUTONOMADECEUTA"]),
    ("19", "Melilla", ["MELILLA", "CIUDADAUTONOMADEMELILLA"]),
]
# Rows that are not a region. Kept in hate_crimes_long.csv for the checks.
NON_REGIONS = {"TOTALNACIONAL": ("00", "Spain, national total"),
               "ENELEXTRANJERO": ("EX", "Abroad"),
               "DESCONOCIDO": ("UN", "Unknown region")}
SMALL_POPULATION = {"18", "19"}  # Ceuta, Melilla: not rated in the index

NAME = {code: name for code, name, _ in REGIONS}


def key(text):
    """Accent-free, upper-case, letters and digits only: 'Asturias, Principado de' -> 'ASTURIASPRINCIPADODE'."""
    text = unicodedata.normalize("NFKD", text)
    text = "".join(c for c in text if not unicodedata.combining(c))
    return "".join(c for c in text.upper() if c.isalnum())


ALIAS = {}
for code, name, aliases in REGIONS:
    for a in aliases + [key(name)]:
        ALIAS[a] = code


def region_code(text, allow_non_region=False):
    k = key(text)
    if k in ALIAS:
        return ALIAS[k]
    if allow_non_region and k in NON_REGIONS:
        return NON_REGIONS[k][0]
    raise ValueError(f"Unknown region name: {text!r}")


def region_name(code):
    if code in NAME:
        return NAME[code]
    return {v[0]: v[1] for v in NON_REGIONS.values()}[code]


# ---------------------------------------------------------------------------
# Checks are collected and written to validation_report.md.
# ---------------------------------------------------------------------------
CHECKS = []


def check(name, ok, detail=""):
    CHECKS.append((name, "PASS" if ok else "FAIL", detail))
    return ok


def note(name, detail):
    CHECKS.append((name, "NOTE", detail))


def write_csv(name, header, rows):
    CLEAN.mkdir(parents=True, exist_ok=True)
    with open(CLEAN / name, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(header)
        w.writerows(rows)
    return len(rows)


# ---------------------------------------------------------------------------
# 1. Hate crimes (portal exports, ';' separated, ISO-8859-15, CRLF)
# ---------------------------------------------------------------------------
MOTIVE = {
    "ORIENTACIONSEXUALEIDENTIDADDEGENERO": "sogi",
    "TOTALAMBITO": "all_motives",
    "TOTALAMBITOS": "all_motives",   # 2021-2024 file says 'ámbitos', 2025 file 'ámbito'
    "ANTIGITANISMO": "antigypsyism",
    "ANTISEMITISMO": "antisemitism",
    "APOROFOBIA": "aporophobia",
    "CREENCIASOPRACTICASRELIGIOSAS": "religion",
    "DISCRIMINACIONGENERACIONAL": "age",
    "DISCRIMINACIONPORRAZONDEENFERMEDAD": "illness",
    "DISCRIMINACIONPORRAZONDESEXOGENERO": "sex_gender",
    "DISFOBIA": "disability",
    "IDEOLOGIA": "ideology",          # 'IDEOLOGÍA' (2025) and 'IDEOLOGIA' (2021-2024)
    "ISLAMOFOBIA": "islamophobia",
    "RACISMOXENOFOBIA": "racism_xenophobia",
}
CLASSIFICATION = {
    "TOTALCALIFICACION": "total",
    "INFRACCPENALES": "criminal",
    "INFRACCADMINISTRATRESTOINCIDENTES": "administrative_other",
}


def load_hate_crimes():
    rows, seen, blanks = [], set(), 0
    for fname in ["hate_crimes_ccaa_motive_2021-2024.csv", "hate_crimes_ccaa_motive_2025.csv"]:
        with open(RAW / fname, encoding="iso-8859-15", newline="") as f:
            reader = csv.reader(f, delimiter=";")
            header = [h.strip() for h in next(reader)]
            check(f"{fname}: expected columns",
                  header == ["Comunidades autónomas", "Tipología penal", "Ámbito", "Calificación", "periodo", "Total"],
                  " | ".join(header))
            for raw in reader:
                raw = [c.strip() for c in raw]
                if not any(raw):
                    continue
                reg, offence, motive, clas, year, value = raw
                if key(offence) != "TOTALGENERAL":
                    raise ValueError(f"Unexpected offence type {offence!r} in {fname}")
                code = region_code(reg, allow_non_region=True)
                m = MOTIVE[key(motive)]
                c = CLASSIFICATION[key(clas)]
                y = int(year)
                if value in ("", "-", "..", "."):
                    blanks += 1
                    v = None
                else:
                    v = int(value.replace(".", ""))  # thousands separator, if any
                k = (code, y, m, c)
                if k in seen:
                    raise ValueError(f"Duplicate row {k} in {fname}")
                seen.add(k)
                rows.append((code, region_name(code), y, m, c, v, fname))
    check("Hate crimes: no blank values", blanks == 0, f"{blanks} blank cells")
    years = sorted({r[2] for r in rows})
    check("Hate crimes: years 2021-2025 present", years == YEARS, str(years))
    codes = {r[0] for r in rows}
    check("Hate crimes: all 19 regions present", all(c in codes for c in NAME), f"{len(codes)} region codes incl. totals")
    return rows


# ---------------------------------------------------------------------------
# 2. Population (INE Tempus3 API JSON, table 56943, 1 Jan 2025)
# ---------------------------------------------------------------------------
def load_population():
    data = json.loads((RAW / "ine_ecp_56943_population_2025-01-01.json").read_text(encoding="utf-8"))
    pop, national = {}, None
    madrid = timezone(timedelta(hours=1))
    for series in data:
        parts = [p.strip() for p in series["Nombre"].split(".") if p.strip()]
        dims = parts[1:4]
        if "Todas las edades" not in dims or any(d not in ("Total", "Todas las edades") for d in dims):
            continue
        if not series["Data"]:
            continue
        point = series["Data"][0]
        date = datetime.fromtimestamp(point["Fecha"] / 1000, madrid).date().isoformat()
        if key(parts[0]) == "TOTALNACIONAL":
            national = (point["Valor"], date)
            continue
        try:
            code = region_code(parts[0])
        except ValueError:
            continue  # provinces or other areas, not needed
        if code in pop:
            raise ValueError(f"Two population series for {parts[0]}")
        pop[code] = (int(point["Valor"]), date)
    check("Population: 19 regions found", len(pop) == 19, f"{len(pop)} found")
    dates = {d for _, d in pop.values()}
    check("Population: all dated 2025-01-01", dates == {"2025-01-01"}, str(dates))
    total = sum(v for v, _ in pop.values())
    if national:
        check("Population: regions add up to INE national total", total == int(national[0]),
              f"regions {total:,} vs national {int(national[0]):,}")
    return pop


# ---------------------------------------------------------------------------
# 3. CITCO victims (typed from the PDF, with report page)
# ---------------------------------------------------------------------------
PURPOSE = {
    "Sex trafficking": "sex_trafficking",
    "Sexual exploitation": "sexual_exploitation",
    "Labour trafficking": "labour_trafficking",
    "Labour exploitation": "labour_exploitation",
    "Forced marriage": "forced_marriage",
    "Forced criminality": "forced_criminality",
    "Forced begging": "forced_begging",
}
RELEVANT = ["sex_trafficking", "sexual_exploitation", "forced_criminality"]  # closest to forced prostitution and drug dealing


def load_trafficking():
    rows = []
    with open(MANUAL / "citco_victims_by_region_typed.csv", encoding="utf-8", newline="") as f:
        for r in csv.DictReader(f):
            code = region_code(r["Autonomous community"])
            check_code = r["INE code"].zfill(2)
            if check_code != code:
                raise ValueError(f"INE code mismatch for {r['Autonomous community']}: {check_code} vs {code}")
            p = PURPOSE[r["Purpose"]]
            for y in YEARS:
                rows.append((code, NAME[code], y, p, int(r[str(y)]), r["Report page"]))
    check("Trafficking: 19 regions x 7 purposes x 5 years", len(rows) == 19 * 7 * 5, f"{len(rows)} rows")
    totals = {}
    with open(MANUAL / "citco_national_totals_typed.csv", encoding="utf-8", newline="") as f:
        for r in csv.DictReader(f):
            totals[PURPOSE[r["Purpose"]]] = {y: int(r[str(y)]) for y in YEARS}
    gaps = []
    for p, by_year in totals.items():
        for y, t in by_year.items():
            s = sum(v for c, _, yy, pp, v, _ in rows if pp == p and yy == y)
            if s != t:
                gaps.append(f"{p} {y}: regions {s} vs report {t}")
    note("Trafficking: regional sums vs the report's national totals",
         "; ".join(gaps) + " (gaps are in the report itself; values rechecked against the PDF)" if gaps else "all match")
    return rows, totals


# ---------------------------------------------------------------------------
# 4. NGO directory
# ---------------------------------------------------------------------------
def clean_url(u):
    u = (u or "").strip().lower()
    for prefix in ("https://", "http://"):
        if u.startswith(prefix):
            u = u[len(prefix):]
    if u.startswith("www."):
        u = u[4:]
    return u.rstrip("/")


def load_ngos():
    out, seen_web, seen_name, fixes = [], {}, {}, []
    with open(MANUAL / "ngo_directory.csv", encoding="utf-8", newline="") as f:
        for r in csv.DictReader(f):
            name = " ".join(r["Name"].split())
            code = region_code(r["Autonomous community"])
            if r["INE code"].strip().zfill(2) != code:
                fixes.append(f"{name}: INE code {r['INE code']} -> {code}")
            city = " ".join(r["City"].split())
            web = clean_url(r["Website"])
            focus = r["Focus area"]
            flags = {k: int(k.lower() in focus.lower()) for k in ("Exploitation", "Addiction", "Homelessness", "Migration")}
            year = r["Year founded"].strip()
            out.append([name, code, NAME[code], " ".join(r["Province"].split()), city,
                        int(year) if year.isdigit() else "", r["Population served"].strip(), focus.strip(),
                        r["Services"].strip(), web, flags["Exploitation"], flags["Addiction"],
                        flags["Homelessness"], flags["Migration"], r["Data source"].strip(), r["Notes"].strip()])
    # A duplicate is the same website in the same region, or the same name.
    # Regional branches of one organisation share a national website and stay
    # as separate rows, because coverage is counted per region.
    dupes, branches = [], []
    for row in out:
        if row[9]:
            wk = (row[9], row[1])
            if wk in seen_web:
                dupes.append(f"{row[0]} shares {row[9]} with {seen_web[wk]} in the same region")
            elif any(w == row[9] for w, _ in seen_web):
                branches.append(f"{row[0]} ({row[9]})")
            seen_web[wk] = row[0]
        k = key(row[0])
        if k in seen_name:
            dupes.append(f"{row[0]} duplicates {seen_name[k]}")
        seen_name[k] = row[0]
    check("NGOs: no duplicates (same website in the same region, or same name)", not dupes,
          "; ".join(dupes) or f"{len(out)} organisations")
    note("NGOs: regional branches sharing a national website (kept, one row per region)",
         "; ".join(branches) or "none")
    check("NGOs: INE codes consistent with region names", not fixes, "; ".join(fixes))
    missing = [r[0] for r in out if not r[9]]
    note("NGOs: missing websites", f"{len(missing)}: " + "; ".join(missing) if missing else "none")
    return out


# ---------------------------------------------------------------------------
# 5. Join, rates, index
# ---------------------------------------------------------------------------
def minmax(d):
    lo, hi = min(d.values()), max(d.values())
    return {k: (v - lo) / (hi - lo) for k, v in d.items()}


def main():
    hate = load_hate_crimes()
    pop = load_population()
    traf, traf_totals = load_trafficking()
    ngos = load_ngos()

    # Hate crimes: regions vs national total (difference = abroad + unknown)
    def hc(code, year, motive, clas="total"):
        for r in hate:
            if r[0] == code and r[2] == year and r[3] == motive and r[4] == clas:
                return r[5]
        return None

    for y in YEARS:
        regions = sum(hc(c, y, "sogi") for c in NAME)
        extra = sum(hc(c, y, "sogi") or 0 for c in ("EX", "UN"))
        check(f"Hate crimes {y}: regions + abroad + unknown = national (SOGI)",
              regions + extra == hc("00", y, "sogi"), f"{regions} + {extra} vs {hc('00', y, 'sogi')}")
        classes = hc("00", y, "sogi", "criminal") + hc("00", y, "sogi", "administrative_other")
        check(f"Hate crimes {y}: criminal + administrative = total (SOGI, national)",
              classes == hc("00", y, "sogi"), f"{classes} vs {hc('00', y, 'sogi')}")

    # --- regions.csv
    n_regions = write_csv("regions.csv", ["ine_code", "region", "population_2025_01_01", "rated_in_index"],
                          [[c, NAME[c], pop[c][0], int(c not in SMALL_POPULATION)] for c in NAME])

    # --- hate_crimes_long.csv / trafficking_long.csv / ngos_clean.csv
    write_csv("hate_crimes_long.csv", ["ine_code", "region", "year", "motive", "classification", "incidents", "source_file"], hate)
    write_csv("trafficking_long.csv", ["ine_code", "region", "year", "purpose", "victims", "report_page"], traf)
    write_csv("ngos_clean.csv", ["name", "ine_code", "region", "province", "city", "year_founded", "population_served",
                                 "focus_area", "services", "website", "focus_exploitation", "focus_addiction",
                                 "focus_homelessness", "focus_migration", "data_source", "notes"], ngos)

    # --- indicators_long.csv: the Phase 3 join format
    long_rows = []
    for c in NAME:
        long_rows.append([c, NAME[c], 2025, "population", pop[c][0], "INE ECP table 56943, 1 Jan 2025"])
        for y in YEARS:
            long_rows.append([c, NAME[c], y, "hate_crimes_sogi", hc(c, y, "sogi"), "Interior crime statistics portal"])
            long_rows.append([c, NAME[c], y, "hate_crimes_all_motives", hc(c, y, "all_motives"), "Interior crime statistics portal"])
            for p in PURPOSE.values():
                v = next(r[4] for r in traf if r[0] == c and r[2] == y and r[3] == p)
                long_rows.append([c, NAME[c], y, f"victims_{p}", v, "CITCO Balance 2021-2025 (typed)"])
        long_rows.append([c, NAME[c], 2026, "ngos_in_directory", sum(1 for n in ngos if n[1] == c), "Own NGO directory, Dec 2026"])
    write_csv("indicators_long.csv", ["ine_code", "region", "year", "indicator", "value", "source"], long_rows)
    check("Join: no missing values in indicators_long.csv", all(r[4] is not None for r in long_rows),
          f"{len(long_rows)} rows")

    # --- region_year.csv
    ry = []
    for c in NAME:
        p = pop[c][0]
        for y in YEARS:
            v = {pp: next(r[4] for r in traf if r[0] == c and r[2] == y and r[3] == pp) for pp in PURPOSE.values()}
            rel = sum(v[k] for k in RELEVANT)
            allv = sum(v.values())
            s = hc(c, y, "sogi")
            ry.append([c, NAME[c], y, p, s, hc(c, y, "all_motives")] + [v[k] for k in PURPOSE.values()] +
                      [rel, allv, round(s / p * 1e5, 2), round(rel / p * 1e5, 2), round(allv / p * 1e5, 2),
                       int(c in SMALL_POPULATION)])
    write_csv("region_year.csv", ["ine_code", "region", "year", "population_2025", "hate_crimes_sogi",
                                  "hate_crimes_all_motives"] + [f"victims_{k}" for k in PURPOSE.values()] +
              ["victims_relevant", "victims_all_purposes", "sogi_per_100k", "victims_relevant_per_100k",
               "victims_all_per_100k", "small_population_flag"], ry)

    # --- region_summary.csv + risk index (same method as the sheet's Risk index tab)
    summ = {}
    for c in NAME:
        p = pop[c][0]
        sogi5 = sum(hc(c, y, "sogi") for y in YEARS)
        rel5 = sum(r[4] for r in traf if r[0] == c and r[3] in RELEVANT)
        n = sum(1 for x in ngos if x[1] == c)
        summ[c] = {"sogi": round(sogi5 / 5 / p * 1e5, 2), "rel": round(rel5 / 5 / p * 1e5, 2),
                   "ngos": n, "cov": round(n / p * 1e6, 2),
                   "expl": sum(x[10] for x in ngos if x[1] == c), "addi": sum(x[11] for x in ngos if x[1] == c)}
    rated = [c for c in NAME if c not in SMALL_POPULATION]
    s_sc = minmax({c: summ[c]["sogi"] for c in rated})
    e_sc = minmax({c: summ[c]["rel"] for c in rated})
    idx = {c: (s_sc[c] + e_sc[c]) / 2 for c in rated}
    mx = statistics.median(idx.values())
    my = statistics.median(summ[c]["cov"] for c in rated)
    rank = {c: i + 1 for i, c in enumerate(sorted(rated, key=lambda c: -idx[c]))}

    # Sensitivity checks: A = 2025 only; B = all seven purposes (labour included)
    s25 = {c: round(hc(c, 2025, "sogi") / pop[c][0] * 1e5, 2) for c in rated}
    r25 = {c: round(sum(r[4] for r in traf if r[0] == c and r[2] == 2025 and r[3] in RELEVANT) / pop[c][0] * 1e5, 2)
           for c in rated}
    a5 = {c: round(sum(r[4] for r in traf if r[0] == c) / 5 / pop[c][0] * 1e5, 2) for c in rated}
    s25s, r25s, a5s = minmax(s25), minmax(r25), minmax(a5)
    idx_a = {c: (s25s[c] + r25s[c]) / 2 for c in rated}
    idx_b = {c: (s_sc[c] + a5s[c]) / 2 for c in rated}

    def quadrant(c, index):
        if c not in index:
            return "Not rated: population under 100,000"
        hi, low = index[c] >= statistics.median(index.values()), summ[c]["cov"] < my
        return ("Priority: high risk, low coverage" if low else "High risk, higher coverage") if hi else \
               ("Lower risk, low coverage" if low else "Lower risk, higher coverage")

    runs = {c: sum(quadrant(c, ix).startswith("Priority") for ix in (idx, idx_a, idx_b)) for c in rated}
    note("2x2 split points (medians of the 17 rated regions)",
         f"risk index {mx:.3f}; NGOs per million {my:.2f}; check A {statistics.median(idx_a.values()):.3f}; "
         f"check B {statistics.median(idx_b.values()):.3f}")

    write_csv("region_summary.csv", ["ine_code", "region", "population_2025", "sogi_per_100k_avg_2021_2025",
                                     "victims_relevant_per_100k_avg_2021_2025", "ngos_in_directory",
                                     "ngos_per_million", "ngos_focus_exploitation", "ngos_focus_addiction",
                                     "risk_index", "risk_rank", "quadrant",
                                     "risk_index_2025_only", "quadrant_2025_only",
                                     "risk_index_all_purposes", "quadrant_all_purposes", "runs_in_priority_of_3"],
              [[c, NAME[c], pop[c][0], summ[c]["sogi"], summ[c]["rel"], summ[c]["ngos"], summ[c]["cov"],
                summ[c]["expl"], summ[c]["addi"], round(idx[c], 3) if c in idx else "",
                rank.get(c, ""), quadrant(c, idx),
                round(idx_a[c], 3) if c in idx_a else "", quadrant(c, idx_a),
                round(idx_b[c], 3) if c in idx_b else "", quadrant(c, idx_b), runs.get(c, "")] for c in NAME])

    sheet_runs = {"01": 3, "10": 3, "16": 3, "05": 2, "07": 2, "09": 2, "08": 1}
    off_runs = [f"{NAME[c]} {runs[c]} vs sheet {sheet_runs.get(c, 0)}" for c in rated if runs[c] != sheet_runs.get(c, 0)]
    check("2x2: runs in the priority quadrant match the Google Sheet", not off_runs,
          "; ".join(off_runs) or "robust priorities: " + ", ".join(NAME[c] for c in rated if runs[c] == 3))

    # Cross-check against the Google Sheet (Risk index tab, 5 Dec 2026)
    sheet = {"01": 0.497, "02": 0.150, "03": 0.229, "04": 0.171, "05": 0.310, "06": 0.165, "07": 0.250,
             "08": 0.113, "09": 0.352, "10": 0.512, "11": 0.012, "12": 0.109, "13": 0.194, "14": 0.565,
             "15": 0.206, "16": 0.502, "17": 0.000}
    off = [f"{NAME[c]} {round(idx[c], 3)} vs sheet {v}" for c, v in sheet.items() if abs(round(idx[c], 3) - v) > 0.0005]
    check("Index: matches the Google Sheet's Risk index tab", not off, "; ".join(off) or "17 of 17 regions match")
    check("NGOs: 27 organisations, Ceuta has none", len(ngos) == 27 and summ["18"]["ngos"] == 0,
          f"{len(ngos)} organisations; Ceuta {summ['18']['ngos']}")
    note("Population denominator", "2025 population is used for every year 2021-2025 (only 2025 is in data/raw).")
    note("Coverage", "CITCO does not say which police forces it covers; the hate-crime portal includes regional and local police.")

    # --- validation_report.md
    lines = ["# Validation report", "", f"Run: {datetime.now().strftime('%Y-%m-%d %H:%M')}", "",
             "| Check | Result | Detail |", "| --- | --- | --- |"]
    lines += [f"| {n} | {r} | {d.replace('|', '/')} |" for n, r, d in CHECKS]
    (CLEAN / "validation_report.md").write_text("\n".join(lines) + "\n", encoding="utf-8")

    fails = [c for c in CHECKS if c[1] == "FAIL"]
    for n, r, d in CHECKS:
        print(f"[{r}] {n}: {d}")
    print(f"\n{len(CHECKS)} checks, {len(fails)} failed. Files written to {CLEAN.relative_to(ROOT)}/")
    sys.exit(1 if fails else 0)


if __name__ == "__main__":
    main()
