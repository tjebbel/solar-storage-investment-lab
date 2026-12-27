# Bouwgids W18 tot en met W21 (werkmap "Solar and storage in the world")

Vier nieuwe dashboards. Data: `tableau/data_en/t130` tot en met `t137`, KPI's in `t122_kpi_world.csv` (Dashboard = W18 ... W21).
Maak de KPI-rij zoals bij W1-W17: `t122` met filter op Dashboard, Order op Kolommen, Text als label.
Kleuren: Teal 1F9E89 (goed), Magenta C4457A (slecht), Oranje E39A2D (Nederland), Batterijblauw 4A5FC1, Lichtblauw 9AA5E0,
Warmgrijs A8A29E, Lichtgrijs D6D3D1, Middengrijs 78716C, Donkergrijs 44403C.

## W18 Battery payback (tab `bpay`) — t130_battery_payback

**Titel:** A grid battery pays back in 21 of 37 European zones
**Ondertitel:** 2-hour battery at European 2025 system prices and 2025 day-ahead prices · 32 zones at Chinese prices

1. Werkblad `bcover`. Filter `Cost case`: Enkele waarde (lijst), standaard Europe 2025, tonen. Rijen `Zone name`, Kolommen `AVG(Coverage)`.
   Rekenveld `Colour bpay`: `IF [Is NL] THEN "Netherlands" ELSEIF [Pays back] THEN "Pays back" ELSE "Does not pay back" END`
   op Kleur: Netherlands Oranje E39A2D, Pays back Teal 1F9E89, Does not pay back Magenta C4457A.
   Referentielijn Constante 1, label "break-even", Donkergrijs 44403C. Aflopend sorteren op Coverage.
   - Titel: Where a battery earns its cost
   - Ondertitel: Realistic 2025 revenue divided by the yearly cost · above 1 it pays back
2. Werkblad `byears`. Rijen `Zone name`, Kolommen `AVG(Payback years)`, Markering Cirkel. `Cost case` op Kleur:
   China 2025 Lichtblauw 9AA5E0, World 2026 Batterijblauw 4A5FC1, Europe 2025 Donkergrijs 44403C. NL-label via `Is NL` op Label (alleen True tonen).
   Sorteren op `Payback years`, gefilterd op Europe 2025 (Sorteren > Veld > Payback years > Gemiddelde). As vast 0 tot 20.
   - Titel: Cheaper hardware, shorter payback
   - Ondertitel: Payback in years at three system prices (BNEF) · beyond 15 years the battery wears out first
3. Methodetekst (klein, Middengrijs 78716C): "Revenue: day-ahead arbitrage 2025, one cycle a day, scaled down to what a trader without perfect foresight captures (W14). Cost: BNEF turnkey system price, 7% real WACC, 15 years, 2% fixed O&M. Not included: grid connection, grid fees, development and ancillary services."
4. Controle (Europe 2025): 21 van 37 zones Pays back; Netherlands 5.8 jaar; Hungary 4.3 jaar; Italy (North) 16.2 jaar.

## W19 Home battery (tab `hbatt`) — t131_home_battery_case, t132_home_battery_month

**Titel:** A home battery takes 11 to 22 years to pay back
**Ondertitel:** 5 kWh battery for a Dutch household with panels, after net metering ends in 2027

1. Werkblad `hpay` (t131). Filter `Contract` = Fixed (tonen). Kolommen `Battery kWh` (Discreet), Rijen `AVG(Payback years)`.
   `Price level` op Kleur en op Kolommen achter Battery kWh: Low Lichtblauw 9AA5E0, Mid Batterijblauw 4A5FC1, High Donkergrijs 44403C.
   Sorteren Price level: Low, Mid, High (Handmatig). Referentielijn Constante 15, label "15 years: typical battery life", Magenta C4457A, gestippeld.
   - Titel: Payback by battery size and price
   - Ondertitel: Years to earn back 650, 975 or 1,300 EUR per kWh installed
2. Werkblad `hmonth` (t132). Filter `Battery kWh` = 5. Kolommen `Month` (Discreet), Meetwaarden met `Feed-in without battery kWh` en `Feed-in with battery kWh`.
   Lijn. Kleur: without Warmgrijs A8A29E, with Batterijblauw 4A5FC1.
   - Titel: In winter the battery stays empty
   - Ondertitel: Monthly feed-in of the household with and without a 5 kWh battery
3. Werkblad `hsize` (t131). Filter Contract = Fixed en Price level = Mid. Kolommen `Battery kWh` (Discreet), Rijen `AVG(Stored kWh per year)`, Batterijblauw 4A5FC1, label aan.
   - Titel: A bigger battery stores hardly more
   - Ondertitel: kWh stored per year · in summer the evening use is already covered, in winter there is no surplus
4. Methodetekst: "Household: 2,500 kWh from and 2,500 kWh to the grid a year, NEDU standard profile E1A with panels 2026, hour by hour with Dutch day-ahead prices 2025. Fixed contract: 25.3 ct/kWh offtake, 3 ct/kWh net feed-in. Energy tax 2027: 10.65 ct/kWh. Round-trip efficiency 90%. A standard profile averages many homes, so a real home can store more on sunny days and less on cloudy ones."
5. Controle: 5 kWh Fixed Mid 16.8 jaar, besparing 290 EUR; 2.5 kWh Fixed Low 7.0 jaar; 10 kWh slaat 1,473 kWh op tegen 1,463 bij 5 kWh.

## W20 Interconnection 2040 (tab `icon`) — t133_import_potential, t135_nl_hour_2040

**Titel:** Europe needs almost three times its cross-border grid by 2040
**Ondertitel:** Ember, based on ENTSO-E's TYNDP 2024 · today's grid against the grid that minimises system costs

1. Werkblad `ipot` (t133). Filters: `Europe 30` = True, `Year` = 2040, `Scenario` = Needs, `Import potential %` maximaal 300 (Latvia en Luxembourg vallen af; noem dat in de ondertitel).
   Dumbbell zoals bij `dumbbelppa`: Kolommen Meetwaarden met `Import potential 2024 %` en `Import potential %`, Rijen `Country`.
   Markering Lijn met Namen van meetwaarden op Pad, lijn Lichtgrijs D6D3D1. Dubbele as met Cirkel: 2024 Warmgrijs A8A29E, Needs Donkergrijs 44403C,
   Nederland Oranje E39A2D (rekenveld `IF [Is NL] THEN "Netherlands" ELSE [Measure Names] END` op Kleur). Gesynchroniseerde as. Sorteren op Import potential %.
   - Titel: Most countries need more than twice their import capacity
   - Ondertitel: Import capacity as % of 2040 peak demand: today's grid (grey) and what is needed (dark) · Latvia and Luxembourg above 300%
2. Werkblad `inlhour` (t135). Kolommen `Hour` (Discreet), Rijen `AVG(Net export % of demand)`, Lijn, `Year` op Kleur:
   2024 Warmgrijs A8A29E, 2030 Oranje E39A2D, 2040 Donkergrijs 44403C. Referentielijn Constante 0, Lichtgrijs D6D3D1.
   - Titel: In 2030 the Netherlands exports almost a third of its midday power
   - Ondertitel: Net export as % of Dutch demand on an average day · positive = export · Ember best estimate
3. Methodetekst: "Import potential: sum of import capacity (NTC) as % of peak demand. Needs: the grid that minimises total system costs (ENTSO-E). Projects: all planned projects on time."
4. Controle: Netherlands 2024 21.8%, Needs 2040 55.6%; 22 van de 30 landen minstens verdubbeld; uur 13 in 2030: 31.9%.

## W21 Electric cars (tab `evs`) — t136_ev_share, t137_ev_country

**Titel:** Almost half of new Dutch cars are electric
**Ondertitel:** Battery electric share of new car registrations, rolling 12 months · Ember

1. Werkblad `evline` (t136). Kolommen `Date` (doorlopend, maand), Rijen `AVG(Battery electric share of new cars % (12 months))`, `Area` op Kleur:
   Netherlands Oranje E39A2D, Norway Teal 1F9E89, China Batterijblauw 4A5FC1, Germany Middengrijs 78716C, EU Warmgrijs A8A29E, World Donkergrijs 44403C.
   Label aan het eind van de lijn.
   - Titel: Norway is almost there, the Netherlands is halfway
   - Ondertitel: Battery electric share of new cars, % · EU series starts in 2023
2. Werkblad `evrank` (t137). Filter `Area type` = Country or economy, Top 20 op share. Rijen `Area`, Kolommen share, Lichtgrijs D6D3D1, Nederland Oranje E39A2D (`Is NL` op Kleur).
   - Titel: Ninth in the world
   - Ondertitel: Battery electric share of new cars, last 12 months, top 20 countries
3. Werkblad `evdemand` (t137). Filter Top 15 op `EV demand % of electricity demand 2025`. Rijen `Area`, Kolommen dat veld, kleur als evrank.
   - Titel: Electric cars use 2.7% of Dutch power
   - Ondertitel: Electricity demand of the electric car fleet as % of national demand 2025 · Denmark leads with 7.9%
4. Controle: NL 46.18%, Norway 97.92%, EU 22.13%, World 18.42%; NL zesde op stroomvraag.

## Niet gebouwd
- India midday (IEX): de data dekt één handelsdag (28 november 2026). Voor een dashboard zijn minstens een paar maanden nodig.
- Netcongestie per gebied, Amerikaanse batterijen per staat en het Europese EV-wagenpark: die data staat al in W7, dashboard 10 en W8.
