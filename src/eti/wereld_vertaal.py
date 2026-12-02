"""Engelse versie van t94 (PBL SDE++ 2026) voor de tweede werkmap: t123_subsidy_per_tonne.

t94 staat in tableau/data_en nog met Nederlandse categorieen en waarden. Deze tabel vertaalt die en voegt
een kolom toe die laat zien of een techniek onder of boven de verwachte CO2-prijs blijft.
Draaien vanuit de repo-root:  PYTHONPATH=src python3 -m eti.wereld_vertaal
"""
import csv
import os
from pathlib import Path

ROOT = Path(os.environ.get("ETI_ROOT", Path(__file__).resolve().parents[2]))
D = ROOT / "tableau" / "data_en"
UIT = [ROOT / "tableau" / "data", ROOT / "tableau" / "data_en"]

CATEGORIE = {
    "Zon-pv groter dan 20 MWp grondgebonden": "Solar ground-mounted over 20 MWp",
    "Zon-pv 1 tot 20 MWp grondgebonden": "Solar ground-mounted 1 to 20 MWp",
    "Zon-pv groter dan 1 MWp gebouwgebonden": "Solar rooftop over 1 MWp",
    "Zon-pv 15 kWp tot 1 MWp gebouwgebonden": "Solar rooftop 15 kWp to 1 MWp",
    "Zon-pv groter dan 1 MWp drijvend op water": "Solar floating over 1 MWp",
    "Wind op land 8.0 m/s of meer": "Onshore wind 8.0 m/s or more",
    "Wind op land 7.5 tot 8.0 m/s": "Onshore wind 7.5 to 8.0 m/s",
    "Wind op land 7.0 tot 7.5 m/s": "Onshore wind 7.0 to 7.5 m/s",
    "Wind op land onder 6.75 m/s": "Onshore wind below 6.75 m/s",
    "Diepe geothermie 20 MWth of meer basislast": "Deep geothermal 20 MWth or more",
    "Diepe geothermie onder 12 MWth basislast": "Deep geothermal below 12 MWth",
    "Zonthermie 1 MWth of meer voor warmtenet": "Solar thermal for heat network",
    "Industriele warmtepomp gesloten systeem 8000 uur": "Industrial heat pump 8000 hours",
    "Industriele warmtepomp gesloten systeem 3000 uur": "Industrial heat pump 3000 hours",
    "Elektrische boiler industrie": "Electric boiler industry",
    "Elektrische boiler stadsverwarming": "Electric boiler district heating",
    "Waterstof elektrolyse directe lijn windpark": "Hydrogen electrolysis direct line wind",
    "Waterstof elektrolyse directe lijn zonnepark": "Hydrogen electrolysis direct line solar",
    "Waterstof elektrolyse netgekoppeld met wind op zee": "Hydrogen electrolysis grid with offshore wind",
    "Allesvergisting hernieuwbaar gas": "Biogas from digestion",
    "CCS variant 2A bestaande installatie": "CCS existing capture installation",
    "CCS variant 5A post-combustion bestaande industrie": "CCS post-combustion existing industry",
    "Direct air capture": "Direct air capture",
}
TECHNIEK = {"Zon": "Solar", "Wind": "Wind", "Warmte": "Heat", "Elektrificatie": "Electrification",
            "Waterstof": "Hydrogen", "Groen gas": "Green gas", "CCS": "CCS"}
USD_EUR = 1.0824  # zelfde koers als in de rest van de repo


def ets_eur():
    """EU ETS-prijs van het laatste jaar uit t109 (Wereldbank), omgerekend naar EUR per ton."""
    with open(D / "t109_carbon_prices.csv", encoding="utf-8") as f:
        r = [x for x in csv.DictReader(f) if x["Instrument"] == "EU ETS" and x["Price USD per tCO2e"]]
    laatste = max(r, key=lambda x: x["Year"])
    return round(float(laatste["Price USD per tCO2e"]) / USD_EUR, 1), laatste["Year"]


def main():
    ETS, jaar = ets_eur()
    rijen = []
    with open(D / "t94_subsidy_per_tonne.csv", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            per_ton = float(r["Subsidy intensity EUR per tonne CO2"])
            cap = r["Capped"].replace("ja", "yes").replace("nee", "no")
            rijen.append([CATEGORIE[r["Category"]], TECHNIEK[r["Technology"]], per_ton, r["Base amount EUR per kWh"],
                          r["Long-term price EUR per kWh"], cap, "below ETS" if per_ton <= ETS else "above ETS", ETS])
    for r in rijen:
        assert all("," not in str(v) for v in r), r
    for map_ in UIT:
        with open(map_ / "t123_subsidy_per_tonne.csv", "w", newline="", encoding="utf-8") as f:
            w = csv.writer(f)
            w.writerow(["Category", "Technology", "Subsidy EUR per tonne CO2", "Base amount EUR per kWh",
                        "Long-term price EUR per kWh", "Capped", "Versus ETS", "EU ETS EUR per tonne"])
            w.writerows(rijen)
    print("t123_subsidy_per_tonne.csv", len(rijen), "rijen; EU ETS", jaar, ETS, "EUR/t")


REGIO = {"AFR": "Sub-Saharan Africa", "EAP": "East Asia and Pacific", "ECA": "Europe and Central Asia",
         "LCR": "Latin America and Caribbean", "MENA": "Middle East and North Africa", "SOA": "South Asia",
         "Other": "High income"}


def schrijf(naam, kop, rijen):
    for r in rijen:
        assert all("," not in str(v) for v in r), r
    for map_ in UIT:
        with open(map_ / naam, "w", newline="", encoding="utf-8") as f:
            w = csv.writer(f)
            w.writerow(kop)
            w.writerows(rijen)
    print(naam, len(rijen), "rijen")


def lbnl():
    """t124: LBNL Utility-Scale Solar per jaar, met leesbare kolommen."""
    per_jaar = {}
    with open(D / "t114_lbnl_solar_cost.csv", encoding="utf-8") as f:
        rd = csv.reader(f)
        next(rd)
        for serie, jaar, proj, mw, a, b in rd:
            r = per_jaar.setdefault(int(jaar), {"Projects": proj, "Capacity MW": mw})
            if serie == "LCOE":
                r["LCOE"], r["LCOE credits"] = round(float(a), 1), round(float(b), 1)
            else:
                r["Cost"], r["Cost median"] = float(a), float(b)
    rijen = [[j, int(float(r["Projects"])), round(float(r["Capacity MW"])), r.get("LCOE", ""), r.get("LCOE credits", ""),
              r.get("Cost", ""), r.get("Cost median", "")] for j, r in sorted(per_jaar.items())]
    schrijf("t124_us_solar_cost.csv", ["Year", "Projects", "Capacity MW", "LCOE USD per MWh",
            "LCOE with tax credits USD per MWh", "Installed cost USD per Wac", "Installed cost median USD per Wac"], rijen)


def solargis():
    """t125: Solargis per land met regio, jaaropbrengst en rang."""
    with open(D / "t115_solargis_pv_potential.csv", encoding="utf-8") as f:
        rd = list(csv.DictReader(f))
    k = list(rd[0].keys())
    rd.sort(key=lambda r: -float(r[k[4]]))
    rijen = []
    for i, r in enumerate(rd, 1):
        land = r["Country"].replace(",", "").replace(" (Neth.)", "")
        rijen.append([r["ISO3"], land, REGIO.get(r["World Bank region"], r["World Bank region"]),
                      round(float(r[k[3]]) * 365), round(float(r[k[4]]) * 365), round(float(r[k[5]]) * 1000, 1),
                      round(float(r[k[6]]), 2), i, "Netherlands" if r["ISO3"] == "NLD" else "Other"])
    schrijf("t125_solar_potential.csv", ["ISO3", "Country", "Region", "Irradiation kWh per m2 per year",
            "Yield kWh per kWp per year", "LCOE 2018 USD per MWh", "Seasonality index", "Rank", "Is NL"], rijen)


FASE = {"operating": ("Operating", 1), "construction": ("Construction", 2), "pre-construction": ("Pre-construction", 3),
        "announced": ("Announced", 4), "shelved": ("Shelved", 5), "shelved - inferred 2 y": ("Shelved", 5),
        "cancelled": ("Cancelled", 6), "cancelled - inferred 4 y": ("Cancelled", 6), "mothballed": ("Retired", 7),
        "retired": ("Retired", 7)}
PIJPLIJN = {"Construction", "Pre-construction", "Announced"}


def gem():
    """t126: GEM zon en wind per land en fase, met pijplijnvlag."""
    som = {}
    with open(D / "t118_gem_solar_wind.csv", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            fase, orde = FASE[r["Status"]]
            k = (r["Technology"], r["Country"].replace(",", ""), fase, orde)
            a = som.setdefault(k, [0, 0.0])
            a[0] += int(float(r["Projects"]))
            a[1] += float(r["Capacity MW"])
    rijen = [[t, land, fase, orde, "Pipeline" if fase in PIJPLIJN else ("Operating" if fase == "Operating" else "Stopped"),
              p, round(mw / 1000, 3), "Netherlands" if land == "Netherlands" else "Other"]
             for (t, land, fase, orde), (p, mw) in sorted(som.items())]
    schrijf("t126_gem_pipeline.csv", ["Technology", "Country", "Stage", "Stage order", "Stage group", "Projects",
            "Capacity GW", "Is NL"], rijen)


RISE_ISO = {"Congo Dem. Rep.": "COD", "Congo Rep.": "COG", "Egypt": "EGY", "Iran": "IRN", "Korea Rep.": "KOR",
            "Lao PDR": "LAO", "Slovak Republic": "SVK", "United States": "USA", "Venezuela RB": "VEN", "Yemen Rep.": "YEM",
            "Finland": "FIN"}


def rise():
    """t129: RISE 2023 per land (hernieuwbaar en efficiency, plus 2010) gekoppeld aan Solargis-opbrengst via ISO3."""
    import re
    n = lambda x: re.sub(r"[^a-z]", "", x.lower())
    with open(D / "t125_solar_potential.csv", encoding="utf-8") as f:
        sg = {n(r["Country"]): r for r in csv.DictReader(f)}
    iso = {r["ISO3"]: r for r in sg.values()}
    score = {}
    with open(D / "t116_rise_scores.csv", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            score.setdefault(r["Country"], {"Income group": r["Income group"], "Region": r["Region"]})[(r["Pillar"], r["Year"])] = float(r["Overall score"])
    rijen = []
    for land, d in sorted(score.items()):
        code = RISE_ISO.get(land) or (sg[n(land)]["ISO3"] if n(land) in sg else "")
        y = iso.get(code, {}).get("Yield kWh per kWp per year", "")
        re23 = d[("RE", "2023")]
        zone = "Advanced" if re23 >= 67 else ("Intermediate" if re23 >= 34 else "Weak")
        rijen.append([code, land.replace(",", ""), d["Income group"], d["Region"].replace(",", "").replace("&", "and"),
                      round(re23, 1), round(d[("RE", "2010")], 1), round(d[("EE", "2023")], 1), zone, y,
                      "Netherlands" if land == "Netherlands" else "Other"])
    schrijf("t129_rise_2023.csv", ["ISO3", "Country", "Income group", "Region", "Renewables policy score 2023",
            "Renewables policy score 2010", "Efficiency policy score 2023", "Policy zone", "Yield kWh per kWp per year", "Is NL"], rijen)


if __name__ == "__main__":
    main()
    lbnl()
    solargis()
    gem()
    rise()
