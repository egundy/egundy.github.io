"""Builds data.js for the drift animation.

Usage: python build_data.py <wits-world-systems folder> <Natural Earth 1:50m countries .shp>

1. Reads each country's group from three sources: the best clustering model, the
   trade-only clustering, and the expert list (Dunaway and Clelland).
2. Projects the world to Equal Earth, so areas are comparable.
3. Packs each group's countries into one landmass: the biggest piece goes first, and
   every later piece goes where it touches its neighbors most and sits closest to
   the middle, without overlapping. The spot inside a landmass carries no meaning.
"""
import json, sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import geopandas as gpd, numpy as np, pandas as pd, shapely
from scipy.signal import fftconvolve
from scipy.ndimage import binary_dilation
from shapely import affinity
from shapely.geometry import MultiPolygon

HERE = Path(__file__).parent
ZONES = ["Core", "Semi-periphery", "Periphery"]
CELL = 0.6                      # grid cell, in map units (the map is 1000 wide)
N = 720                         # grid size
ANGLES = [0, -12, 12, -25, 25]


def groups(root):
    p = root / "data/processed"
    a = pd.read_csv(p / "cluster_assignments.csv").set_index("iso3")
    b = pd.read_csv(p / "cluster_assignments_inst.csv").set_index("iso3")
    d = pd.read_csv(root / "data/reference/dunaway_clelland_2015.csv").set_index("iso3")
    return pd.DataFrame({"name": a["name"], "model": b.gmm_G_position_inst, "trade": a.km_A_trade,
                         "expert": d.dc_zone.reindex(a.index)})


def pieces(shp, g):
    w = gpd.read_file(shp)
    w = w[w.ADM0_A3 != "ATA"].copy()
    w["id"] = w.ADM0_A3.replace({"PSX": "PSE"})
    w = w.to_crs("+proj=eqearth")
    x0, y0, x1, y1 = w.total_bounds
    k = 1000 / (x1 - x0)
    w["geometry"] = w.geometry.affine_transform([k, 0, 0, -k, -k * x0, k * y1])
    w["geometry"] = shapely.coverage_simplify(w.geometry.values, 0.45)
    out = []
    for r in w.itertuples():
        parts = [q for q in getattr(r.geometry, "geoms", [r.geometry]) if q.area > 0.25]
        if not parts:
            parts = [max(getattr(r.geometry, "geoms", [r.geometry]), key=lambda q: q.area)]
        # parts of a country that sit near each other move as one piece
        left = parts[:]
        while left:
            c = [left.pop()]
            grew = True
            while grew:
                near = [q for q in left if any(q.distance(z) < 7 for z in c)]
                grew = bool(near)
                c += near
                left = [q for q in left if not any(q is z for z in near)]
            out.append(dict(id=r.id, name=g.name.get(r.id, r.NAME), geom=MultiPolygon(c)))
    return out, k * (y1 - y0)


def raster(geom):
    """Cells covered by a shape centered on the origin, in an odd-sized square."""
    x0, y0, x1, y1 = geom.bounds
    h = int(np.ceil(max(-x0, -y0, x1, y1) / CELL)) + 2
    t = np.arange(-h, h + 1) * CELL
    X, Y = np.meshgrid(t, t)
    m = shapely.contains_xy(geom.buffer(CELL * 0.5), X, Y)
    m[h, h] |= not m.any()
    return m


def pack(items):
    """items: list of (index, geometry centered on origin, home direction). Returns placements."""
    occ = np.zeros((N, N), bool)
    c = N // 2
    yy, xx = np.mgrid[:N, :N]
    dist = np.hypot(xx - c, yy - c) * CELL
    total = sum(i[1].area for i in items)
    R = np.sqrt(total / np.pi)
    res = {}
    for n, (idx, geom, home) in enumerate(sorted(items, key=lambda i: -i[1].area)):
        best = None
        for ang in ANGLES if geom.area > 4 else [0]:
            m = raster(affinity.rotate(geom, ang, origin=(0, 0)))
            if n == 0:
                best = (0, ang, c, c, m)
                break
            f = m[::-1, ::-1].astype(np.float32)
            hit = fftconvolve(occ.astype(np.float32), f, mode="same")
            edge = binary_dilation(m, iterations=2) & ~m if not m.all() else binary_dilation(np.pad(m, 2), iterations=2)
            touch = fftconvolve(occ.astype(np.float32), edge[::-1, ::-1].astype(np.float32), mode="same") / edge.sum()
            toward = ((xx - c) * home[0] + (yy - c) * home[1]) * CELL / R
            cost = dist / R - 1.1 * touch - 0.12 * toward + abs(ang) * 0.001
            cost[hit > 0.5] = 1e9
            j = np.unravel_index(cost.argmin(), cost.shape)
            if best is None or cost[j] < best[0]:
                best = (cost[j], ang, j[1], j[0], m)
        _, ang, px, py, m = best
        h = m.shape[0] // 2
        occ[py - h:py + h + 1, px - h:px + h + 1] |= m
        res[idx] = [(px - c) * CELL, (py - c) * CELL, ang]
    # center the finished landmass
    ys, xs = np.nonzero(occ)
    mx, my = ((xs.min() + xs.max()) / 2 - c) * CELL, ((ys.min() + ys.max()) / 2 - c) * CELL
    size = [round((xs.max() - xs.min()) * CELL, 1), round((ys.max() - ys.min()) * CELL, 1)]
    return {i: [round(v[0] - mx, 1), round(v[1] - my, 1), v[2]] for i, v in res.items()}, size


def main(root, shp):
    g = groups(Path(root))
    ps, height = pieces(shp, g)
    missing = set(g.index) - {p["id"] for p in ps}
    assert not missing, missing
    for p in ps:
        q = p["geom"].representative_point() if p["geom"].area < 1 else p["geom"].centroid
        p["c"] = (q.x, q.y)
        p["local"] = affinity.translate(p["geom"], -q.x, -q.y)
    jobs = []
    for key in ("model", "trade", "expert"):
        for z in ZONES:
            ids = set(g.index[g[key] == z])
            mine = [(i, p) for i, p in enumerate(ps) if p["id"] in ids]
            a = np.array([p["geom"].area for _, p in mine])
            mid = np.average([p["c"] for _, p in mine], axis=0, weights=a)
            items = []
            for i, p in mine:
                v = np.array(p["c"]) - mid
                items.append((i, p["local"], v / (np.linalg.norm(v) + 1e-9)))
            jobs.append((key, z, items))
    place = {k: {} for k in ("model", "trade", "expert")}
    sizes = {k: {} for k in place}
    with ProcessPoolExecutor(4) as ex:
        for (key, z, _), (res, size) in zip(jobs, ex.map(pack, [j[2] for j in jobs])):
            place[key].update(res)
            sizes[key][z] = size
    def path(geom):
        return "".join("M" + "L".join(f"{x:.1f},{y:.1f}" for x, y in r.coords[:-1]) + "Z"
                       for q in geom.geoms for r in [q.exterior, *q.interiors])
    out = dict(height=round(height, 1), sizes=sizes,
        countries={i: [r["name"]] + [ZONES.index(r[k]) if r[k] in ZONES else -1 for k in place] for i, r in g.iterrows()},
        pieces=[[p["id"], p["name"], round(p["c"][0], 1), round(p["c"][1], 1), path(p["local"])]
                + [place[k].get(i, 0) for k in place] for i, p in enumerate(ps)])
    (HERE / "data.js").write_text("window.DRIFT=" + json.dumps(out, separators=(",", ":"), ensure_ascii=False) + ";\n", encoding="utf8")
    print(len(ps), "pieces", round(height), sizes, {k: g[k].value_counts().to_dict() for k in place})
    both = g.dropna(subset=["model", "trade", "expert"])
    print("match with experts", {k: round((both[k] == both.expert).mean(), 3) for k in ("model", "trade")}, len(both))


if __name__ == "__main__":
    main(*sys.argv[1:3])
