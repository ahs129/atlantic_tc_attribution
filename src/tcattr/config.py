"""Paths, data sources, and region definitions. Everything is relative to the repo root."""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DATA = ROOT / "data"
RAW = DATA / "raw"            # downloaded source files (not edited by hand)
PROCESSED = DATA / "processed"  # derived tables written by `tcattr fetch`
LEGACY = DATA / "legacy"      # frozen first-pass tables (Cowork sandbox), used as regression baseline
OUTPUTS = ROOT / "outputs"

# --- Sources (pinned) ---
HURDAT2_FILE = "hurdat2-1851-2025-092326.txt"
HURDAT2_URL = f"https://www.nhc.noaa.gov/data/hurdat/{HURDAT2_FILE}"
ERSST_OPENDAP = "https://psl.noaa.gov/thredds/dodsC/Datasets/noaa.ersst.v5/sst.mnmean.nc"
RONI_URL = "https://www.cpc.ncep.noaa.gov/data/indices/RONI.ascii.txt"
COBE2_OPENDAP = "https://psl.noaa.gov/thredds/dodsC/Datasets/COBE2/sst.mon.mean.nc"

YEARS = (1950, 2025)
ERSST_LAT_BAND = (-62, 62)

# Regions: (lat_min, lat_max, lon_min, lon_max[, mask]), lon in degrees east 0-360.
# lon_min > lon_max means the box wraps through the prime meridian. mask="atlantic" keeps only
# Atlantic-basin points (drops the East Pacific, Hudson Bay, and the Mediterranean).
REGIONS = {
    "mdr": (10, 20, 280, 340),
    "mdr2": (10, 25, 280, 340),
    "trop20": (-20, 20, 0, 360),
    "trop30": (-30, 30, 0, 360),
    "satl": (-20, 0, 330, 10),
    "n34": (-5, 5, 190, 240),
    # AMO-style indices
    "natl": (0, 60, 260, 360, "atlantic"),  # whole North Atlantic incl. Gulf of Mexico/Caribbean
    "satl60": (-60, 0, 290, 20, "atlantic"),  # mirror-image South Atlantic, 70W-20E
    "glob60": (-60, 60, 0, 360),            # Trenberth & Shea (2006) reference
}
SEASONS = {"ASO": (8, 9, 10), "JASO": (7, 8, 9, 10)}
