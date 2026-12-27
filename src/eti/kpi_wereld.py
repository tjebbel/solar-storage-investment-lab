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


def lcoe():
    r = lees("t92_solar_lcoe_country.csv")
    boven = lambda k: sum(1 for x in r if float(x[k]) > 0)
    irena, eigen, vorig = boven("Margin IRENA EUR/MWh"), boven("Margin own model EUR/MWh"), boven("Margin previous assumption EUR/MWh")
    nl = next(x for x in r if x["Country"] == "Netherlands")
    t = lees("t93_irena_solar_country.csv")
    jaar = max(x["Year"] for x in t)
    laag = min((x for x in t if x["Year"] == jaar), key=lambda x: float(x["LCOE USD/MWh"]))
    de = {x["Year"]: float(x["LCOE USD/MWh"]) for x in t if x["Country"] == "Germany"}
    eerste = min(de)
    return [
        kpi("W4", 1, "Solar above its cost", irena, f"{irena} of {len(r)}",
            f"own model: {eigen} · old assumption: {vorig}", "IRENA 2024 project costs · 2025 prices", "neutral"),
        kpi("W4", 2, "Dutch solar margin", float(nl["Margin IRENA EUR/MWh"]), f"{float(nl['Margin IRENA EUR/MWh']):+.0f} EUR/MWh",
            f"capture {float(nl['Solar capture price EUR/MWh']):.0f} · cost {float(nl['LCOE IRENA EUR/MWh']):.0f}", "2025", "good"),
        kpi("W4", 3, "Cheapest solar", float(laag["LCOE USD/MWh"]), f"{float(laag['LCOE USD/MWh']):.0f} USD/MWh",
            f"{laag['Country']} {jaar}", "IRENA country average", "good"),
        kpi("W4", 4, "German solar cost fall", (1 - de[jaar] / de[eerste]) * 100, f"-{(1 - de[jaar] / de[eerste]) * 100:.0f}%",
            f"{eerste}: {de[eerste]:.0f} USD/MWh", f"{jaar}: {de[jaar]:.0f}", "good"),
    ]


def hedge():
    r = lees("t78_solar_battery_hedge.csv")
    h = [x for x in r if x["Reading"].startswith("hedge")]
    mw = sorted(float(x["Battery MW per solar MW to offset"]) for x in h)
    med = (mw[len(mw) // 2] + mw[(len(mw) - 1) // 2]) / 2
    w = lees("t79_battery_drivers.csv")
    r2 = float(w[0]["R2 daily spread"])
    eur = float(w[0]["EUR per MW per EUR/MWh of spread"])
    nl = {x["Year"]: float(x["Battery revenue per MW"]) for x in w if x["Zone name"] == "Netherlands"}
    j = max(nl)
    return [
        kpi("W5", 1, "Zones where batteries offset solar", len(h), f"{len(h)} of {len(r)}",
            f"both down: {len(r) - len(h)} (Italy and the Nordics)", "2023 to 2025", "good"),
        kpi("W5", 2, "Battery MW to offset 1 MW solar", med, f"{med:.1f} MW",
            "median of the hedge zones", "1 000 full-load hours", "neutral"),
        kpi("W5", 3, "Spread explains battery revenue", r2, f"R2 {r2:.2f}",
            f"{eur:.0f} EUR/MW per EUR/MWh", "37 zones 2019 to 2025", "neutral"),
        kpi("W5", 4, "Dutch battery revenue", nl[j], f"{nl[j] / 1000:.0f}k EUR/MW",
            f"2023: {nl['2023'] / 1000:.0f}k", f"{j} · day-ahead upper bound", "good"),
    ]


def winstpool():
    r = lees("t60_value_chain.csv")
    ni = lambda x: float(x["Net income USD bn"])
    totaal = sum(ni(x) for x in r)
    verlies = sum(ni(x) for x in r if ni(x) < 0)
    winst = [x for x in r if ni(x) > 0]
    beste = max(r, key=lambda x: float(x["Net margin %"]))
    china = [x for x in r if x["Group"] == "China" and x["Chain order"] in ("1", "2", "3", "4")]
    return [
        kpi("W6", 1, "Net result of 10 makers", totaal, f"{totaal:.1f} bn USD",
            f"losses {verlies:.1f} · profits {sum(ni(x) for x in winst):.1f}", "2025 annual results", "bad"),
        kpi("W6", 2, "Chinese makers in loss", sum(1 for x in china if ni(x) < 0), f"{sum(1 for x in china if ni(x) < 0)} of {len(china)}",
            "polysilicon to modules", "2025", "bad"),
        kpi("W6", 3, "Best net margin", float(beste["Net margin %"]), f"{float(beste['Net margin %']):.0f}%",
            beste["Company"], beste["Segment"], "good"),
        kpi("W6", 4, "Profitable makers", len(winst), f"{len(winst)} of {len(r)}",
            " · ".join(x["Company"] for x in winst), "inverters storage and thin film", "neutral"),
    ]


def wachtrij():
    q = lees("t89_grid_queue.csv")
    laatste = max(x["Date"] for x in q)
    v = {(x["Date"], x["Grid operator"], x["Direction"]): float(x["Capacity MW"]) / 1000 for x in q}
    vorig = max(x["Date"] for x in q if x["Date"] < laatste and x["Date"].endswith("12-31"))
    eu = lees("t95_grid_queue_europe.csv")
    top = max(eu, key=lambda x: float(x["Queue as multiple of peak demand"]))
    nl = next(x for x in eu if x["Country"] == "Netherlands")
    ro, rf = v[(laatste, "Regional", "Offtake")], v[(laatste, "Regional", "Feed-in")]
    return [
        kpi("W7", 1, "Regional queue offtake", ro, f"{ro:.1f} GW",
            f"{vorig[:4]} end: {v[(vorig, 'Regional', 'Offtake')]:.1f} GW", f"{laatste} · Netbeheer Nederland", "bad"),
        kpi("W7", 2, "Regional queue feed-in", rf, f"{rf:.1f} GW",
            f"{vorig[:4]} end: {v[(vorig, 'Regional', 'Feed-in')]:.1f} GW", "fewer requests more MW", "bad"),
        kpi("W7", 3, "TenneT queue offtake", v[(laatste, "TenneT", "Offtake")], f"{v[(laatste, 'TenneT', 'Offtake')]:.1f} GW",
            f"feed-in: {v[(laatste, 'TenneT', 'Feed-in')]:.1f} GW", "high-voltage grid", "neutral"),
        kpi("W7", 4, "Largest queue vs peak demand", float(top["Queue as multiple of peak demand"]),
            f"{top['Country']}: {float(top['Queue as multiple of peak demand']):.0f}x",
            f"Netherlands: {float(nl['Queue as multiple of peak demand']):.1f}x", "definitions differ by country", "neutral"),
    ]


def flex():
    f = {x["Year"]: x for x in lees("t25_flex_nl.csv")}
    neg = float(f["2025"]["Negative hours"])
    ev = next(x for x in lees("t26_ev_net.csv") if x["Country"] == "Netherlands")
    return [
        kpi("W8", 1, "Negative-price hours", neg, f"{neg:.0f} h",
            f"2024: {float(f['2024']['Negative hours']):.0f} h", f"2026 to 15 Nov: {float(f['2026']['Negative hours']):.0f} h", "bad"),
        kpi("W8", 2, "Imbalance price 99th percentile", float(f["2025"]["Upward P99"]), f"{float(f['2025']['Upward P99']):.0f} EUR/MWh",
            f"2024: {float(f['2024']['Upward P99']):.0f}", "upward regulation 2025", "good"),
        kpi("W8", 3, "Electric cars Netherlands", float(ev["EV fleet"]), f"{float(ev['EV fleet']) / 1e6:.2f} million",
            f"{float(ev['Demand GWh per year']) / 1000:.1f} TWh a year", f"data to {ev['Latest available date'][:7]}", "good"),
        kpi("W8", 4, "Smart charging at midday", float(ev["Managed midday demand GW (assumption)"]),
            f"{float(ev['Managed midday demand GW (assumption)']):.1f} GW",
            f"unmanaged evening peak: {float(ev['Unmanaged peak GW (assumption)']):.1f} GW", "assumption", "neutral"),
    ]


def subsidie():
    r = lees("t123_subsidy_per_tonne.csv")
    v = {x["Category"]: float(x["Subsidy EUR per tonne CO2"]) for x in r}
    zon = v["Solar ground-mounted over 20 MWp"]
    h2 = max(x for c, x in v.items() if c.startswith("Hydrogen"))
    onder = sum(1 for x in r if x["Versus ETS"] == "below ETS")
    ets = float(r[0]["EU ETS EUR per tonne"])
    return [
        kpi("W9", 1, "Large solar per tonne CO2", zon, f"{zon:.0f} EUR/t", f"floating solar: {v['Solar floating over 1 MWp']:.0f}", "SDE++ 2026", "good"),
        kpi("W9", 2, "Hydrogen per tonne CO2", h2, f"{h2:,.0f} EUR/t".replace(",", " "), f"{h2 / zon:.0f}x large solar", "cap 400 EUR/t", "bad"),
        kpi("W9", 3, "Cheapest per tonne", min(v.values()), f"{min(v.values()):.0f} EUR/t", min(v, key=v.get), "SDE++ 2026", "neutral"),
        kpi("W9", 4, "Below the ETS price", onder, f"{onder} of {len(r)}", f"techniques at or under {ets:.0f} EUR/t", "EU ETS 2026 · World Bank", "neutral"),
    ]


def netkosten():
    r = [x for x in lees("t96_grid_costs.csv") if x["Group"].startswith("House")]
    j = max(x["Year"] for x in r)
    eu = next(x for x in r if x["Year"] == j and x["Code"].startswith("EU27"))
    r = [x for x in r if x["Code"] not in ("EA",) and not x["Code"].startswith("EU27")]
    nu = [x for x in r if x["Year"] == j]
    net = sorted(float(x["Network EUR/kWh"]) for x in nu)
    med = (net[len(net) // 2] + net[(len(net) - 1) // 2]) / 2
    nl = {x["Year"]: x for x in r if x["Code"] == "NL"}
    eerste = min(nl)
    rang = sorted(nu, key=lambda x: -float(x["Network EUR/kWh"]))
    pos = [x["Code"] for x in rang].index("NL") + 1
    return [
        kpi("W10", 1, "Dutch household grid cost", float(nl[j]["Network EUR/kWh"]) * 100, f"{float(nl[j]['Network EUR/kWh']) * 100:.1f} ct/kWh",
            f"{eerste}: {float(nl[eerste]['Network EUR/kWh']) * 100:.1f} ct", f"{j} · Eurostat", "bad"),
        kpi("W10", 2, "Rise since " + eerste, (float(nl[j]["Network EUR/kWh"]) / float(nl[eerste]["Network EUR/kWh"]) - 1) * 100,
            f"+{(float(nl[j]['Network EUR/kWh']) / float(nl[eerste]['Network EUR/kWh']) - 1) * 100:.0f}%", "households 2500 to 4999 kWh", f"{eerste} to {j}", "bad"),
        kpi("W10", 3, "Netherlands in Europe", pos, f"{pos} of {len(nu)}", "highest grid cost per kWh", j, "bad"),
        kpi("W10", 4, "European median", med * 100, f"{med * 100:.1f} ct/kWh",
            f"EU27 average {float(eu['Network EUR/kWh']) * 100:.1f} ct", f"{j} · {len(nu)} countries", "neutral"),
    ]


def zon():
    p = lees("t125_solar_potential.csv")
    nl = next(x for x in p if x["ISO3"] == "NLD")
    top = p[0]
    us = [x for x in lees("t124_us_solar_cost.csv") if x["LCOE USD per MWh"]]
    a, b = us[0], us[-1]
    laag = min(us, key=lambda x: float(x["LCOE USD per MWh"]))
    daling = (float(b["LCOE USD per MWh"]) / float(a["LCOE USD per MWh"]) - 1) * 100
    stijging = (float(b["LCOE USD per MWh"]) / float(laag["LCOE USD per MWh"]) - 1) * 100
    return [
        kpi("W11", 1, "Dutch solar yield", float(nl["Yield kWh per kWp per year"]), f"{int(nl['Yield kWh per kWp per year']):,} kWh/kWp".replace(",", " "),
            f"rank {nl['Rank']} of {len(p)}", "Solargis · per year", "bad"),
        kpi("W11", 2, "Best country", float(top["Yield kWh per kWp per year"]), f"{int(top['Yield kWh per kWp per year']):,} kWh/kWp".replace(",", " "),
            f"{top['Country']}: {float(top['Yield kWh per kWp per year']) / float(nl['Yield kWh per kWp per year']):.1f}x the Netherlands", "Solargis · per year", "neutral"),
        kpi("W11", 3, "US solar LCOE", float(b["LCOE USD per MWh"]), f"{float(b['LCOE USD per MWh']):.0f} USD/MWh",
            f"{daling:.0f}% since {a['Year']}", f"{b['Year']} · LBNL without tax credits", "good"),
        kpi("W11", 4, "Since the low", stijging, f"+{stijging:.0f}%",
            f"from {float(laag['LCOE USD per MWh']):.0f} USD/MWh in {laag['Year']}", f"{laag['Year']} to {b['Year']} · LBNL", "bad"),
    ]


def pijplijn():
    r = lees("t126_gem_pipeline.csv")
    gw = lambda rs: sum(float(x["Capacity GW"]) for x in rs)
    pij = [x for x in r if x["Stage group"] == "Pipeline"]
    op = [x for x in r if x["Stage group"] == "Operating"]
    bouw = gw(x for x in r if x["Stage"] == "Construction")
    cn = gw(x for x in pij if x["Country"] == "China")
    nl_p, nl_o = gw(x for x in pij if x["Is NL"] == "Netherlands"), gw(x for x in op if x["Is NL"] == "Netherlands")
    return [
        kpi("W12", 1, "Global pipeline", gw(pij), f"{gw(pij):,.0f} GW".replace(",", " "), f"{gw(pij) / gw(op):.1f}x what operates today",
            "solar and wind · GEM", "good"),
        kpi("W12", 2, "Under construction", bouw, f"{bouw:,.0f} GW".replace(",", " "), f"{bouw / gw(pij) * 100:.0f}% of the pipeline",
            "solar and wind · GEM", "good"),
        kpi("W12", 3, "China share", cn / gw(pij) * 100, f"{cn / gw(pij) * 100:.0f}%", f"{cn:,.0f} GW in the pipeline".replace(",", " "),
            "solar and wind · GEM", "neutral"),
        kpi("W12", 4, "Netherlands", nl_p, f"{nl_p:.1f} GW", f"{nl_p / nl_o:.1f}x what operates ({nl_o:.1f} GW)",
            "solar and wind · GEM", "bad"),
    ]


def mediaan(v):
    v = sorted(v)
    return (v[len(v) // 2] + v[(len(v) - 1) // 2]) / 2


def beleid():
    r = lees("t129_rise_2023.csv")
    sc = lambda x: float(x["Renewables policy score 2023"])
    r.sort(key=lambda x: -sc(x))
    nl = next(x for x in r if x["Is NL"] == "Netherlands")
    pos = r.index(nl) + 1
    hi = mediaan([sc(x) for x in r if x["Income group"] == "High income"])
    lo = mediaan([sc(x) for x in r if x["Income group"] == "Low income"])
    zon = [x for x in r if x["Yield kWh per kWp per year"] and float(x["Yield kWh per kWp per year"]) >= 1700]
    zw = sum(1 for x in zon if x["Policy zone"] != "Advanced")
    return [
        kpi("W13", 1, "Netherlands", sc(nl), f"{sc(nl):.0f} of 100", f"rank {pos} of {len(r)}", "RISE renewables 2023", "good"),
        kpi("W13", 2, "Gap rich to poor", hi - lo, f"{hi - lo:.0f} points", f"high income {hi:.0f} · low income {lo:.0f}", "median RISE 2023", "bad"),
        kpi("W13", 3, "Sunniest countries", zw, f"{zw} of {len(zon)}", "below the advanced policy zone", "yield 1 700 kWh/kWp or more", "bad"),
        kpi("W13", 4, "Dutch progress", sc(nl) - float(nl["Renewables policy score 2010"]),
            f"+{sc(nl) - float(nl['Renewables policy score 2010']):.0f} points", f"from {float(nl['Renewables policy score 2010']):.0f} in 2010", "2010 to 2023", "good"),
    ]


def prognose():
    r = [x for x in lees("t73_forecast_model.csv")]
    nl = {x["Year"]: x for x in r if x["Zone"] == "NL"}
    j = max(nl)
    w = sum(1 for x in r if x["Model beats yesterday"] == "True")
    f = lees("t75_forecast_features.csv")
    top = max(f, key=lambda x: float(x["Absolute"]))
    return [
        kpi("W14", 1, "Forecast error NL", float(nl[j]["MAE model EUR/MWh"]), f"{float(nl[j]['MAE model EUR/MWh']):.1f} EUR/MWh",
            f"yesterday's price: {float(nl[j]['MAE yesterday EUR/MWh']):.1f}", f"{j} · mean absolute error", "good"),
        kpi("W14", 2, "Battery value captured", float(nl[j]["Battery model vs perfect"]) * 100, f"{float(nl[j]['Battery model vs perfect']) * 100:.0f}%",
            f"yesterday's price: {float(nl[j]['Battery yesterday vs perfect']) * 100:.0f}%", f"{j} · share of perfect foresight", "good"),
        kpi("W14", 3, "Zones won", w, f"{w} of {len(r)}", "zone-years where the model beats yesterday", "2023 to " + j, "good"),
        kpi("W14", 4, "Strongest signal", float(top["Absolute"]), top["Feature"], f"coefficient {float(top['Standardised coefficient']):.0f}", f"test year {top['Test year']}", "neutral"),
    ]


def scenario():
    """W15 (NGFS) vervallen op 2 december 2026; niet meer in main omdat t99 buiten GitHub blijft."""
    r = lees("t99_ngfs_regions.csv")
    v = lambda sc, reg, var, y: next(float(x["Value"]) for x in r if x["Scenario"] == sc and x["Region"] == reg and x["Variable"] == var and x["Year"] == y)
    oe = "OECD & EU (R5)"
    nz50, cp50 = v("Net Zero 2050", oe, "Electricity price", "2050"), v("Current Policies", oe, "Electricity price", "2050")
    nz25 = v("Net Zero 2050", oe, "Electricity price", "2025")
    g25, g50 = v("Net Zero 2050", oe, "Electricity generation", "2025"), v("Net Zero 2050", oe, "Electricity generation", "2050")
    regs = sorted({x["Region"] for x in r})
    groei = {g: v("Net Zero 2050", g, "Electricity generation", "2050") / v("Net Zero 2050", g, "Electricity generation", "2025") for g in regs}
    hg = max(groei, key=groei.get)
    return [
        kpi("W15", 1, "OECD price 2050", nz50, f"{nz50:.0f} USD/MWh", f"Net Zero 2050 · Current Policies {cp50:.0f}", "2010 dollars · NGFS", "neutral"),
        kpi("W15", 2, "Price change", (nz50 / nz25 - 1) * 100, f"{(nz50 / nz25 - 1) * 100:+.0f}%", "Net Zero 2050 · OECD and EU", "2025 to 2050", "neutral"),
        kpi("W15", 3, "OECD generation", g50 / g25, f"{g50 / g25:.1f}x", f"{g25:,.0f} to {g50:,.0f} TWh".replace(",", " "), "Net Zero 2050 · 2025 to 2050", "good"),
        kpi("W15", 4, "Fastest growth", groei[hg], f"{groei[hg]:.1f}x", hg.replace(" (R5)", ""), "Net Zero 2050 · 2025 to 2050", "good"),
    ]


def grondstof():
    p = lees("t100_commodity_prices.csv")
    laatste = max(x["Month"] for x in p)
    idx = {x["Commodity"]: float(x["Index (Jan 2019 = 100)"]) for x in p if x["Month"] == laatste}
    h = lees("t102_hydrogen_projects.csv")
    gw = lambda st: sum(float(x["Capacity MW electric"] or 0) for x in h if x["Status"] in st and x["Technology group"] == "Electrolysis") / 1000
    op, fid = gw({"Operational"}), gw({"FID/Construction"})
    plan = gw({"Feasibility study", "Concept"})
    j = {x["Category"]: float(x["Jobs million"]) for x in lees("t91_renewable_jobs.csv") if x["Dimension"] in ("Total", "Technology")}
    return [
        kpi("W16", 1, "Silver since 2019", idx["Silver"] - 100, f"{idx['Silver'] - 100:+.0f}%", f"copper {idx['Copper'] - 100:+.0f}% · aluminium {idx['Aluminum'] - 100:+.0f}%",
            f"Jan 2019 to {laatste[:7]} · World Bank", "bad"),
        kpi("W16", 2, "Electrolysis operating", op, f"{op:.1f} GW", f"{fid:.1f} GW in FID or construction", "IEA hydrogen projects", "neutral"),
        kpi("W16", 3, "Electrolysis on paper", plan, f"{plan:,.0f} GW".replace(",", " "), f"{plan / op:.0f}x what operates", "concept or feasibility · IEA", "bad"),
        kpi("W16", 4, "Solar jobs", j["Solar PV"], f"{j['Solar PV']:.1f} million", f"{j['Solar PV'] / j['All renewables'] * 100:.0f}% of {j['All renewables']:.1f} million renewable jobs",
            "2024 · IRENA and ILO", "good"),
    ]


def grens():
    j = lees("t128_crossborder_year.csv")
    net = {}
    for x in j:
        net[x["Year"]] = net.get(x["Year"], 0) + float(x["Net import TWh"])
    u = lees("t127_crossborder_hour.csv")
    prof = {}
    for x in u:
        prof[(x["Year"], int(x["Hour"]))] = prof.get((x["Year"], int(x["Hour"])), 0) + float(x["Net import GW"])
    y = "2025"
    piek = min(range(24), key=lambda h: prof[(y, h)])
    be_de = {x["Neighbour"]: -float(x["Net import TWh"]) for x in j if x["Year"] == y}
    groot = max(be_de, key=be_de.get)
    return [
        kpi("W17", 1, "Net export 2025", -net[y], f"{-net[y]:.1f} TWh", f"2019: net import {net['2019']:.1f} TWh", "physical flows · Energy-Charts", "neutral"),
        kpi("W17", 2, "Midday export", -prof[(y, piek)], f"{-prof[(y, piek)]:.1f} GW", f"average at {piek}:00 · 2019: {prof[('2019', piek)]:+.1f} GW", "2025 · all borders", "neutral"),
        kpi("W17", 3, "Largest buyer", be_de[groot], groot, f"{be_de[groot]:.1f} TWh net export", "2025", "neutral"),
        kpi("W17", 4, "Norway", -be_de["Norway"], f"{-be_de['Norway']:.1f} TWh", "still a net import", "2025 · hydro", "neutral"),
    ]


def batterij():
    b = lees("t130_battery_payback.csv")
    zones = {x["Zone"] for x in b}
    tel = {c: sum(1 for x in b if x["Cost case"] == c and x["Pays back"] == "True") for c in ("Europe 2025", "World 2026", "China 2025")}
    eu = [x for x in b if x["Cost case"] == "Europe 2025"]
    nl = {x["Cost case"]: x for x in b if x["Zone"] == "NL"}
    best = min((x for x in eu if x["Payback years"]), key=lambda x: float(x["Payback years"]))
    return [
        kpi("W18", 1, "Zones where it pays back", tel["Europe 2025"], f"{tel['Europe 2025']} of {len(zones)}", f"world cost: {tel['World 2026']} · China cost: {tel['China 2025']}", "European cost · 2025 prices", "good"),
        kpi("W18", 2, "Payback Netherlands", float(nl["Europe 2025"]["Payback years"]), f"{float(nl['Europe 2025']['Payback years']):.1f} years", f"world cost: {float(nl['World 2026']['Payback years']):.1f} years", "European cost · 2-hour battery", "neutral"),
        kpi("W18", 3, "Fastest payback", float(best["Payback years"]), best["Zone name"], f"{float(best['Payback years']):.1f} years", "European cost", "neutral"),
        kpi("W18", 4, "Revenue needed", float(eu[0]["Required revenue EUR per MW per year"]), f"{float(eu[0]['Required revenue EUR per MW per year']) / 1000:.1f}k EUR", "per MW per year", "European cost · 7% · 15 years", "neutral"),
    ]


def thuis():
    c = lees("t131_home_battery_case.csv")
    k = {(float(x["Battery kWh"]), x["Contract"], x["Price level"]): x for x in c}
    v5 = k[(5.0, "Fixed", "Mid")]
    return [
        kpi("W19", 1, "Saving 5 kWh battery", float(v5["Saving EUR per year"]), f"{float(v5['Saving EUR per year']):.0f} EUR a year", f"dynamic contract: {float(k[(5.0, 'Dynamic', 'Mid')]['Saving EUR per year']):.0f} EUR", "fixed contract · from 2027", "neutral"),
        kpi("W19", 2, "Payback 5 kWh battery", float(v5["Payback years"]), f"{float(v5['Payback years']):.0f} years", f"range {float(k[(5.0, 'Fixed', 'Low')]['Payback years']):.0f} to {float(k[(5.0, 'Fixed', 'High')]['Payback years']):.0f} years", "975 EUR per kWh installed", "bad"),
        kpi("W19", 3, "Extra from 10 kWh", float(k[(10.0, "Fixed", "Mid")]["Stored kWh per year"]) / float(v5["Stored kWh per year"]) * 100 - 100, f"+{float(k[(10.0, 'Fixed', 'Mid')]['Stored kWh per year']) / float(v5['Stored kWh per year']) * 100 - 100:.0f}% stored", "against 5 kWh", "standard household profile", "bad"),
        kpi("W19", 4, "Best case 2.5 kWh", float(k[(2.5, "Fixed", "Low")]["Payback years"]), f"{float(k[(2.5, 'Fixed', 'Low')]['Payback years']):.0f} years", "650 EUR per kWh · fixed contract", "smallest battery", "good"),
    ]


def koppeling():
    n = {(x["Code"], x["Scenario"], x["Year"]): float(x["MW"]) for x in lees("t134_import_capacity_mw.csv")}
    tot = {}
    for (c, s, y), mw in n.items():
        tot[(s, y)] = tot.get((s, y), 0) + mw
    ip = {(x["Country"], x["Year"], x["Scenario"]): x for x in lees("t133_import_potential.csv")}
    nlip = ip[("Netherlands", "2040", "Needs")]
    u = {(x["Year"], int(x["Hour"])): float(x["Net export % of demand"]) for x in lees("t135_nl_hour_2040.csv")}
    m30 = max(u[("2030", h)] for h in range(10, 16))
    m40 = max(u[("2040", h)] for h in range(10, 16))
    return [
        kpi("W20", 1, "Dutch import capacity", n[("NL", "Needs", "2040")] / 1000, f"{n[('NL', 'Needs', '2040')] / 1000:.1f} GW needed", f"2024: {n[('NL', '2024', '2024')] / 1000:.1f} GW · planned: {n[('NL', 'Projects', '2040')] / 1000:.1f} GW", "2040 · Ember / ENTSO-E", "neutral"),
        kpi("W20", 2, "Europe needs", tot[("Needs", "2040")] / tot[("2024", "2024")], f"{tot[('Needs', '2040')] / tot[('2024', '2024')]:.1f}x today", f"all planned projects: {tot[('Projects', '2040')] / tot[('2024', '2024')]:.1f}x", "cross-border capacity 2040", "bad"),
        kpi("W20", 3, "Dutch import potential", float(nlip["Import potential %"]), f"{float(nlip['Import potential %']):.0f}%", f"today's grid: {float(nlip['Import potential 2024 %']):.0f}%", "of peak demand · needs 2040", "neutral"),
        kpi("W20", 4, "Midday export 2030", m30, f"{m30:.0f}%", f"2040: {m40:.0f}% · 2024: {max(u[('2024', h)] for h in range(10, 16)):.0f}%", "of Dutch demand · best estimate", "neutral"),
    ]


def autos():
    l = {x["Area"]: x for x in lees("t137_ev_country.csv")}
    a = lambda g, k: float(l[g][k])
    s = "Battery electric share of new cars % (12 months)"
    return [
        kpi("W21", 1, "Electric share Netherlands", a("Netherlands", s), f"{a('Netherlands', s):.0f}%", f"EU: {a('EU', s):.0f}% · world: {a('World', s):.0f}%", "new cars · last 12 months", "good"),
        kpi("W21", 2, "Norway", a("Norway", s), f"{a('Norway', s):.0f}%", "almost every new car", "new cars · last 12 months", "good"),
        kpi("W21", 3, "Power for Dutch electric cars", a("Netherlands", "EV demand % of electricity demand 2025"), f"{a('Netherlands', 'EV demand % of electricity demand 2025'):.1f}% of demand", f"{a('Netherlands', 'EV fleet (vehicles)') / 1e6:.2f} million cars · Denmark: {a('Denmark', 'EV demand % of electricity demand 2025'):.1f}%", "fleet · Ember", "neutral"),
        kpi("W21", 4, "Oil not burned", a("World", "Value of oil displaced (USD million per year)") / 1000, f"{a('World', 'Value of oil displaced (USD million per year)') / 1000:.0f} bn USD", "a year · world fleet", "at 6-month Brent average", "good"),
    ]


def main():
    rijen = australie() + wereld() + kapitaal() + lcoe() + hedge() + winstpool() + wachtrij() + flex() + subsidie() + netkosten() + zon() + pijplijn() + beleid() + prognose() + grondstof() + grens() + batterij() + thuis() + koppeling() + autos()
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
