"""Download raw sources into data/raw and write derived tables to data/processed."""
import hashlib
import json

import requests

from . import ersst, hadisst, hurdat, roni
from .config import (COBE2_OPENDAP, ERSST_LAT_BAND, HURDAT2_FILE, HURDAT2_URL, PROCESSED, RAW,
                     RONI_URL, YEARS)


def _download(url, dest, force=False):
    if dest.exists() and not force:
        return dest
    r = requests.get(url, timeout=120)
    r.raise_for_status()
    dest.write_bytes(r.content)
    return dest


def _sha256(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def fetch_all(force=False):
    RAW.mkdir(parents=True, exist_ok=True)
    PROCESSED.mkdir(parents=True, exist_ok=True)
    manifest = {}

    hpath = _download(HURDAT2_URL, RAW / HURDAT2_FILE, force)
    hurdat.annual(hurdat.parse(hpath), YEARS).to_csv(PROCESSED / "atlantic_tc.csv", index=False,
                                                    float_format="%.4f")
    manifest["hurdat2"] = {"url": HURDAT2_URL, "sha256": _sha256(hpath)}

    rpath = _download(RONI_URL, RAW / "RONI.ascii.txt", force)
    roni.parse(rpath).to_csv(PROCESSED / "cpc_roni_aso.csv", index=False)
    manifest["roni"] = {"url": RONI_URL, "sha256": _sha256(rpath)}

    spath = RAW / f"ersst5_lat{ERSST_LAT_BAND[1]}.nc"
    if force or not spath.exists():
        ersst.fetch_subset(YEARS).to_netcdf(spath)
    import xarray as xr
    sst = xr.open_dataarray(spath)
    ersst.seasonal_table(sst).to_csv(PROCESSED / "ersst5_seasonal.csv", index=False,
                                     float_format="%.4f")
    manifest["ersst5"] = {"url": ersst.ERSST_OPENDAP, "subset": f"lat {-ERSST_LAT_BAND[0]}S-{ERSST_LAT_BAND[1]}N",
                          "last_month": str(sst.time.values[-1])[:7]}

    gz = _download(hadisst.URL, RAW / "HadISST_sst.nc.gz", force)
    hpath_sub = RAW / f"hadisst_lat{ERSST_LAT_BAND[1]}.nc"
    if force or not hpath_sub.exists():
        hadisst.subset_from_gz(gz, hpath_sub)
    hadisst.seasonal_table(hpath_sub).to_csv(PROCESSED / "hadisst_seasonal.csv", index=False,
                                             float_format="%.4f")
    manifest["hadisst"] = {"url": hadisst.URL, "sha256": _sha256(gz)}

    # COBE-SST2 (JMA; via PSL, same layout as ERSST). It allows SST down to -3 C under ice;
    # floor at -1.8 C to match ERSST/HadISST.
    cpath = RAW / f"cobe2_lat{ERSST_LAT_BAND[1]}.nc"
    if force or not cpath.exists():
        c = ersst.fetch_subset(YEARS, url=COBE2_OPENDAP)
        c.where(c.isnull() | (c >= -1.8), -1.8).to_netcdf(cpath)
    cobe = xr.open_dataarray(cpath)
    ersst.seasonal_table(cobe).to_csv(PROCESSED / "cobe2_seasonal.csv", index=False,
                                      float_format="%.4f")
    manifest["cobe2"] = {"url": COBE2_OPENDAP, "subset": manifest["ersst5"]["subset"],
                         "last_month": str(cobe.time.values[-1])[:7]}

    (PROCESSED / "manifest.json").write_text(json.dumps(manifest, indent=2))
    return manifest
