"""ERSSTv5 regional seasonal means (cos-lat weighted, ocean points only)."""
import numpy as np
import pandas as pd
import xarray as xr

from .config import ERSST_LAT_BAND, ERSST_OPENDAP, REGIONS, SEASONS
from .hurdat import in_atlantic


def fetch_subset(years, lat_band=ERSST_LAT_BAND, url=ERSST_OPENDAP):
    """Open ERSSTv5 over OPeNDAP and pull only the needed latitude band and years.

    Requests go in 5-year chunks: large single requests to PSL THREDDS have come back
    silently as all zeros, so each chunk is also sanity-checked.
    """
    ds = xr.open_dataset(url)
    sst = ds["sst"].sortby("lat").sel(lat=slice(*lat_band))
    chunks = []
    for y0 in range(years[0], years[1] + 1, 5):
        c = sst.sel(time=slice(f"{y0}-01-01", f"{min(y0 + 4, years[1])}-12-31")).load()
        if not 10 < float(c.mean()) < 30:
            raise RuntimeError(f"ERSST chunk {y0} looks corrupt (mean {float(c.mean()):.2f})")
        chunks.append(c)
    return xr.concat(chunks, "time")


def atlantic_mask(lat, lon):
    """True for Atlantic-basin points (lon in 0-360). Excludes the Pacific west of the Central
    American divide and of South America (Chile coast ~70W), Hudson Bay, the Great Lakes
    (ERSST has values there), and the Mediterranean."""
    lon180 = xr.where(lon > 180, lon - 360, lon)
    lat2, lon2 = xr.broadcast(lat, lon180)
    atl = xr.apply_ufunc(in_atlantic, lat2, lon2)
    chile = (lat2 < 0) & (lat2 > -52) & (lon2 < -69)
    hudson = (lat2 > 50) & (lon2 > -96) & (lon2 < -75)
    lakes = (lat2 > 40) & (lat2 <= 50) & (lon2 > -93) & (lon2 < -75)
    med = (lat2 > 34) & (lat2 < 46) & (lon2 > -5.5) & (lon2 < 40)
    return atl & ~chile & ~hudson & ~lakes & ~med


def box_mean(sst, region):
    lat0, lat1, lon0, lon1 = region[:4]
    lat_ok = (sst.lat >= lat0) & (sst.lat <= lat1)
    if lon0 <= lon1:
        lon_ok = (sst.lon >= lon0) & (sst.lon <= lon1) if lon1 < 360 else sst.lon >= lon0
    else:  # wraps through 0E
        lon_ok = (sst.lon >= lon0) | (sst.lon <= lon1)
    ok = lat_ok & lon_ok
    if len(region) > 4 and region[4] == "atlantic":
        ok = ok & atlantic_mask(sst.lat, sst.lon)
    box = sst.where(ok, drop=True)
    w = np.cos(np.deg2rad(box.lat)) * xr.ones_like(box.isel(time=0))
    w = w.where(box.isel(time=0).notnull())  # ocean points only (land is NaN in ERSST)
    return box.weighted(w.fillna(0)).mean(("lat", "lon"))


def seasonal_table(sst, regions=REGIONS, seasons=SEASONS):
    """Wide table: one row per year, columns `<region>_<season>`."""
    cols = {}
    for name, reg in regions.items():
        ts = box_mean(sst, reg).to_series()
        for sname, months in seasons.items():
            # np.asarray: model calendars give a CFTimeIndex, whose .month/.year are ndarrays
            sel = ts[np.isin(np.asarray(ts.index.month), months)]
            cols[f"{name}_{sname}"] = sel.groupby(np.asarray(sel.index.year)).mean()
    return pd.DataFrame(cols).rename_axis("year").reset_index()
