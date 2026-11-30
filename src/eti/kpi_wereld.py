"""KPI-tegels voor de tweede werkmap (Solar and storage in the world).

Schrijft t122_kpi_world.csv met dezelfde kolommen als t50_kpi_dashboards, zodat het KPI-blad uit de
eerste werkmap hier ongewijzigd werkt. Waarden worden uit de tabellen berekend, niet met de hand ingevuld.

Draaien vanuit de repo-root:  PYTHONPATH=src python3 -m eti.kpi_wereld
"""
import csv
import os
from collections import defaultdict
from pathlib import Path

ROOT = Path(os.environ.get("ETI_ROOT", Path(__file__).resolve().parents[2]))
D = ROOT / "tableau" / "data_en"
UIT = [ROOT / "tableau" / "data", ROOT / "tableau" / "data_en"]
LADEN = {"Battery charging", "Pumped hydro charging"}


def lees(naam):
    with open(D / naam, encoding="utf-8") as f:
        return list(csv.DictReader(f))


def kpi(dash, nr, naam, waarde, tekst, vergelijking, referentie, richting):
    return [dash, nr, naam, round(waarde, 4), tekst, vergelijking, referentie, richting]


def australie():
    g = lees("t121_australia_generation_daily.csv")
    maand = defaultdict(lambda: defaultdict(float))
    regio = defaultdict(lambda: defaultdict(float))
    for r in g:
        if r["Fuel group"] in LADEN:
            continue
        e = float(r["Energy MWh"])
        if r["Network"] == "NEM":
            maand[r["Date"][:7]][r["Fuel group"]] += e
        if r["Date"].startswith("2025"):
            regio[r["Region"]][r["Fuel group"]] += e
    aandeel = lambda m, grp: maand[m][grp] / sum(maand[m].values()) * 100
    laatste = max(maand)
    j, mnd = laatste.split("-")
    vorig = f"{int(j) - 1}-{mnd}"
    eerste = min(maand)
    zon, zon_v = aandeel(laatste, "Solar"), aandeel(vorig, "Solar")
    bat, bat_0 = aandeel(laatste, "Battery discharging"), aandeel(eerste, "Battery discharging")
    sa = regio["SA1"]; sa_t = sum(sa.values())

    p = lees("t120_australia_price_daily.csv")
    jaar = defaultdict(list)
    for r in p:
        if r["Network"] == "NEM":
            jaar[r["Date"][:4]].append(float(r["Price AUD per MWh"]))
    j_nu, j_vor = max(jaar), str(int(max(jaar)) - 1)
    prijs, prijs_v = sum(jaar[j_nu]) / len(jaar[j_nu]), sum(jaar[j_vor]) / len(jaar[j_vor])
    return [
        kpi("W1", 1, "Solar share NEM", zon, f"{zon:.1f}%", f"{vorig}: {zon_v:.1f}%", f"{laatste} · monthly share", "good"),
        kpi("W1", 2, "Battery share NEM", bat, f"{bat:.1f}%", f"{eerste}: {bat_0:.1f}%", f"{laatste} · discharge", "good"),
        kpi("W1", 3, "NEM average price", prijs, f"{prijs:.0f} AUD/MWh", f"{j_vor}: {prijs_v:.0f}", f"{j_nu} to date", "good" if prijs < prijs_v else "bad"),
        kpi("W1", 4, "Wind in South Australia", sa["Wind"] / sa_t * 100, f"{sa['Wind'] / sa_t * 100:.0f}%",
            f"solar {sa['Solar'] / sa_t * 100:.0f}%", "2025", "neutral"),
    ]


def wereld():
    d = {(r["Region"], r["Category"], r["Year"]): float(r["Investment USD billion"]) for r in lees("t112_wei_investment.csv")}
    w = lambda c, j: d[("World", c, j)]
    nu = max(j for (_, _, j) in d)
    clean, fos = w("Clean energy", nu), w("Fossil fuels", nu)
    zon_jaren = {j: w("Solar", j) for (r, c, j) in d if r == "World" and c == "Solar"}
    piek = max(zon_jaren, key=zon_jaren.get)
    return [
        kpi("W2", 1, "Clean energy investment", clean, f"{clean:,.0f} bn USD".replace(",", " "),
            f"2015: {w('Clean energy', '2015'):,.0f}".replace(",", " "), f"{nu} · IEA estimate", "good"),
        kpi("W2", 2, "Clean per fossil dollar", clean / fos, f"{clean / fos:.1f}",
            f"2015: {w('Clean energy', '2015') / w('Fossil fuels', '2015'):.1f}", f"{nu}", "good"),
        kpi("W2", 3, "Battery storage investment", w("Battery storage", nu), f"{w('Battery storage', nu):.0f} bn USD",
            f"2020: {w('Battery storage', '2020'):.1f}", f"{nu}", "good"),
        kpi("W2", 4, "Solar investment", w("Solar", nu), f"{w('Solar', nu):.0f} bn USD",
            f"{piek} peak: {zon_jaren[piek]:.0f}", "lower module prices", "bad" if w("Solar", nu) < zon_jaren[piek] else "good"),
    ]


def kapitaal():
    w = [r for r in lees("t85_wacc_by_country.csv") if r["Technology"] == "Solar PV"]
    wacc = {r["Country"]: float(r["WACC %"]) for r in w}
    fin = {r["Country"]: float(r["Financing share of LCOE %"]) for r in w}
    ig = sorted(float(r["WACC %"]) for r in w if r["Investment grade"] == "True")
    nig = sorted(float(r["WACC %"]) for r in w if r["Investment grade"] == "False")
    med = lambda v: (v[len(v) // 2] + v[(len(v) - 1) // 2]) / 2
    hoog = max(w, key=lambda r: float(r["WACC %"]))
    risico = {r["Country"]: float(r["Country risk premium pct"]) for r in lees("t108_country_risk.csv")}
    afrika = sorted(float(r["Country risk premium pct"]) for r in lees("t108_country_risk.csv") if r["Region"] == "Africa")
    return [
        kpi("W3", 1, "Solar WACC Netherlands", wacc["Netherlands"], f"{wacc['Netherlands']:.1f}%",
            f"capital {fin['Netherlands']:.0f}% of LCOE", "IRENA cost of capital 2024", "neutral"),
        kpi("W3", 2, "Solar WACC India", wacc["India"], f"{wacc['India']:.1f}%",
            f"capital {fin['India']:.0f}% of LCOE", f"{wacc['India'] / wacc['Netherlands']:.1f}x the Netherlands", "bad"),
        kpi("W3", 3, "Below investment grade", med(nig), f"{med(nig):.1f}%",
            f"investment grade: {med(ig):.1f}%", f"median of {len(nig)} and {len(ig)} countries", "bad"),
        kpi("W3", 4, "Country risk premium Africa", med(afrika), f"{med(afrika):.1f}%",
            f"Netherlands: {risico['Netherlands']:.1f}%", f"median of {len(afrika)} countries · Damodaran 2026", "bad"),
    ]


def main():
    rijen = australie() + wereld() + kapitaal()
    for r in rijen:
        assert all("," not in str(v) for v in r), r
    for map_ in UIT:
        with open(map_ / "t122_kpi_world.csv", "w", newline="", encoding="utf-8") as f:
            c = csv.writer(f)
            c.writerow(["Dashboard", "Order", "KPI", "Value", "Text", "Comparison", "Reference", "Direction"])
            c.writerows(rijen)
    for r in rijen:
        print(r)


if __name__ == "__main__":
    main()
