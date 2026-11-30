"""DEM access and route profile functions (Copernicus DEM GLO-30), shared by enrich_dem.py and derive_routes.py.
The method and its parameters are described in data/entities/dem.md.
"""
import math

import numpy as np
import rasterio
from pyproj import Transformer
from rasterio.merge import merge
import shapely

from fetch_dem import tile_paths

STEP_M = 30
ASCENT_THRESHOLD_M = 15
SLOPE_WINDOW_M = 100
SLOPE_SMOOTH_SAMPLES = 5        # moving median over 5 samples = 150 m
SLOPE_PERCENTILE = 95

# ---------------- DEM ----------------
srcs = [rasterio.open(p) for p in tile_paths()]
DEM, TR = merge(srcs)
DEM = DEM[0].astype("float64")
for s in srcs:
    s.close()
X0, Y0, RES = TR.c, TR.f, TR.a
NODATA_BELOW = -1000          # Copernicus has no nodata value; anything below is treated as missing


def sample(lons, lats):
    """bilinear interpolation of the DEM at (lon, lat) arrays (pixel centres at x0 + (j + 0.5) * res)"""
    lons, lats = np.asarray(lons, float), np.asarray(lats, float)
    c = (lons - X0) / RES - 0.5
    r = (Y0 - lats) / RES - 0.5
    c0, r0 = np.floor(c).astype(int), np.floor(r).astype(int)
    c0 = np.clip(c0, 0, DEM.shape[1] - 2)
    r0 = np.clip(r0, 0, DEM.shape[0] - 2)
    dc, dr = c - c0, r - r0
    z = (DEM[r0, c0] * (1 - dc) * (1 - dr) + DEM[r0, c0 + 1] * dc * (1 - dr)
         + DEM[r0 + 1, c0] * (1 - dc) * dr + DEM[r0 + 1, c0 + 1] * dc * dr)
    z[z < NODATA_BELOW] = np.nan
    return z


to_utm = Transformer.from_crs(4326, 32632, always_xy=True).transform
to_wgs = Transformer.from_crs(32632, 4326, always_xy=True).transform


def project(g):
    """lon/lat geometry -> UTM 32N (metres)"""
    return shapely.transform(g, lambda c: np.column_stack(to_utm(c[:, 0], c[:, 1])))


def profile(line):
    """resample a lon/lat line every STEP_M metres -> (distances m, elevations m)"""
    u = project(line)
    n = max(2, int(math.ceil(u.length / STEP_M)) + 1)
    d = np.linspace(0, u.length, n)
    pts = [u.interpolate(x) for x in d]
    lon, lat = to_wgs(np.array([p.x for p in pts]), np.array([p.y for p in pts]))
    return d, sample(lon, lat)


def ascent_descent(z):
    up = down = 0.0
    ref = z[0]
    for v in z[1:]:
        if v - ref >= ASCENT_THRESHOLD_M:
            up += v - ref
            ref = v
        elif ref - v >= ASCENT_THRESHOLD_M:
            down += ref - v
            ref = v
    return up, down


def moving_median(z, k=SLOPE_SMOOTH_SAMPLES):
    if len(z) < k:
        return z
    zz = np.pad(z, k // 2, mode="edge")
    return np.median(np.lib.stride_tricks.sliding_window_view(zz, k), axis=1)


def window_slopes(d, z):
    """|slope| in % over all windows of SLOPE_WINDOW_M metres of the smoothed profile (empty if too short)"""
    if d[-1] < SLOPE_WINDOW_M:
        return np.array([])
    z = moving_median(z)
    j = np.searchsorted(d, d + SLOPE_WINDOW_M)
    ok = j < len(d)
    i, j = np.nonzero(ok)[0], j[ok]
    return np.abs(z[j] - z[i]) / (d[j] - d[i]) * 100
