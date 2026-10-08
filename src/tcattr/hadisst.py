"""HadISST1.1 regional seasonal means, built exactly like the ERSSTv5 table.

Source: Met Office Hadley Centre (Rayner et al. 2003), 1-degree monthly SST; academic use under
the UK Non-Commercial Government Licence. Sea-ice-covered cells are flagged -1000 in the file;
they are set to -1.8 C, ERSSTv5's convention. Land is missing (NaN).
"""
import gzip
import shutil
import tempfile

import xarray as xr

from . import ersst
from .config import ERSST_LAT_BAND, YEARS

URL = "https://www.metoffice.gov.uk/hadobs/hadisst/data/HadISST_sst.nc.gz"
SEA_ICE_FLAG, SEA_ICE_SST = -1000.0, -1.8


def subset_from_gz(gz_path, out_path, years=YEARS, lat_band=ERSST_LAT_BAND):
    """Decompress to a temporary file, keep the years/latitudes we use, write `out_path`."""
    with tempfile.NamedTemporaryFile(suffix=".nc") as tmp:
        with gzip.open(gz_path, "rb") as src:
            shutil.copyfileobj(src, tmp)
        tmp.flush()
        with xr.open_dataset(tmp.name) as ds:
            sst = ds["sst"].rename(latitude="lat", longitude="lon")
            sst = sst.assign_coords(lon=sst.lon % 360).sortby("lon").sortby("lat")
            sst = sst.sel(lat=slice(*lat_band), time=slice(f"{years[0]}-01-01", f"{years[1]}-12-31"))
            sst = sst.where(sst != SEA_ICE_FLAG, SEA_ICE_SST).load()
    sst.to_netcdf(out_path)
    return out_path


def seasonal_table(nc_path):
    return ersst.seasonal_table(xr.open_dataarray(nc_path))
