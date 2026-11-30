# Evaluatie 30 november 2026

Live controle van alle 26 gepubliceerde dashboards (twee werkmappen), de repo en de data, op 30 november 2026 tussen 07:00 en 08:00.
Methode: tekst van elke gepubliceerde tab uitgelezen (titels, subtitels, noten, assen), plus schermafbeeldingen van de dashboards
van dit weekend; repo: `git status`, tests, controle op komma's en aanhalingstekens in `tableau/data_en`.

## Samenvatting
- Repo is schoon: alles gecommit (laatste commit `australia`, 29-11 21:37), `.env` en NGFS-data niet in git, geen verwijzing naar Claude in commits, 270 tests OK (28 overgeslagen).
- Twee dashboards zijn nog half leeg (16 duck curve, 15 Global South).
- Vier dashboards hebben nog een blok `What comes next` (8, 16, 20, 25).
- Zeven dashboards hebben geen bronregel (4, 5, 8, 20, 26, 27, 29); bij 17 staan de bronnen alleen in de subtitel.
- Dashboard 8 en de controlematrix tonen nog 8,1 GW wachtrij voor afname; de officiele stand eind juni 2026 is 10,0 GW afname en 5,7 GW invoeding (regionale netbeheerders, LAN-voortgangsrapportage oktober 2026).
- Dashboard 26 zegt in noot 4 dat het eigen kostenmodel is gebruikt; README en planning zeggen IRENA 2024. Een van beide klopt niet.
- De oude werkmap staat op Nederlandse landinstelling: filterkaarten tonen `Met` (3, 16, 19) en de parameter in 2 toont `Typ een nieuwe waarde...`.

## A. Fouten en regelovertredingen (eerst doen)
| Dashboard | Probleem | Oplossing |
|---|---|---|
| 16 duck curve | Alleen de hoofdgrafiek staat erop; onderste helft leeg | Bladen opnieuw in het dashboard slepen of container herstellen |
| 15 Global South | Alleen de zonnegrafiek; kapitaalkostengrafiek ontbreekt terwijl titel en KPI erover gaan | Idem |
| 8 Netherlands | Titel en KPI `8.1 GW`; kop `About 8 GW of demand and 4 GW of supply` | 10,0 GW afname en 5,7 GW invoeding, eind juni 2026 (bron: LAN-voortgang oktober 2026, Netbeheer Nederland) |
| 7 controlematrix | Wachtrij regionaal afname 8,05 en invoeding 4,07 GW; status 20 november | Bijwerken met dezelfde cijfers; statusdatum 30 november |
| 8, 16, 20, 25 | Blok `What comes next` | Weghalen (staande regel) |
| 4, 5, 8, 20, 26, 27, 29 | Geen bronregel | Noot `Source: ...` toevoegen (zie tabel C) |
| 26 revenue at risk | Noot 4: kosten uit eigen model; elders IRENA 2024 | Kiezen en overal gelijk trekken |
| 2, 3, 16, 19 | Nederlandse tekst van Tableau (`Met`, `Typ een nieuwe waarde`) | Bestand -> Werkmaplandinstelling -> English (United States) in de oude werkmap |

## B. Opmaak (bij de herbeoordeling)
- Assen met `0K / 2K / 95K` op 3, 18, 29 en W2: getalnotatie zonder eenheid `K`.
- Ruwe veldnamen zichtbaar: `Avg. Price` (16), `Values` (29), `Share of household (%)` (23), `Year` onder assen (3).
- Dubbele uitleg van 67 EUR/MWh in noot 1 en 5 van dashboard 2.
- Dashboard 1: subtitel herhaalt alleen de werkmapnaam; maak er een inhoudelijke subtitel van (bron, periode, aantal zones).
- Dashboard 4: titel van de tweede grafiek eindigt met een spatie.
- Punten uit de scores van dit weekend: 9 (37 zones of 26 landen), 10 (as tot 2027), 11 (label Document 136), W1 (`29.5 %`), W2 (2040 in het filter).

## C. Bronregels om toe te voegen
| Dashboard | Bronregel |
|---|---|
| 4 Experience curve | Source: Ember China solar exports, IRENA cumulative capacity, ITRPV 2025; own regression. |
| 5 Cost curve | Source: Energy-Charts and Ember 2025 prices and generation; IRENA Renewable Power Generation Costs 2024; national 2030 targets (NECP). |
| 8 Netherlands | Source: RES-monitor, Netbeheer Nederland capaciteitskaart 2026 and LAN-voortgang oktober 2026, Energy-Charts. |
| 20 Carbon-free | Source: Energy-Charts generation by source, 22 zones, 2019 to 15 November 2026; own calculation. |
| 26 Revenue at risk | Source: Energy-Charts and Ember; own regression per country; national 2030 targets. |
| 27 Fund simulator | Source: own model with Energy-Charts prices, IRENA 2024 costs, IEA cost of capital; 1,000 draws per building block. |
| 29 Battery | Source: Energy-Charts day-ahead prices, 37 zones, 2019 to 15 November 2026; own calculation. |

## D. Repo en reproduceerbaarheid
- `src/eti/bronnen_2026.py` leest uit `/mnt/user-data/uploads` en `/tmp/wk` (paden uit de sessie), en bouwt t113 nog zonder `Product`. Omzetten naar `data/raw/wereld/` zoals `wereld_bronnen.py`, en de t113-correctie opnemen.
- Geen tests voor t112-t122 (`bronnen_2026`, `australie_tabellen`, `kpi_wereld`). Minimaal: geen komma's, verwachte rijen, t113 heeft `Product`, KPI W1/W2 compleet.
- `t21_vs_staten.csv` krijgt weer `"Washington, D.C."` zodra de tests of de vertaalstap draaien (gezien op 30-11 na de testrun). Komma in de vertaalstap verwijderen.
- Koppen met aanhalingstekens in t63-t67 en t81; werkt in de gepubliceerde dashboards, maar valt onder de les over komma's.
- README noemt de tweede werkmap nog niet; `docs/DATA_GATEN.md` mist t122.
- Data loopt tot 15 november 2026; een nieuwe run tot eind november houdt 2026 vergelijkbaar.

## E. Aanvullingen
1. Netcongestie: officiele wachtrij eind juni 2026 (afname 9,99 GW, invoeding 5,69 GW; aanvragen 15.498 en 8.558) in t89 en dashboard 8. De invoedingswachtrij krimpt in aantal maar groeit 13% in vermogen.
2. Dashboard 36 na saldering: noot toevoegen dat de terugleververgoeding tot 1 januari 2030 minimaal de helft van het kale leveringstarief moet zijn, en dat terugleverkosten vanaf 2027 per kWh op de factuur staan.
3. Kapitaalkosten wereldwijd (gepland 33+39): t85, t108 (Damodaran) en t111 (WDI) samen; dit vult de lege tweede helft van 15 inhoudelijk aan.
4. CO2-prijs (t109) is nog niet gebruikt: als referentielijn in 5 (EU ETS) of in een wereldkaart van koolstofprijzen.
5. Publieke financiering (t110) is nog niet gebruikt: past bij 14 en 15 (waar gaat ontwikkelingsgeld heen).
6. Zonpotentieel (t115) en LBNL-kosten (t114) zijn klaar voor een wereldwijd kosten- en potentieeldashboard.
7. Projectpijplijn (t118, GEM) en marktrijpheid (t116 RISE, t119 Climatescope): Latijns-Amerika, Midden-Oosten en Afrika ontbreken nog als eigen verhaal.
8. Australie per uur: Open Electricity staat per 32 dagen uur-aanvragen toe; dat geeft een echte middagdip voor Zuid-Australie in plaats van dagwaarden.
9. India: IEX heeft maar een dag (t117). Laten vallen of een maand aan snapshots verzamelen.
10. Een overzichtspagina (Tableau Public-collectie) die beide werkmappen verbindt, en een knop vanuit First findings naar de tweede werkmap.

## F. Volgorde voorstel
1. Vandaag eerst A (ongeveer 1,5 uur): lege helften 15 en 16, `What comes next`, bronregels, landinstelling, cijfers wachtrij.
2. Daarna de planning van maandag tot en met vrijdag (13 nieuwe dashboards).
3. D (repo) voor de volgende commit; B bij de herbeoordeling in het weekend.
