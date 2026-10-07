"""CPC Relative Oceanic Nino Index (RONI), seasonal values."""
import pandas as pd


def parse(path, season="ASO"):
    df = pd.read_csv(path, sep=r"\s+")
    df = df[df.SEAS == season]
    return pd.DataFrame({"year": df.YR.astype(int).values, f"RONI_{season}": df.ANOM.values})
