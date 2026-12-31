# Without perfect foresight, a battery earns about 80% of its ceiling

*Perfect foresight is a ceiling, not a forecast*

11 December 2026 · Dashboard 29: Battery without perfect foresight · [open it on Tableau Public](https://public.tableau.com/app/profile/tjebbe.lodeizen/viz/SolarandstorageinEurope/battery)

[![29 Battery without perfect foresight](img/2026-12-11-battery-without-perfect-foresight.png)](https://public.tableau.com/app/profile/tjebbe.lodeizen/viz/SolarandstorageinEurope/battery)

**In short:** Trading on yesterday's prices, a battery captured a median 80% of its perfect-foresight revenue in 2025: 83% in the Netherlands, 60% in the Baltics and only 20% in northern Norway. In most zones, knock 15 to 40% off a business case that assumes perfect foresight.

The standard way to value a battery is to take a year of hourly prices and let the battery charge at the cheapest hours and discharge at the most expensive ones. That gives a clean number, but it assumes the battery knew every price in advance. Real traders do not.

I tested two realistic strategies against that ceiling in 37 zones for 2025. The first trades on yesterday's prices: it charges and discharges at the hours that were cheapest and dearest the day before. It captured a median 80% of the ceiling. In the Netherlands it earned 59k EUR per MW against a ceiling of 71k, 83%. In the Baltic states, where prices jump most, it captured only 60%.

The second is a fixed duck-curve rule: charge between 11 and 13h, discharge between 18 and 20h, every day. It captured 56%, leaving 44% on the table.

Two lessons follow. Any battery case built on perfect foresight overstates revenue: in most zones this simple strategy earned 15 to 40% less. And the gap between a simple rule and a good forecast is large enough to pay for a trading team, or for the forecast model in the next dashboard.

---

[All posts in this series](../README.md#one-dashboard-a-day) · [Solar + Storage Investment Lab](../README.md)
