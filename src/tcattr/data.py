"""Load the analysis tables from either the rebuilt (data/processed) or legacy (data/legacy) set."""
import pandas as pd

from .config import LEGACY, PROCESSED

SOURCES = {"rebuilt": PROCESSED, "legacy": LEGACY}


def load(source="rebuilt"):
    base = SOURCES[source]
    files = {k: base / f"{k}.csv" for k in ("ersst5_seasonal", "atlantic_tc", "cpc_roni_aso")}
    missing = [str(p) for p in files.values() if not p.exists()]
    if missing:
        raise FileNotFoundError(f"Missing {missing}; run `uv run tcattr fetch` first.")
    return (pd.read_csv(files["ersst5_seasonal"]), pd.read_csv(files["atlantic_tc"]),
            pd.read_csv(files["cpc_roni_aso"]))
