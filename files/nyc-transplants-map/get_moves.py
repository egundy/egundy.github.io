"""Download recorded moves into New York City by origin state, for a true migration-flow map.

The map on the site uses state of birth. This script uses where people actually lived before:
five years earlier in the 1980, 1990, and 2000 censuses, and one year earlier in the American
Community Survey from 2005 on. Five-year and one-year moves are different measures, so the
two sets of years should not be drawn as one line.

One year of the American Community Survey has too few movers for most states, so those years
are averaged in periods of four or five.

It needs an IPUMS USA key in the IPUMS_API_KEY environment variable. The extract can take a
while. If you stop the script, running it again picks up the same extract.

Usage: python get_moves.py <project folder> <output folder>
"""
import json
import os
import sys
from pathlib import Path

import numpy as np
import pandas as pd

NYC_COUNTIES = [5, 47, 61, 81, 85]
CENSUS = {1980: "us1980a", 1990: "us1990a", 2000: "us2000a"}
ACS = {y: f"us{y}a" for y in range(2005, 2025) if y != 2020}     # 2020 has experimental weights
VARIABLES = ["YEAR", "PERWT", "GQ", "STATEFIP", "COUNTYFIP", "AGE", "RACE", "HISPAN", "EDUC",
             "MIGRATE1", "MIGPLAC1", "MIGRATE5", "MIGPLAC5", "MIGSAMP"]
PERIODS = [(2005, 2009), (2010, 2014), (2015, 2019), (2021, 2024)]
MIN_STATE_RECORDS = 20
MIN_GROUP_RECORDS = 200


def download(folder):
    from ipumspy import IpumsApiClient, MicrodataExtract
    ipums = IpumsApiClient(os.environ["IPUMS_API_KEY"])
    pending = folder / "pending_extract_id.txt"
    if not pending.exists():
        extract = MicrodataExtract(collection="usa", samples=[*CENSUS.values(), *ACS.values()], variables=VARIABLES,
                                   description="Moves into New York City by origin state, 1980-2024")
        extract.select_cases("STATEFIP", ["36"])
        ipums.submit_extract(extract)
        pending.write_text(str(extract.extract_id))
    number = int(pending.read_text())
    print("Waiting for IPUMS extract", number)
    ipums.wait_for_extract(number, collection="usa", timeout=6 * 3600)
    ipums.download_extract(number, collection="usa", download_dir=folder)
    pending.unlink()


def read_movers(folder):
    from ipumspy import readers
    ddi = readers.read_ipums_ddi(sorted(folder.glob("*.xml"))[-1])
    chunks = readers.read_microdata_chunked(ddi, folder / ddi.file_description.filename, chunksize=500_000)
    return pd.concat([movers(c.apply(pd.to_numeric, errors="coerce")) for c in chunks], ignore_index=True)


def movers(d):
    """Adults in New York City who lived in another state five years ago (census) or one year ago (ACS)."""
    d = d[d.COUNTYFIP.isin(NYC_COUNTIES) & (d.AGE >= 25) & (d.GQ != 3)]
    census = d.YEAR.isin(CENSUS)
    origin = d.MIGPLAC5.where(census, d.MIGPLAC1)
    # In 1980, only half the sample was coded for migration (MIGSAMP 2), so it counts double.
    in_1980 = d.YEAR == 1980
    weight = d.PERWT * np.where(in_1980, 2, 1)
    keep = origin.between(1, 56) & (origin != 36) & (~in_1980 | (d.MIGSAMP == 2))
    race = np.select([d.HISPAN.between(1, 4), d.RACE == 1, d.RACE == 2, d.RACE.between(4, 6)],
                     ["hispanic", "white", "black", "asian"], "other")
    out = pd.DataFrame({"year": d.YEAR, "origin": origin, "weight": weight, "race": race,
                        "ba": d.EDUC >= 10, "span": np.where(census, 5, 1)})
    return out[keep]


def add_periods(m):
    """Label each record with its period, and turn weights into yearly averages."""
    label, years = m.year.astype(str), pd.Series(1, index=m.index)
    for first, last in PERIODS:
        rows = m.year.between(first, last)
        label = label.mask(rows, f"{first}-{last}")
        years = years.mask(rows, m.year[rows].nunique())
    return m.assign(period=label, weight=m.weight / years)


def summarize(m):
    """Same layout as origins.json. "years" is how far back the question asks: five years or one."""
    m = add_periods(m)
    groups = {"all": m.weight > 0, "white": m.race == "white", "black": m.race == "black",
              "hispanic": m.race == "hispanic", "asian": m.race == "asian",
              "whiteba": (m.race == "white") & m.ba}
    out = {}
    for name, rule in groups.items():
        for period, g in m[rule].groupby("period"):
            if len(g) < MIN_GROUP_RECORDS:
                continue
            s = g.groupby("origin").weight.agg(["sum", "size"])
            total = s["sum"].sum()
            out.setdefault(name, {})[period] = {
                "years": int(g.span.iloc[0]), "total": int(round(total, -2)),
                "states": {f"{int(k):02d}": round(100 * r["sum"] / total, 2) if r["size"] >= MIN_STATE_RECORDS else None
                           for k, r in s.iterrows()}}
    return {"New York": out}


if __name__ == "__main__":
    project, out = Path(sys.argv[1]), Path(sys.argv[2])
    folder = project / "data/ipums_moves"
    folder.mkdir(parents=True, exist_ok=True)
    if not list(folder.glob("*.xml")):
        download(folder)
    result = summarize(read_movers(folder))
    (out / "moves.json").write_text(json.dumps(result, separators=(",", ":")))
    for period, v in result["New York"]["all"].items():
        print(period, f"{v['total']:,} adults had moved in from another state in the past {v['years']} year(s)")
