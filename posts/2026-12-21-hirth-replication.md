# Each point of solar share lowers solar's capture rate by 0.02

*A replication of Hirth (2013) on 20 European zones*

21 December 2026 · Dashboard 19: Hirth replication · [open it on Tableau Public](https://public.tableau.com/app/profile/tjebbe.lodeizen/viz/SolarandstorageinEurope/hirthcurve)

[![19 Hirth replication](img/2026-12-21-hirth-replication.png)](https://public.tableau.com/app/profile/tjebbe.lodeizen/viz/SolarandstorageinEurope/hirthcurve)

**In short:** Across 20 European zones each extra percentage point of solar share lowers solar's capture rate by a median 0.02, from 0.89 at 10% solar to 0.52 at 30%. How much solar a market already has decides what the next MWh is worth.

Lion Hirth's 2013 paper on the market value of variable renewables is one of the most cited in energy economics. Its core claim: the more solar a market has, the less each MWh of solar is worth relative to the average price.

I replicated the idea with monthly data for 25 European zones. For each zone I regressed the solar capture rate on solar's share of generation. Five zones had too little solar or too poor a fit, which left 20 reliable zones.

The median slope is -0.020: each extra percentage point of solar share lowers the capture rate by 0.02. Germany, with the longest record, comes out at -0.019, with a 95% interval of -0.022 to -0.017. Combined, the zones imply a capture rate of 0.89 at 10% solar and 0.52 at 30%.

The dashboard shows each zone's slope, the scatter behind it and how the curve moved year by year.

So solar's value depends on how much solar is already in the market. The same slope drives yesterday's revenue-at-risk stress test. A long-term solar model that keeps the capture rate constant leaves out the variable that matters most.

---

[All posts in this series](../README.md#one-dashboard-a-day) · [Solar + Storage Investment Lab](../README.md)
