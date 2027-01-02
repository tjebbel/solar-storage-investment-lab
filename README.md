# Solar + Storage Investment Lab

**Should an investor add a battery to a Dutch solar park?** An open, tested analytics pipeline that links
real electricity-market data to investment return, risk and avoided emissions: the questions energy-transition
investors, banks and climate funds ask every day.

![tests](https://github.com/tjebbel/solar-storage-investment-lab/actions/workflows/ci.yml/badge.svg)

![Key results](reports/figures/hero.png)

## Findings from real market data (2019 to 15 November 2026)

*37 European bidding zones (Energy-Charts, Ember, ENTSO-E), CBS, EIA-860M and the Dutch grid capacity map. Every number
is reproduced by `bash run_analyse.sh` and checked in the control matrix (`tableau/data/t15_controles.csv`, 21 controls, 27 December 2026: 10 passed, 5 deviations explained, 6 open).*

* **Dutch solar is worth 38% less than the average hour.** Capture rate 0.62 in 2025 (rank 19 of 37 zones; EU median 0.62),
  down from 0.94 in 2019. Across Europe the capture rate falls about 1.1 points per percentage point of solar share.
* **That is good news for batteries.** 584 negative-price hours in the Netherlands in 2025 (EU median 265), battery revenue
  EUR 61k/MW (EU median EUR 53k). A battery that stacks day-ahead and reserve markets clears 8% up to EUR 586/kWh capex;
  day-ahead alone with grid charges only up to about EUR 100/kWh (market price EUR 280/kWh).
* **2026 price rise: three quarters is gas.** Decomposition per zone and month, 2019-2025 model.
* **Panels get 35% cheaper per doubling of world capacity** (95%: 21-46%). The rate holds without the crisis years and
  without the 2023-24 overcapacity.
* **The grid is the bottleneck.** 56% of Dutch postcodes have a shortage of offtake capacity; Dutch solar capacity grew
  only 4.8% in 2025 (CBS). In the US, utility-scale batteries reached 56 GW / 154 GWh (EIA-860M, September 2026).
* **Nuclear and solar each produced about 2,800 TWh worldwide in 2025.** Matching US nuclear output would take about
  427 GW of solar: one GW of nuclear is not one GW of solar.

**Deep dives across tables (23 November 2026, `docs/deep_dives.md`, `python -m eti.verdieping`):**

* **A PPA protects against the future, not the past.** The solar PPA price beat the 2025 market in 3 of 19 countries, but is
  above the 2030 stress-test revenue in 13 of 22 (17 of the prices are KYOS estimates; 2030 is not a forecast).
* **Batteries hedge solar.** Between 2023 and 2025 the solar capture price fell and battery revenue rose in 28 of 37 zones;
  about 1.3 MW of battery offsets the loss of 1 MW of solar (median, 1,000 full-load hours, day-ahead only, no capex).
* **Negative-price hours do not predict battery revenue.** Daily spread explains 94% of it, negative hours 1%.
* **Forecast accuracy is not forecast value.** The price model earns more than yesterday's prices in all 148 zone-years
  (median EUR 4.8k per MW a year), but the gain is unrelated to how much the error fell (correlation -0.04).
* **Return and impact rarely coincide.** Of 19 fund building blocks, two are on the return-versus-CO2 frontier: solar in
  Italy and in Bulgaria.

**External validation** (`tableau/data/t52_validatie_extern.csv`, controls C19-C21): our German solar capture rates
(0.94 in 2022, 0.59 in 2024, 0.52 in 2025) match Modo Energy and Enervis within 0.01; Austria, Hungary and Romania 2024
fall in Enervis' 0.63-0.66 band. Our learning rate (35%) is above ITRPV's long-run 26% (1976-2025) because of the short
2017-2025 window and sales below cost in 2023-24. Grid-congestion queues match parliamentary figures for regional offtake
(8.1 vs 9.1 GW) and feed-in (4.1 vs 4.6 GW, after correcting a shifted column in the source file); TenneT and one
Spanish capture rate (Synertics 0.97 vs our 0.55) are open deviations.

<!-- post-app:start -->
## One dashboard a day

One dashboard a day, from 2 December 2026: what it shows, how I measured it and what it means for an investor. Newest first.

| Date | Post | Dashboard |
|---|---|---|
| 2027-01-02 | [Announced is not built](posts/2027-01-02-project-pipeline.md) | [W12 Project pipeline](https://public.tableau.com/app/profile/tjebbe.lodeizen/viz/Solarandstorageintheworld/sbuild) |
| 2027-01-01 | [The world invests 2.2 dollars in clean energy for every fossil dollar](posts/2027-01-01-world-investment.md) | [W2 World investment](https://public.tableau.com/app/profile/tjebbe.lodeizen/viz/Solarandstorageintheworld/investment) |
| 2026-12-31 | [Winter evenings are the hardest hours to clean](posts/2026-12-31-hourly-carbon-free.md) | [20 Hourly carbon-free](https://public.tableau.com/app/profile/tjebbe.lodeizen/viz/SolarandstorageinEurope/carbonfree) |
| 2026-12-30 | [One MWh of German solar avoids 0.15 or 0.56 tonnes of CO2](posts/2026-12-30-marginal-emissions.md) | [25 Marginal emissions](https://public.tableau.com/app/profile/tjebbe.lodeizen/viz/SolarandstorageinEurope/marginal) |
| 2026-12-29 | [A euro in Indian solar avoids six times the CO2 of a euro in Dutch solar](posts/2026-12-29-impact-investor.md) | [14 Impact investor](https://public.tableau.com/app/profile/tjebbe.lodeizen/viz/SolarandstorageinEurope/impact) |
| 2026-12-28 | [Where money is cheap, solar is cheap](posts/2026-12-28-cost-of-capital.md) | [W3 Cost of capital](https://public.tableau.com/app/profile/tjebbe.lodeizen/viz/Solarandstorageintheworld/costcapital) |
| 2026-12-27 | [Capital, not sunshine, decides where solar is cheap](posts/2026-12-27-global-south.md) | [15 Global South](https://public.tableau.com/app/profile/tjebbe.lodeizen/viz/SolarandstorageinEurope/GlobalSouth) |
| 2026-12-26 | [Dutch panels need storage more than most](posts/2026-12-26-solar-potential.md) | [W11 Solar potential](https://public.tableau.com/app/profile/tjebbe.lodeizen/viz/Solarandstorageintheworld/zsolar) |
| 2026-12-25 | [Solar catches up with nuclear](posts/2026-12-25-nuclear.md) | [3 Nuclear](https://public.tableau.com/app/profile/tjebbe.lodeizen/viz/SolarandstorageinEurope/Nuclear) |
| 2026-12-24 | [503,000 Dutch households live in energy poverty](posts/2026-12-24-energy-poverty.md) | [23 Energy poverty](https://public.tableau.com/app/profile/tjebbe.lodeizen/viz/SolarandstorageinEurope/epoverty) |
| 2026-12-23 | [From 1 January, Dutch solar pays most when it is used at home](posts/2026-12-23-after-net-metering.md) | [36 After net metering](https://public.tableau.com/app/profile/tjebbe.lodeizen/viz/SolarandstorageinEurope/netmetering) |
| 2026-12-22 | [A PPA is a bet on 2030](posts/2026-12-22-ppa-or-merchant.md) | [17 PPA or merchant](https://public.tableau.com/app/profile/tjebbe.lodeizen/viz/SolarandstorageinEurope/PPA) |
| 2026-12-21 | [Each point of solar share lowers solar's capture rate by 0.02](posts/2026-12-21-hirth-replication.md) | [19 Hirth replication](https://public.tableau.com/app/profile/tjebbe.lodeizen/viz/SolarandstorageinEurope/hirthcurve) |
| 2026-12-20 | [Meeting the 2030 targets would cost solar a median 22 EUR/MWh](posts/2026-12-20-revenue-at-risk-2030.md) | [26 Revenue at risk 2030](https://public.tableau.com/app/profile/tjebbe.lodeizen/viz/SolarandstorageinEurope/lcoe) |
| 2026-12-19 | [Whether solar pays depends on the cost you assume](posts/2026-12-19-solar-cost-per-country.md) | [W4 Solar cost per country](https://public.tableau.com/app/profile/tjebbe.lodeizen/viz/Solarandstorageintheworld/wlcoe) |
| 2026-12-18 | [35% cheaper with every doubling](posts/2026-12-18-experience-curve.md) | [4 Experience curve](https://public.tableau.com/app/profile/tjebbe.lodeizen/viz/SolarandstorageinEurope/Experiencecurve) |
| 2026-12-17 | [The profit in solar has moved to inverters and storage](posts/2026-12-17-profit-pool.md) | [W6 Profit pool](https://public.tableau.com/app/profile/tjebbe.lodeizen/viz/Solarandstorageintheworld/profitpool) |
| 2026-12-16 | [China sets the price of a solar panel, and it is rising again](posts/2026-12-16-china.md) | [11 China](https://public.tableau.com/app/profile/tjebbe.lodeizen/viz/SolarandstorageinEurope/China) |
| 2026-12-15 | [The US builds solar and storage together](posts/2026-12-15-united-states.md) | [10 United States](https://public.tableau.com/app/profile/tjebbe.lodeizen/viz/SolarandstorageinEurope/usa) |
| 2026-12-14 | [Batteries took over Australia's evening peak](posts/2026-12-14-australia.md) | [W1 Australia](https://public.tableau.com/app/profile/tjebbe.lodeizen/viz/Solarandstorageintheworld/australia) |
| 2026-12-13 | [Europe's future is in California and South Australia](posts/2026-12-13-world-duck-curve.md) | [28 World duck curve](https://public.tableau.com/app/profile/tjebbe.lodeizen/viz/SolarandstorageinEurope/world) |
| 2026-12-12 | [A simple model beats yesterday's price](posts/2026-12-12-forecast.md) | [W14 Forecast](https://public.tableau.com/app/profile/tjebbe.lodeizen/viz/Solarandstorageintheworld/forecast) |
| 2026-12-11 | [Without perfect foresight, a battery earns about 80% of its ceiling](posts/2026-12-11-battery-without-perfect-foresight.md) | [29 Battery without perfect foresight](https://public.tableau.com/app/profile/tjebbe.lodeizen/viz/SolarandstorageinEurope/battery) |
| 2026-12-10 | [Solar and storage hedge each other](posts/2026-12-10-solar-loses-batteries-gain.md) | [W5 Solar loses, batteries gain](https://public.tableau.com/app/profile/tjebbe.lodeizen/viz/Solarandstorageintheworld/solarbatt) |
| 2026-12-09 | [No battery saturation yet](posts/2026-12-09-storage-saturation.md) | [18 Storage saturation](https://public.tableau.com/app/profile/tjebbe.lodeizen/viz/SolarandstorageinEurope/batterystorage) |
| 2026-12-08 | [A grid connection is now the scarcest asset](posts/2026-12-08-grid-queues.md) | [W7 Grid queues](https://public.tableau.com/app/profile/tjebbe.lodeizen/viz/Solarandstorageintheworld/gridq) |
| 2026-12-07 | [Dutch solar growth slowed from 13% to 5%](posts/2026-12-07-netherlands.md) | [8 Netherlands](https://public.tableau.com/app/profile/tjebbe.lodeizen/viz/SolarandstorageinEurope/NL) |
| 2026-12-06 | [The grid now costs Dutch households 11.3 cents per kWh](posts/2026-12-06-grid-costs.md) | [W10 Grid costs](https://public.tableau.com/app/profile/tjebbe.lodeizen/viz/Solarandstorageintheworld/grid) |
| 2026-12-05 | [The duck gets deeper](posts/2026-12-05-duck-curve.md) | [16 Duck curve](https://public.tableau.com/app/profile/tjebbe.lodeizen/viz/SolarandstorageinEurope/duckcurve) |
| 2026-12-04 | [Solar earns 61 cents on the euro](posts/2026-12-04-first-findings.md) | [1 First findings](https://public.tableau.com/app/profile/tjebbe.lodeizen/viz/SolarandstorageinEurope/Firstfindings) |
| 2026-12-03 | [Where the Dutch midday surplus goes](posts/2026-12-03-cross-border-flows.md) | [W17 Cross-border flows](https://public.tableau.com/app/profile/tjebbe.lodeizen/viz/Solarandstorageintheworld/cross) |
| 2026-12-02 | [What 40 dashboards taught me about solar and storage](posts/2026-12-02-overview.md) | [Overview: 40 dashboards](https://public.tableau.com/app/profile/tjebbe.lodeizen) |
<!-- post-app:end -->

## All dashboards

The full list, with the question each dashboard answers and its status, is in [`docs/dashboards.md`](docs/dashboards.md).

## Key findings from the investment model

*Synthetic price year (runs offline); project assumptions from the Dutch PBL SCE 2025 advice for ground-mounted PV
(740 full-load hours, EUR 449/kWp). Rerun with live Dutch data via `make run-live YEAR=2025`. Every figure is in
`reports/numbers.json` (`python -m eti.numbers`).*

* **Cannibalisation is real.** Solar earns 79% of the average power price; every extra GWh of
  national solar lowers the price by about EUR 8/MWh.
* **Dutch merchant solar no longer clears 8%.** IRR 7.2% before and 5.5% after tax; LCOE EUR 76/MWh
  equals the capture price (EUR 77/MWh). Break-even capture rate for 8%: 0.83 (now 0.79).
  At 950 full-load hours: 11.5% / 8.9% after tax.
* **Arbitrage alone does not pay for a battery.** Perfect foresight earns EUR 473k a year; planning on
  yesterday's prices EUR 150k. Grid tariffs of EUR 10/MWh remove 31% of the margin.
* **Impact claims depend on method and place.** An hourly emission factor gives 25% less avoided CO2 than a
  yearly average; a euro in Indian solar avoids about 6x more CO2 than in the Netherlands (2030).

## Tableau dashboard: first findings

[![Solar and storage in Europe: first findings](docs/img/tableau_eerste_bevindingen.png)](https://public.tableau.com/app/profile/tjebbe.lodeizen/viz/SolarandstorageinEurope/Firstfindings)

**[Open the interactive dashboard on Tableau Public](https://public.tableau.com/app/profile/tjebbe.lodeizen/viz/SolarandstorageinEurope/Firstfindings)** · [Dutch version](https://public.tableau.com/app/profile/tjebbe.lodeizen/viz/ZonenopslaginEuropa/Eerstebevindingen). From dashboard 2 on, dashboards are published in English only.
It shows the solar capture rate across 37 European bidding zones (2019-2026), how zones shift from
flat prices towards battery markets and solar saturation, the 2026 price shock split into gas, wind,
solar and unexplained, and the highest battery capex that still reaches an 8% return.
Workbooks: `tableau/Solar and storage in Europe.twbx` (English) and `tableau/Zon en opslag in Europa.twbx` (Dutch). Data: `tableau/data/` (built with `python -m eti.tableau_export`).
Build guide: `tableau/BOUWGIDS_TABLEAU.md`.

## Power BI

`python -m eti.powerbi` exports a star schema to `powerbi/data/`; `powerbi/measures.dax` holds the DAX measures and
`powerbi/BOUWGIDS.md` the step-by-step build in Microsoft Fabric (works on macOS in the browser).

## Gallery

| | |
|---|---|
| ![](reports/figures/capture_rate.png) | ![](reports/figures/price_heatmap.png) |
| ![](reports/figures/duck_curve.png) | ![](reports/figures/cannibalisation.png) |
| ![](reports/figures/irr_distribution.png) | ![](reports/figures/tornado.png) |
| ![](reports/figures/battery_day.png) | ![](reports/figures/co2_methods.png) |

## Run it

```bash
git clone https://github.com/tjebbel/solar-storage-investment-lab.git
cd solar-storage-investment-lab
python3 -m venv .venv && source .venv/bin/activate
make setup             # matplotlib, pandas, numpy
make test              # 250+ tests: unit, live-connector fixtures, exercises, end-to-end, analysis packs
make run               # synthetic year, offline → reports/ and reports/figures/
make run-live YEAR=2025   # real Dutch prices and generation from the Energy-Charts API
```

## Analysis packs

Six packs run on the tables in `powerbi/data` and write their own tables, charts and reports (reports are in Dutch):

```bash
pip install -r requirements-analyse.txt
bash run_analyse.sh                     # everything in order, about three minutes
```

| Pack | Code | Output |
|---|---|---|
| Data analysis | `eti.da` | `powerbi/data/*_DA.csv`, `reports/analyse/01_data_analyse_DA.md` |
| Statistics and forecast | `eti.sa`, `eti.prognose` | `powerbi/data/*_SA.csv`, `reports/analyse/02_statistische_analyse_SA.md` |
| Visualisation | `eti.vis`, `eti.rapport_grafieken`, `eti.verken_app` | `reports/analyse/fig/`, `reports/analyse/periodiek/`, `reports/analyse/03_visualisatie.md` |
| Reporting | `eti.woordenboek`, `eti.rapport_auto` | `reports/analyse/04_rapportage.md`, data dictionary and JSON schema |
| SQL | `sql/*.sql`, `eti.sql_run` | `reports/analyse/05_sql.md` |
| Python | `eti.analyse_script`, `eti.ml_pijplijn`, `eti.kwaliteit`, `notebooks/` | `reports/analyse/06_python.md`, `resultaten/` |
| Follow-up: data repairs, battery saturation per GW, gas price, stacking, Power BI test files | `eti.zonprofiel`, `eti.vs_dag`, `eti.verzadiging_gw`, `eti.gas`, `eti.stapel`, `eti.powerbi_toets` | `powerbi/data/*_VZ.csv`, `*_GAS.csv`, `*_ST.csv`, `reports/analyse/07_vervolg.md` |

Tests for these packs skip automatically when scipy, scikit-learn or seaborn is not installed.

## Live data

`eti/live.py` downloads day-ahead prices for the Dutch bidding zone and public net generation per technology
from the [Energy-Charts API](https://api.energy-charts.info/) (Fraunhofer ISE, no key needed), month by month,
caches the raw JSON in `data/raw/` (git-ignored), averages 15-minute values to hours, and maps production types
to technologies. Raw market data is not redistributed; only aggregates and charts are published, with attribution:
*Data: Energy-Charts.info (Fraunhofer ISE); prices from the day-ahead market (EPEX SPOT).* The ENTSO-E parser
(`eti.data.parse_entsoe_xml`) is included for users with an ENTSO-E token.

## How it works

```
Energy-Charts API / ENTSO-E XML / synthetic → SQLite star schema → market analytics → investment model → impact → reports + figures
```

| Module | What it does |
|---|---|
| `eti/live.py` | Live connectors, hourly aggregation, technology mapping |
| `eti/data.py` | Synthetic year; ENTSO-E XML parser; emission factors |
| `eti/warehouse.py` | Star schema, idempotent upserts, analysis view |
| `eti/market.py` | Capture rate, negative hours, cannibalisation regression |
| `eti/battery.py` | Daily arbitrage upper bound in O(n) |
| `eti/finance.py` | NPV, IRR, LCOE, sculpted debt, Monte Carlo, required revenue uplift |
| `eti/esg.py` | Avoided emissions (hourly vs average), battery shifting |
| `eti/figures.py` | Nine publication-quality charts |
| `eti/scenarios.py`, `eti/lenses.py` | Break-evens, curtailment, leverage, PPA price, climate scenarios, carbon pass-through, fund J-curve, consistent worlds |
| `eti/regions.py` | Five regions 2025-2050 with verified inputs (IRENA, LBNL, Ember, REE, PBL), tax, blended finance, FX |
| `eti/numbers.py`, `eti/powerbi.py` | Single source of truth for all reports; Power BI export |

## Learn from it

* [`docs/concepts.md`](docs/concepts.md): every concept explained from first principles.
* [`docs/exercises.md`](docs/exercises.md): 30 exercises; tested solutions in `exercises/solutions.py`.
* [`docs/methodology.md`](docs/methodology.md): method and limitations · [`docs/powerbi.md`](docs/powerbi.md): Power BI / Fabric.
* [`docs/backlog.csv`](docs/backlog.csv): the Jira-importable backlog used to build the project.
* [`docs/LINKEDIN_AUTOMATION.md`](docs/LINKEDIN_AUTOMATION.md): set up weekday posting from the existing draft plan.

## About

Built by Tjebbe Lodeizen, finance professional in energy (Vattenfall, Groendus) and capital markets (Euronext).
[LinkedIn](https://www.linkedin.com/in/tjebbe-lodeizen-33194125)
