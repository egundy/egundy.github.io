"""Build the data behind the NYC transplants map.

Inputs, all produced by the transplants analysis notebook:
  data/ipums/cities.parquet                      IPUMS USA person records for five cities
  output/tables/cdta_birthplace_acs5_2024.csv    ACS 2020-2024 birthplace by community district
  data/geo/nyc_tracts_2020.geojson               2020 census tracts, NYC Open Data

A transplant is an adult (25 or older) born in a US state other than the one they live in.

Usage: python build_data.py <project folder> <output folder>
"""
import json
import sys
from pathlib import Path

import geopandas as gpd
import numpy as np
import pandas as pd

MIN_STATE_RECORDS = 20    # fewer sampled people than this: no estimate for the state
MIN_GROUP_RECORDS = 200   # fewer sampled transplants than this: no map for the group
MIN_RESIDENTS = 500       # fewer residents than this: no estimate for the district
MAX_CV = 0.30             # estimates with a larger coefficient of variation are flagged

GROUPS = {
    "all": lambda d: pd.Series(True, index=d.index),
    "white": lambda d: d.RACE_ETH == "white",
    "black": lambda d: d.RACE_ETH == "black",
    "hispanic": lambda d: d.RACE_ETH == "hispanic",
    "asian": lambda d: d.RACE_ETH == "asian",
    "whiteba": lambda d: (d.RACE_ETH == "white") & (d.EDUC >= 10),
}


def load_transplants(path):
    cols = ["YEAR", "CITY", "STATEFIP", "AGE", "BPL", "RACE", "HISPAN", "EDUC", "PERWT"]
    d = pd.read_parquet(path, columns=cols)
    d = d[(d.AGE >= 25) & d.BPL.between(1, 56) & (d.BPL != d.STATEFIP)].copy()
    d["RACE_ETH"] = np.select(
        [d.HISPAN.between(1, 4), d.RACE == 1, d.RACE == 2, d.RACE.between(4, 6)],
        ["hispanic", "white", "black", "asian"], "other")
    return d


def origins(d):
    """Share of each city's transplants born in each state, by year and group."""
    out = {}
    for (city, year), g in d.groupby(["CITY", "YEAR"], observed=True):
        for name, rule in GROUPS.items():
            sub = g[rule(g)]
            if len(sub) < MIN_GROUP_RECORDS:
                continue
            by_state = sub.groupby("BPL").PERWT.agg(["sum", "size"])
            total = by_state["sum"].sum()
            out.setdefault(city, {}).setdefault(name, {})[int(year)] = {
                "total": int(round(total, -3)),
                "states": {f"{int(s):02d}": round(100 * r["sum"] / total, 2) if r["size"] >= MIN_STATE_RECORDS else None
                           for s, r in by_state.iterrows()},
            }
    return out


def districts(table, tracts):
    """Community districts with the share of residents born in another state."""
    geo = gpd.read_file(tracts)
    geo.columns = [c.lower() for c in geo.columns]
    geo = geo.dissolve(by="cdta2020", as_index=False)[["cdta2020", "geometry"]]
    t = pd.read_csv(table)
    shares = {"all": ("pct_other_state", "total"), "white": ("pct_white_other", "white_total"),
              "black": ("pct_black_other", "black_total"), "hispanic": ("pct_hisp_other", "hisp_total"),
              "asian": ("pct_asian_other", "asian_total")}
    for name, (pct, base) in shares.items():
        ok = t.residential & (t[base] >= MIN_RESIDENTS)
        t[name] = (100 * t[pct]).round(1).where(ok)
        t[name + "_rough"] = (ok & (t[pct + "_cv"] > MAX_CV)).astype(int)
    t["name"] = t.CDTA_NAME.str.replace(r"^\w{4} | \((CD|JIA) .*\)$", "", regex=True)
    keep = ["CDTA", "name", "residential"] + [c for n in shares for c in (n, n + "_rough")]
    return geo.merge(t[keep], left_on="cdta2020", right_on="CDTA").drop(columns="cdta2020")


if __name__ == "__main__":
    project, out = Path(sys.argv[1]), Path(sys.argv[2])
    data = origins(load_transplants(project / "data/ipums/cities.parquet"))
    (out / "origins.json").write_text(json.dumps(data, separators=(",", ":")))
    d = districts(project / "output/tables/cdta_birthplace_acs5_2024.csv", project / "data/geo/nyc_tracts_2020.geojson")
    d.to_file(out / "districts.geojson", driver="GeoJSON")
