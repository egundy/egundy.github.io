"""Build the data behind the NYC transplants map.

Inputs, both produced by the transplants analysis notebook:
  data/ipums/cities.parquet           IPUMS USA person records for five cities
  data/geo/nyc_tracts_2020.geojson    2020 census tracts, NYC Open Data

A transplant is an adult (25 or older) born in a US state other than the one they live in.

Neighborhoods are Public Use Microdata Areas (PUMAs), which follow community districts in New York.
Each generation of PUMAs has its own codes, listed below. The 1990 order is not documented in the
data, so it was checked by matching areas on 15 traits (such as race, country of birth, and
homeownership) to the 2000 areas: all 55 matched. Districts 4, 5, and 6 in Manhattan were grouped
differently over time, so they are one area here. Records before 1990 have no PUMA.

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
MIN_AREA_RECORDS = 100    # fewer sampled adults than this: no estimate for the neighborhood
MAX_CV = 0.30             # estimates with a larger coefficient of variation are flagged

# Survey years are combined, because one year has few people in each neighborhood.
PERIODS = {"1990": [1990], "2000": [2000], "2005-2010": [2005, 2010], "2015-2019": [2015, 2019],
           "2022-2024": [2022, 2023, 2024]}


def codes(first, areas):
    return {first + i: a for i, a in enumerate(areas.split())}


BROOKLYN, QUEENS = " ".join(f"BK{i:02d}" for i in range(1, 19)), " ".join(f"QN{i:02d}" for i in range(1, 15))
PUMA_1990 = {**codes(5001, "BX01 BX03 BX04 BX05 BX07 BX08 BX09 BX10 BX11 BX12"),
             **codes(5101, "MN01 MN03 MN04 MN04 MN07 MN08 MN09 MN10 MN11 MN12"),
             **codes(5201, "SI01 SI02 SI03"), **codes(5301, BROOKLYN), **codes(5401, QUEENS)}
PUMA_2000_2010 = {**codes(3701, "BX08 BX12 BX10 BX11 BX03 BX07 BX05 BX04 BX09 BX01"),
                  **codes(3801, "MN12 MN09 MN10 MN11 MN08 MN07 MN04 MN04 MN03 MN01"),
                  **codes(3901, "SI03 SI02 SI01"),
                  **codes(4001, "BK01 BK04 BK03 BK02 BK06 BK08 BK16 BK05 BK18 BK17 BK09 BK07 BK10 BK12 BK14 BK15 BK11 BK13"),
                  **codes(4101, "QN01 QN03 QN07 QN11 QN13 QN08 QN04 QN06 QN02 QN05 QN09 QN12 QN10 QN14")}
PUMA_2020 = {**codes(4301, BROOKLYN), **codes(4401, QUEENS), **codes(4501, "SI01 SI02 SI03"),
             **{4200 + i: f"BX{i:02d}" for i in [4, 5, 7, 8, 9, 10, 11, 12]}, 4221: "BX01", 4263: "BX03",
             **{4100 + i: f"MN{i:02d}" for i in [3, 4, 7, 8, 9, 10, 11, 12]}, 4121: "MN01", 4165: "MN04"}

# Community districts that share an area.
JOINED = {"MN02": "MN01", "MN05": "MN04", "MN06": "MN04", "BX02": "BX01", "BX06": "BX03"}
JOINED_NAMES = {"MN01": "Greenwich Village, SoHo, and Financial District", "MN04": "Chelsea, Midtown, and Murray Hill",
                "BX01": "Mott Haven and Hunts Point", "BX03": "Morrisania, Tremont, and Belmont"}

GROUPS = {
    "all": lambda d: pd.Series(True, index=d.index),
    "white": lambda d: d.RACE_ETH == "white",
    "black": lambda d: d.RACE_ETH == "black",
    "hispanic": lambda d: d.RACE_ETH == "hispanic",
    "asian": lambda d: d.RACE_ETH == "asian",
    "whiteba": lambda d: (d.RACE_ETH == "white") & (d.EDUC >= 10),
}


def load_adults(path):
    cols = ["YEAR", "CITY", "STATEFIP", "PUMA", "SERIAL", "AGE", "BPL", "RACE", "HISPAN", "EDUC", "PERWT"]
    d = pd.read_parquet(path, columns=cols)
    d = d[d.AGE >= 25].copy()
    d["TRANSPLANT"] = d.BPL.between(1, 56) & (d.BPL != d.STATEFIP)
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


def share_and_se(g):
    """Weighted share of transplants, with a standard error that treats households as clusters."""
    w = g.PERWT.to_numpy(float)
    y = g.TRANSPLANT.to_numpy(float)
    share = (w * y).sum() / w.sum()
    parts = pd.Series(w * (y - share)).groupby([g.YEAR.to_numpy(), g.SERIAL.to_numpy()]).sum()
    return share, np.sqrt((parts ** 2).sum()) / w.sum()


def neighborhoods(d):
    """Percent of adults in each area who are transplants, by group and period, and a flag for rough estimates."""
    d = d[(d.CITY == "New York") & (d.YEAR >= 1990)]
    out = {}
    for period, years in PERIODS.items():
        lookup = PUMA_1990 if years[0] == 1990 else PUMA_2020 if years[0] >= 2022 else PUMA_2000_2010
        p = d[d.YEAR.isin(years)]
        area = p.PUMA.astype(int).map(lookup)
        assert area.notna().all(), f"unknown PUMA code in {period}"
        for name, rule in GROUPS.items():
            rows = rule(p)
            found = {}
            for a, g in p[rows].groupby(area[rows]):
                if len(g) >= MIN_AREA_RECORDS:
                    share, se = share_and_se(g)
                    found[a] = [round(100 * share, 1), int(share == 0 or se / share > MAX_CV)]
            out.setdefault(name, {})[period] = {"areas": found}
    return out


def borders(tracts):
    """Area outlines from census tracts, plus parks and airports, which have no estimates."""
    geo = gpd.read_file(tracts)
    geo.columns = [c.lower() for c in geo.columns]
    geo["area"] = geo.cdta2020.replace(JOINED)
    geo["name"] = geo["area"].map(JOINED_NAMES)
    plain = geo.cdtaname.str.replace(r"^\w{4} | \((CD|JIA) .*\)$", "", regex=True)
    geo["name"] = geo["name"].fillna(plain)
    return geo.dissolve(by="area", as_index=False)[["area", "name", "geometry"]]


if __name__ == "__main__":
    project, out = Path(sys.argv[1]), Path(sys.argv[2])
    adults = load_adults(project / "data/ipums/cities.parquet")
    for name, data in [("origins", origins(adults[adults.TRANSPLANT])), ("neighborhoods", neighborhoods(adults))]:
        (out / f"{name}.json").write_text(json.dumps(data, separators=(",", ":")))
    borders(project / "data/geo/nyc_tracts_2020.geojson").to_file(out / "districts.geojson", driver="GeoJSON")
