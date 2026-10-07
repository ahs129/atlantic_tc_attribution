"""Annual Atlantic TC metrics (ACE, TS, HU, MH) computed directly from HURDAT2."""
import numpy as np
import pandas as pd

TROPICAL = {"TS", "HU", "SS"}  # statuses that count toward ACE / named-storm status
SYNOPTIC = {"0000", "0600", "1200", "1800"}


def parse(path):
    """Return one row per HURDAT2 fix: storm id, season, time, status, vmax (kt)."""
    rows = []
    with open(path) as f:
        for line in f:
            parts = [p.strip() for p in line.split(",")]
            if parts[0][:2].isalpha():  # header line: AL011950, NAME, NROWS
                sid = parts[0]
                continue
            lat = float(parts[4][:-1]) * (1 if parts[4][-1] == "N" else -1)
            lon = float(parts[5][:-1]) * (-1 if parts[5][-1] == "W" else 1)
            rows.append((sid, int(sid[4:8]), parts[0], parts[1], parts[3], lat, lon,
                         int(parts[6])))
    return pd.DataFrame(rows, columns=["sid", "season", "date", "time", "status", "lat", "lon",
                                       "vmax"])


# Rough Atlantic/East Pacific divide along the Central American isthmus: (lat, lon) knots.
# Fixes west of this line are in the East Pacific (e.g. Bonnie 2022 after crossing Nicaragua).
_DIVIDE = np.array([(0, -77.0), (8.0, -77.5), (9.0, -79.5), (10.5, -84.5), (13.5, -88.0),
                    (15.0, -91.5), (16.0, -93.0), (18.0, -95.5), (20.0, -100.0), (35.0, -100.0)])


def in_atlantic(lat, lon):
    divide = np.interp(lat, _DIVIDE[:, 0], _DIVIDE[:, 1])
    return (lon >= divide) | (lat > _DIVIDE[-1, 0])


def annual(fixes, years=None, statuses=TROPICAL):
    """Annual ACE (1e4 kt^2) and counts of named storms, hurricanes, and major hurricanes.

    Storms are assigned to the season in their ID. Only Atlantic-basin fixes count.
    ACE sums vmax^2 at synoptic times while the system has a status in `statuses`
    at >= 34 kt; the same fixes define whether a storm counts as named.
    """
    atl = fixes[in_atlantic(fixes.lat.values, fixes.lon.values)]
    trop = atl[atl.status.isin(statuses) & (atl.vmax >= 34)]
    ace = (trop[trop.time.isin(SYNOPTIC)]
           .assign(a=lambda d: d.vmax.astype(float) ** 2 / 1e4)
           .groupby("season").a.sum())
    per_storm = trop.groupby(["season", "sid"]).agg(
        vmax=("vmax", "max"), hu=("status", lambda s: (s == "HU").any()))
    out = pd.DataFrame({
        "ACE": ace,
        "TS": per_storm.groupby("season").size(),
        "HU": per_storm[per_storm.hu].groupby("season").size(),
        "MH": per_storm[per_storm.hu & (per_storm.vmax >= 96)].groupby("season").size(),
    })
    if years is not None:
        out = out.reindex(range(years[0], years[1] + 1))
    out = out.fillna(0)
    out[["TS", "HU", "MH"]] = out[["TS", "HU", "MH"]].astype(int)
    return out.rename_axis("year").reset_index()
