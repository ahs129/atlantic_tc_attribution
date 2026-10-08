"""Load the analysis tables.

Sources: "rebuilt" (data/processed, ERSSTv5), "hadisst" (data/processed, HadISST1.1 in place of
ERSSTv5; TC and RONI tables are the same), "cobe" (same, with COBE-SST2), "legacy" (data/legacy, frozen first pass)."""
import pandas as pd

from .config import LEGACY, PROCESSED

SOURCES = {"rebuilt": PROCESSED, "hadisst": PROCESSED, "cobe": PROCESSED, "legacy": LEGACY}
SST_FILE = {"rebuilt": "ersst5_seasonal", "hadisst": "hadisst_seasonal", "cobe": "cobe2_seasonal",
            "legacy": "ersst5_seasonal"}


def load(source="rebuilt"):
    base = SOURCES[source]
    files = {k: base / f"{k}.csv" for k in (SST_FILE[source], "atlantic_tc", "cpc_roni_aso")}
    missing = [str(p) for p in files.values() if not p.exists()]
    if missing:
        raise FileNotFoundError(f"Missing {missing}; run `uv run tcattr fetch` first.")
    return (pd.read_csv(files[SST_FILE[source]]), pd.read_csv(files["atlantic_tc"]),
            pd.read_csv(files["cpc_roni_aso"]))
