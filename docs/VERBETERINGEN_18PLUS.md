# Verbeteringen naar 18+ (stand 2 december 2026, 00:30)

Bron: laatste regel per dashboard in `ontwerp_beoordeling.md` plus de PNG-controle van 1 december 23:50.
Score = laatste gelogde score. Kleuren: teal 1F9E89, magenta C4457A, oranje E39A2D (Nederland),
batterijblauw 4A5FC1, lichtblauw 9AA5E0, warmgrijs A8A29E, lichtgrijs D6D3D1, middengrijs 78716C, donkergrijs 44403C.

## Regels voor alle dashboards (samen goed voor +1 bij de meeste)

1. Elke bladtitel heeft een subtitel met eenheid, periode en bron.
2. Geen tekstvak "What comes next" of "Next:" (nog op 8 NL, 16 duckcurve, 20 carbonfree, 25 marginal).
3. Geen veldnamen als astitel: geen `Avg.`, `Sum`, `sum`, `Waarde`, `Count of`, `Namen van meetwaarden`.
4. Nederland altijd oranje E39A2D in landvergelijkingen.
5. Geen opgeslagen selectie (blauw vlak) bij publiceren: klik in een lege plek voor je opslaat.
6. Getallen met eenheid en zonder spatie voor % (`29.5%`).

## Europa-werkmap

| # | Dashboard | Nu | Wat nog moet voor 18+ |
|---|---|---|---|
| 1 | First findings | 18 | Regiolegenda onder de trend vervangen door eindlabels per regio. |
| 2 | Signals NL | 17 | Parametertitel `LCOE COE (EUR/MWh)` → `Solar cost (EUR/MWh)`; parameter als compacte keuzelijst rechtsboven in plaats van een balk over de volle breedte; KPI-rij over de volle breedte zodat tegel 1 niet afbreekt. |
| 3 | Nuclear | 16 | KPI 4 onderregel en kolomkop `Count..` afgekapt (tegel breder of tekst korter); Sweden labelen; subtitels; bladen naast elkaar uitlijnen. |
| 4 | Experience curve | 16 | Variantengrafiek: centrale schatting teal, rest lichtgrijs; witruimte tussen rijen dicht; subtitels; tabelkolommen met eenheid. |
| 5 | Abatement cost curve | 17 | Subtitels per blad; astitel met eenheid (`EUR per tonne CO2`); onderrand naar twee regels. |
| 7 | Control matrix | 17 | `Assumptio..` en C18 afgekapt: kolom Result breder of tekst laten afbreken; lettergrootte Result gelijk aan de rest. |
| 8 | Netherlands | 16 | "What comes next" weg; onderrand punt 3 afgekapt; kop `Year` boven negatieve uren weg; wachtrij magenta C4457A in plaats van lichtroze; subtitels. |
| 9 | EU convergence | 17 | 37 zones samenvoegen tot landen met `TRIM(SPLIT([Zone name], "(", 1))` en Gemiddelde. |
| 10 | United States | 18 | As van de toevoegingen tot 2026 in plaats van 2027. |
| 11 | China | 18 | Label Document 136 afgekapt: annotatie naar links verplaatsen. |
| 14 | Impact investor | 17 | Biomassa lichtgrijs in plaats van bruin (lijkt op gas); wacc-blad in paletkleuren in plaats van standaard. |
| 15 | Global South | **leeg** | Alleen de zongrafiek verschijnt; bladen kapitaalkosten en meerkosten zijn leeg. Open beide bladen: rode velden (rood uitroepteken) vervangen, of de bron `Verbinding bewerken` naar `tableau/data_en`. Daarna weer 18. |
| 16 | Duck curve | **leeg** | Alleen de hoofdgrafiek verschijnt; `dipzone`, `diptime` en `negative` zijn leeg. Zelfde controle als 15; "What comes next" weg. Daarna 17-18. |
| 17 | PPA or merchant | 18 | Klaar. |
| 18 | Storage saturation | 18 | Label `Median (64k)` iets hoger zetten. |
| 19 | Hirth replication | 16 | Legendatitel afgekapt (weghalen); noot "2026 runs to mid-November"; tekstvak "How to read this" met opvulling 8 px; subtitels. |
| 20 | Hourly carbon-free | 16 | "What comes next" weg; titel `Hour below 50%` herschrijven tot een zin met getal; `11.07` naar één decimaal; subtitels. |
| 23 | Energy poverty | 17 | Astitel `Share of household` → `Households in energy poverty (%)`; staven magenta C4457A in plaats van paars. |
| 25 | Marginal emissions | 16 | "What comes next" weg; `zonerange` sorteren op fossil response in plaats van Italy; `zonerange` en `batteries` naast elkaar; subtitels. |
| 26 | Revenue at risk 2030 | 17 | Labels bij de vijf grootste verliezers in de scatter; legendatitels weg; subtitels. |
| 27 | Climate fund simulator | 17 | Legendatitel `Hurdle col...` weg. |
| 28 | World duck curve | 18 | Eerste zin kleursleutel (herhaalt subtitel) weg; labels Germany en Netherlands uit elkaar; waardelabels in `negatives`. |
| 29 | Battery without perfect foresight | 17 | Nederland oranje in het vloerblad; eindlabels in de lijnen in plaats van legenda. |
| 36 | After net metering | 18 | Astitel `Solar (fraction of year)` → `Share of yearly volume`. |

## Wereld-werkmap

| # | Dashboard | Nu | Wat nog moet voor 18+ |
|---|---|---|---|
| W1 | Australia | 17 | `29.5 %` → `29.5%`; koppen in zinsletters; wind lichtblauw 9AA5E0 en gas middengrijs 78716C zodat ze verschillen. |
| W2 | Investment | 17 | 2040 uit het scenariofilter zodat 2050 in beeld komt. |
| W3 | Cost of capital | 18 | KPI-toelichting 9 pt in plaats van kleiner. |
| W4 | Solar cost per country | 18 | Annotatie `Break-even line: price = cost` naar links. |
| W5 | Solar and batteries | 17 | `hdrivers`: astitel `R2 with battery revenue`, as 0 tot 1; `hoffset`: as tot 7 zodat France niet afkapt; KPI-toelichting volledig. |
| W6 | Profit pool | 18 | Klaar. |
| W7 | Grid queues | 17 | Datumas als jaren (rechtsklik op de datum → Jaar, doorlopend); astitel `Queue ÷ peak demand (x)`. |
| W8 | Grid flexibility | 17 | Nederland oranje in `fcharge`. |
| W9 | Subsidy per tonne | 17 | Stipjes op de diagonaal weg: op het Break-even-kaartje Kleur → Markeringen → Geen. |
| W10 | Grid costs | 17 | Subtitel `500 to 1,999 MWh`; kop `Country` boven `gsplit` verbergen; totaallabel boven de staven in `gsplit`. |
| W11 | Solar potential | 18 | Klaar. |
| W12 | Project pipeline | 16 | `pcountry` top 15 (filter Bovenkant 15 op Som van Capacity GW, `Stage group` in de context); subtitels controleren. |
| W13 | Policy readiness | 17 | Overlappende labels in `bscatter` handmatig verschuiven; subtitel `btop`: `The 24 countries in the advanced policy zone (score 67 or more), 2023`. |
| W14 | Forecast | 17 | Subtitels `fweek`, `fbattery`, `ffeatures` (zie onder). |
| W15 | Climate scenarios | nieuw | Bouwen in aparte werkmap zonder download (stappen 1 december). |
| W16 | Raw materials and hydrogen | 14 | `mprices`: index telt per jaar op (zilver 4 600 in plaats van 380). `Month` als doorlopende maand (rechtsklik → Maand, doorlopend) of index op Gemiddelde; referentielijn 100 klopt dan weer. Subtitels (zie onder); astitel `mh2` `GW electric`. |
| W17 | Cross-border flows | 14 | `xyear` als gestapelde staven per buurland (één paneel) zodat het totaal 13.6 TWh zichtbaar is, astitel `Net export (TWh)` in plaats van `sum`; `xneigh` selectie Denmark weg, kleuren per buurland (Germany 4A5FC1, Belgium 9AA5E0, UK A8A29E, Denmark D6D3D1, Norway 78716C) of Germany en Belgium accent; subtitels (zie onder). |

## Subtitels om te plakken

**W14**
- `fweek`: Hourly day-ahead price in the Netherlands, actual against the model forecast and yesterday's price, 7 days from mid-May
- `fzones`: Reduction in forecast error against yesterday's price, %, 2025; zones averaged per country
- `fbattery`: Yearly trading revenue of a 1 MW, 2 MWh battery in the Netherlands, EUR per MW, by forecast used
- `ffeatures`: Standardised coefficients of the forecast model, test year 2026; positive raises the forecast price

**W16**
- `mprices`: Monthly price index, January 2019 = 100, World Bank Pink Sheet, to October 2026
- `mh2`: Electrolyser capacity in GW electric by project status, IEA Hydrogen Production Projects Database
- `mjobs`: Renewable energy jobs in millions by technology, 2024, IRENA and ILO

**W17**
- `xprofile`: Average net export in GW by hour of the day (Amsterdam time), all borders
- `xneigh`: Average net export in GW by hour and neighbour, 2025; below zero is import
- `xyear`: Net export in TWh per year by neighbour; 2026 runs to 15 November

## Verwachte stand na deze ronde

Alle 41 dashboards 17 of hoger; 30 of meer op 18.
