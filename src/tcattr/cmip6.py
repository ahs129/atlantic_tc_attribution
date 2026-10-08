"""CMIP6 single-forcing (DAMIP) runs -> the same regional ASO/JASO SST table as for ERSSTv5.

Sources: the Pangeo Google Cloud Zarr store (fast; holds the hist-* runs) and ESGF OPeNDAP (for
what Pangeo lacks, e.g. the 2021-2025 ssp245-aer/GHG/nat extensions). Only the regional means are
kept, in data/processed/cmip6/<model>.csv: one row per (experiment, member, year).

Model `ts` is surface skin temperature. To make it comparable with ERSST SST:
- cells with land fraction >= 50% are dropped (ERSST is ocean-only);
- values are floored at -1.8 C, ERSST's convention under sea ice (model `ts` there is the much
  colder ice-surface temperature, which would contaminate the 0-60S South Atlantic box).
"""
import gzip
import io

import numpy as np
import pandas as pd
import requests
import xarray as xr

from . import ersst
from .config import ERSST_LAT_BAND, PROCESSED, RAW

PANGEO_CSV = "https://storage.googleapis.com/cmip6/pangeo-cmip6.csv"
ESGF_SEARCH = ["https://esgf-data.dkrz.de/esg-search/search",
               "https://esgf-node.ornl.gov/esgf-1-5-bridge"]
CMIP6_DIR = PROCESSED / "cmip6"
SEA_ICE_FLOOR = -1.8
YEARS = (1950, 2025)


# ----------------------------------------------------------------------------- catalogs
def pangeo_catalog():
    path = RAW / "pangeo-cmip6.csv"
    if not path.exists():
        RAW.mkdir(parents=True, exist_ok=True)
        path.write_bytes(requests.get(PANGEO_CSV, timeout=600).content)
    return pd.read_csv(path)


def pangeo_store(cat, model, exp, member, var="ts", table="Amon"):
    s = cat[(cat.source_id == model) & (cat.experiment_id == exp) & (cat.member_id == member)
            & (cat.variable_id == var) & (cat.table_id == table)]
    return None if s.empty else s.sort_values("version").zstore.iloc[-1]


def esgf_files(model, exp, member, var="ts", table="Amon"):
    """{file title: [(kind, url), ...]} for the latest version of a dataset, from the first ESGF
    index that has it. kind is "OPENDAP" or "HTTPServer"; replicas give several urls."""
    for url in ESGF_SEARCH:
        try:
            j = requests.get(url, params=dict(
                project="CMIP6", source_id=model, experiment_id=exp, member_id=member,
                variable_id=var, table_id=table, type="File", latest="true", distrib="true",
                format="application/solr+json", limit=200, fields="url,title,data_node"),
                timeout=600).json()
        except (requests.RequestException, ValueError):
            continue
        by_title = {}
        for doc in j["response"]["docs"]:
            for u in doc.get("url", []):
                href, _, kind = u.split("|")
                if kind in ("OPENDAP", "HTTPServer"):
                    by_title.setdefault(doc["title"], []).append((kind, href.removesuffix(".html")))
        if by_title:
            return {t: v for t, v in sorted(by_title.items())}
    return {}


# ----------------------------------------------------------------------------- reading
def _subset(da, years=YEARS):
    da = da.sortby("lat").sel(lat=slice(*ERSST_LAT_BAND))
    return da.sel(time=slice(f"{years[0]}-01-01", f"{years[1]}-12-31"))


def read_pangeo(store, years=YEARS):
    ds = xr.open_zarr(store, storage_options={"token": "anon"}, consolidated=True)
    return _subset(ds["ts"], years).load()


def read_esgf(files, years=YEARS):
    """files: from esgf_files(). For each file, tries OPeNDAP on each node, then falls back to
    downloading over HTTP to a temporary file (deleted after reading)."""
    import tempfile
    parts = []
    for title, urls in files.items():
        ordered = [u for u in urls if u[0] == "OPENDAP"] + [u for u in urls if u[0] == "HTTPServer"]
        for kind, u in ordered:
            try:
                if kind == "OPENDAP":
                    da = _subset(xr.open_dataset(u)["ts"], years).load()
                else:
                    with tempfile.NamedTemporaryFile(suffix=".nc") as tmp:
                        with requests.get(u, stream=True, timeout=600) as r:
                            r.raise_for_status()
                            for chunk in r.iter_content(1 << 20):
                                tmp.write(chunk)
                        tmp.flush()
                        with xr.open_dataset(tmp.name) as ds:
                            da = _subset(ds["ts"], years).load()
                if da.sizes["time"]:
                    parts.append(da)
                break
            except (OSError, requests.RequestException, KeyError):
                continue
        else:
            raise OSError(f"no reachable ESGF node for {title}")
    return xr.concat(parts, "time") if parts else None


def land_fraction(cat, model):
    s = cat[(cat.source_id == model) & (cat.variable_id == "sftlf") & (cat.table_id == "fx")]
    if s.empty:
        raise LookupError(f"no sftlf for {model} on Pangeo")
    lf = xr.open_zarr(s.zstore.iloc[0], storage_options={"token": "anon"})["sftlf"]
    return lf.sortby("lat").sel(lat=slice(*ERSST_LAT_BAND)).load()


def regional_table(ts, sftlf):
    """Model ts (K) -> wide table of regional seasonal means (C), like the ERSST table."""
    sst = (ts - 273.15).where(sftlf.reindex_like(ts, method="nearest") < 50)
    sst = np.maximum(sst, SEA_ICE_FLOOR).where(sst.notnull())
    return ersst.seasonal_table(sst)


# ----------------------------------------------------------------------------- driver
def fetch_model(model, runs, log=print):
    """runs: {experiment: [members]}. Appends to the model's cached table; skips cached runs."""
    CMIP6_DIR.mkdir(parents=True, exist_ok=True)
    path = CMIP6_DIR / f"{model}.csv"
    have = pd.read_csv(path) if path.exists() else pd.DataFrame(columns=["experiment", "member"])
    done = set(zip(have.experiment, have.member))
    cat = pangeo_catalog()
    sftlf = land_fraction(cat, model)
    new = []
    for exp, members in runs.items():
        for mem in members:
            if (exp, mem) in done:
                continue
            store = pangeo_store(cat, model, exp, mem)
            try:
                if store:
                    ts, src = read_pangeo(store), "pangeo"
                else:
                    files = esgf_files(model, exp, mem)
                    ts, src = (read_esgf(files), "esgf") if files else (None, None)
            except OSError as e:
                log(f"  {exp} {mem}: FAILED ({e})")
                continue
            if ts is None:
                log(f"  {exp} {mem}: not found")
                continue
            t = regional_table(ts, sftlf)
            t.insert(0, "member", mem)
            t.insert(0, "experiment", exp)
            new.append(t)
            log(f"  {exp} {mem}: {src}, {int(t.year.min())}-{int(t.year.max())}")
            pd.concat([have, *new]).to_csv(path, index=False, float_format="%.4f")  # checkpoint
    return pd.read_csv(path)


def load_model(model):
    return pd.read_csv(CMIP6_DIR / f"{model}.csv")
