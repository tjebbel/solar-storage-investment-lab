"""Grensstromen Nederland (dashboard 34) uit de Energy-Charts-cache data/raw/cbet_nl_*.json.

Energy-Charts /cbet geeft per kwartier de fysieke netto-uitwisseling per buurland in GW (bron ENTSO-E);
positief = import naar Nederland, negatief = export. Maanden overlappen een dag, dus per tijdstip ontdubbelen.
Schrijft t127_crossborder_hour.csv (gemiddeld profiel per jaar, uur en buurland) en
t128_crossborder_year.csv (TWh per jaar en buurland: import, export, netto).
"""
import csv
import glob
import json
import os
from datetime import datetime, timezone
from pathlib import Path
from zoneinfo import ZoneInfo

ROOT = Path(os.environ.get("ETI_ROOT", Path(__file__).resolve().parents[2]))
UIT = [ROOT / "tableau" / "data", ROOT / "tableau" / "data_en"]
AMS = ZoneInfo("Europe/Amsterdam")


def lees():
    punten = {}  # (ts, land) -> GW
    for f in sorted(glob.glob(str(ROOT / "data" / "raw" / "cbet_nl_*.json"))):
        d = json.load(open(f))
        for c in d.get("countries", []):
            if c["name"] == "sum":
                continue
            for ts, v in zip(d["unix_seconds"], c["data"]):
                if v is not None:
                    punten[(ts, c["name"])] = v
    return punten


def main():
    punten = lees()
    uur, jaar = {}, {}
    for (ts, land), gw in punten.items():
        t = datetime.fromtimestamp(ts, timezone.utc).astimezone(AMS)
        a = uur.setdefault((t.year, t.hour, land), [0.0, 0])
        a[0] += gw
        a[1] += 1
        b = jaar.setdefault((t.year, land), [0.0, 0.0, 0])
        b[0 if gw > 0 else 1] += gw * 0.25 / 1000
        b[2] += 1
    rijen_u = [[j, h, land, round(s / n, 3)] for (j, h, land), (s, n) in sorted(uur.items())]
    rijen_j = [[j, land, round(i, 2), round(-e, 2), round(i + e, 2), round(n / 96)] for (j, land), (i, e, n) in sorted(jaar.items())]
    for map_ in UIT:
        with open(map_ / "t127_crossborder_hour.csv", "w", newline="", encoding="utf-8") as f:
            w = csv.writer(f)
            w.writerow(["Year", "Hour", "Neighbour", "Net import GW"])
            w.writerows(rijen_u)
        with open(map_ / "t128_crossborder_year.csv", "w", newline="", encoding="utf-8") as f:
            w = csv.writer(f)
            w.writerow(["Year", "Neighbour", "Import TWh", "Export TWh", "Net import TWh", "Days"])
            w.writerows(rijen_j)
    print("t127", len(rijen_u), "t128", len(rijen_j))
    for r in rijen_j:
        print(r)


if __name__ == "__main__":
    main()
