"""Vier nieuwe dashboards voor de tweede werkmap (W18-W21), alleen Engels: t130-t136.

W18 Battery payback       t130  terugverdientijd van een 2-uursbatterij per Europese zone, drie kostenniveaus (BNEF)
W19 Home battery          t131, t132  thuisbatterij na het einde van salderen, uur voor uur met NEDU-profiel en prijzen 2025
W20 Interconnection 2040  t133, t134  importcapaciteit per land en het Nederlandse uurprofiel (Ember, op basis van ENTSO-E)
W21 Electric cars         t135, t136  aandeel elektrische auto's in de verkoop en stroomvraag van het wagenpark (Ember)

Draaien vanuit de repo-root:  PYTHONPATH=src python3 -m eti.wereld_extra
"""
import os
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(os.environ.get("ETI_ROOT", Path(__file__).resolve().parents[2]))
D = ROOT / "tableau" / "data_en"
UIT = [ROOT / "tableau" / "data", ROOT / "tableau" / "data_en"]
EMBER, GLOBAL, EXTERN = ROOT / "data" / "ember", ROOT / "data" / "ember_global", ROOT / "data" / "extern"

# ---------- W18: aannames batterij ----------
USD_PER_EUR = 1.13          # gemiddelde koers 2025 (ECB, afgerond)
KOSTEN = {"China 2025": 73, "World 2026": 109, "Europe 2025": 177}   # BNEF turnkey systeemprijs, USD per kWh
UREN, WACC, LEVEN, OM = 2, 0.07, 15, 0.02                             # opslaguren, reële WACC, jaren, vaste O&M als deel van capex


def schrijf(naam, d):
    d = d.copy()
    for k in d.columns:
        if d[k].dtype == object:
            assert not d[k].astype(str).str.contains(",").any(), (naam, k)
    for u in UIT:
        d.to_csv(u / f"{naam}.csv", index=False, float_format="%.6g")
    print(f"{naam}: {len(d)} rijen")


def crf(r, n):
    return r * (1 + r) ** n / ((1 + r) ** n - 1)


def batterij():
    a = pd.read_csv(D / "t55_battery_arbitrage.csv")
    a = a[a.Year == 2025]
    f = pd.read_csv(D / "t80_forecast_value.csv")
    f = f[f.Year == f.Year.max()].set_index("Zone")["Battery yesterday vs perfect"]
    a["Forecast factor"] = a.Zone.map(f).fillna(f.median()).round(3)
    a["Factor source"] = np.where(a.Zone.isin(f.index), "zone", "median of zones")
    rijen = []
    for case, usd in KOSTEN.items():
        capex = usd / USD_PER_EUR * 1000 * UREN            # EUR per MW
        jaar = capex * crf(WACC, LEVEN) + capex * OM
        for _, r in a.iterrows():
            real = r["Revenue per MW"] * r["Forecast factor"]
            netto = real - capex * OM
            rijen.append({"Zone": r.Zone, "Zone name": r["Zone name"], "Cost case": case, "Cost USD per kWh": usd,
                          "Capex EUR per MW": round(capex), "Required revenue EUR per MW per year": round(jaar),
                          "Revenue perfect foresight EUR per MW": round(r["Revenue per MW"]),
                          "Forecast factor": r["Forecast factor"], "Factor source": r["Factor source"],
                          "Revenue realistic EUR per MW": round(real),
                          "Coverage": round(real / jaar, 3), "Pays back": real >= jaar,
                          "Payback years": round(capex / netto, 1) if netto > 0 else None,
                          "Is NL": r.Zone == "NL"})
    return pd.DataFrame(rijen)


# ---------- W19: thuisbatterij ----------
AFNAME, TERUG = 2500, 2500       # kWh per jaar van het net en naar het net, huishouden met panelen (orde Milieu Centraal)
EB, OPSLAG, BTW = 0.1065, 0.02, 1.21   # energiebelasting 2027 incl. btw (EUR/kWh), leveranciersopslag (EUR/kWh), btw
TERUG_VAST = 0.03                # netto terugleververgoeding vast contract (EUR/kWh, mediaan t90 nov 2026 ~3 ct)
RTE, PRIJS_KWH = 0.90, {"Low": 650, "Mid": 975, "High": 1300}   # rendement, aanschaf per kWh incl. installatie (Selectra)
FORMATEN = (2.5, 5, 10)


def _profiel():
    p = pd.read_csv(EXTERN / "nedu_profielen_2026_uur.csv")
    t = pd.to_datetime(p["Hour start CET"])
    p["k"] = t.dt.strftime("%m-%d %H")
    p["Month"] = t.dt.month
    u = pd.read_csv(ROOT / "data" / "cache" / "uur_NL_2025.csv.gz", index_col=0)
    u["k"] = pd.to_datetime(u.index.str[:19]).strftime("%m-%d %H")
    spot = u.groupby("k").Price.mean() / 1000
    p["spot"] = p.k.map(spot).ffill()
    return p


def _simuleer(af, op, kap):
    vermogen = min(kap / 2, 5)
    soc, w = 0.0, np.sqrt(RTE)
    laad, ont = np.zeros(len(af)), np.zeros(len(af))
    for i in range(len(af)):
        c = min(op[i], vermogen, (kap - soc) / w); soc += c * w; laad[i] = c
        x = min(af[i], vermogen, soc * w); soc -= x / w; ont[i] = x
    return laad, ont


def thuisbatterij():
    p = _profiel()
    af, op, s = p.E1A_AMI_A.to_numpy() * AFNAME, p.E1A_AMI_I.to_numpy() * TERUG, p.spot.to_numpy()
    detail = (s + OPSLAG) * BTW + EB              # afnameprijs dynamisch contract per uur
    vast = (af * detail).sum() / af.sum()         # vast tarief: met het profiel gewogen gemiddelde
    case, maand = [], []
    for kap in FORMATEN:
        laad, ont = _simuleer(af, op, kap)
        besp = {"Fixed": ont.sum() * vast - laad.sum() * TERUG_VAST,
                "Dynamic": (ont * detail).sum() - (laad * (s - OPSLAG)).sum()}
        for contract, b in besp.items():
            for niveau, eur in PRIJS_KWH.items():
                case.append({"Battery kWh": kap, "Contract": contract, "Price level": niveau, "Price EUR per kWh": eur,
                             "Investment EUR": kap * eur, "Stored kWh per year": round(laad.sum()),
                             "Used kWh per year": round(ont.sum()), "Cycles per year": round(laad.sum() / kap),
                             "Saving EUR per year": round(b), "Payback years": round(kap * eur / b, 1)})
        m = pd.DataFrame({"Month": p.Month, "laad": laad, "ont": ont, "af": af, "op": op}).groupby("Month").sum()
        for mnd, r in m.iterrows():
            maand.append({"Month": mnd, "Battery kWh": kap, "Feed-in without battery kWh": round(r.op, 1),
                          "Feed-in with battery kWh": round(r.op - r.laad, 1), "Offtake without battery kWh": round(r.af, 1),
                          "Offtake with battery kWh": round(r.af - r.ont, 1), "Stored kWh": round(r.laad, 1)})
    return pd.DataFrame(case), pd.DataFrame(maand), vast


# ---------- W20: interconnectie ----------
EUROPA30 = {"Austria", "Belgium", "Bulgaria", "Croatia", "Cyprus", "Czechia", "Denmark", "Estonia", "Finland", "France", "Germany",
            "Greece", "Hungary", "Ireland", "Italy", "Latvia", "Lithuania", "Luxembourg", "Malta", "Netherlands", "Poland", "Portugal",
            "Romania", "Slovakia", "Slovenia", "Spain", "Sweden", "United Kingdom", "Norway", "Switzerland"}   # EU27 plus UK, NO, CH

def interconnectie():
    rijen = []
    for jaar in (2030, 2040):
        ip = pd.read_csv(EMBER / f"imp_pot_chart_{jaar}.csv")
        for _, r in ip.iterrows():
            for scen in ("Reference", "Projects", "Needs"):
                if pd.notna(r[scen]):
                    rijen.append({"Country": r.Country, "Year": jaar, "Scenario": scen, "Import potential %": r[scen],
                                  "Import potential 2024 %": r["2024"], "Europe 30": r.Country in EUROPA30,
                                  "Is NL": r.Country == "Netherlands"})
    ip = pd.DataFrame(rijen).dropna(subset=["Import potential 2024 %"])
    # importcapaciteit per land in MW, uit de NTC per grens (richting naar het land)
    ntc = []
    for scen, f in (("2024", "REF_NTC.csv"), ("Reference", "REF_NTC.csv"), ("Projects", "PROJ_NTC.csv"), ("Needs", "NEEDS_NTC.csv")):
        n = pd.read_csv(EMBER / f)
        n = n[n.Year == 2024] if scen == "2024" else n[n.Year > 2024]
        imp = pd.concat([n[["To", "Year", "NTC_F"]].rename(columns={"To": "Code", "NTC_F": "MW"}),
                         n[["From", "Year", "NTC_B"]].rename(columns={"From": "Code", "NTC_B": "MW"})])
        g = imp.groupby(["Code", "Year"]).MW.sum().reset_index()
        g["Scenario"] = scen
        ntc.append(g)
    ntc = pd.concat(ntc)
    uur = []
    for jaar in (2030, 2040):
        h = pd.read_csv(EMBER / f"country_hourly_chart_{jaar}.csv")
        h = h[h.Country == "Netherlands"]
        if jaar == 2030:
            for _, r in h.iterrows():
                uur.append({"Year": "2024", "Hour": int(r.Hour) - 1, "Wind and solar share %": r["RES-E 2024"], "Net export % of demand": r["NET-P 2024"]})
        for _, r in h.iterrows():
            uur.append({"Year": str(jaar), "Hour": int(r.Hour) - 1, "Wind and solar share %": r["RES-E"], "Net export % of demand": r["NET-P"]})
    return ip, ntc, pd.DataFrame(uur)


# ---------- W21: elektrische auto's ----------
GEBIEDEN = ["World", "China", "EU", "Netherlands", "Norway", "Germany"]


def autos():
    s = pd.read_csv(GLOBAL / "monthly_ev_sales.csv", low_memory=False)
    b = s[(s.Drivetrain == "Battery electric") & (s["Data frequency"] == "Monthly")]
    k = "Rolling 12-month share of registrations (%)"
    t = b[b.Area.isin(GEBIEDEN) & (b.Date >= "2019-12-01")][["Area", "Date", k]].dropna()
    t = t.rename(columns={"Area": "Area", k: "Battery electric share of new cars % (12 months)"})
    t["Area"] = t.Area.replace({"United States of America": "United States"})
    t["Is NL"] = t.Area == "Netherlands"
    laatste = b[b.Date == b.groupby("Area").Date.transform("max")][["Area", "Area type", "Date", k]]
    f = pd.read_csv(GLOBAL / "monthly_ev_fleet_impact.csv")
    g = pd.read_csv(GLOBAL / "release_generation_yearly_global.csv", low_memory=False)
    g = g[(g["Electricity source"] == "Demand") & (g.Year == 2025)][["Area", "Generation (TWh)"]].rename(columns={"Generation (TWh)": "Demand 2025 TWh"})
    l = laatste.merge(f[["Area", "EV fleet (vehicles)", "EV fleet electricity demand (GWh per year)", "Value of oil displaced (USD million per year)"]], on="Area", how="left")
    l = l.merge(g, on="Area", how="left")
    l["EV demand % of electricity demand 2025"] = (l["EV fleet electricity demand (GWh per year)"] / 10 / l["Demand 2025 TWh"]).round(2)
    l = l.rename(columns={k: "Battery electric share of new cars % (12 months)", "Date": "Latest month"})
    l["Area"] = l.Area.replace({"United States of America": "United States"})
    l["Is NL"] = l.Area == "Netherlands"
    return t, l


def main():
    schrijf("t130_battery_payback", batterij())
    c, m, vast = thuisbatterij()
    print("vast tarief EUR/kWh", round(vast, 4))
    schrijf("t131_home_battery_case", c)
    schrijf("t132_home_battery_month", m)
    ip, ntc, uur = interconnectie()
    schrijf("t133_import_potential", ip)
    schrijf("t134_import_capacity_mw", ntc)
    schrijf("t135_nl_hour_2040", uur)
    t, l = autos()
    schrijf("t136_ev_share", t)
    schrijf("t137_ev_country", l)


if __name__ == "__main__":
    main()
