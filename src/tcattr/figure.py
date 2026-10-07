"""Time series + attributed-vs-observed ACE trend figure (port of the first-pass fig.py)."""
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from . import model as m
from .data import load


def make(path, source="rebuilt", nboot=2000):
    sst, tc, _ = load(source)
    d80 = m.period(m.build(sst, tc))
    ds = m.period(m.build(sst, tc, ref="satl"))
    t = d80.year.values

    fig, ax = plt.subplots(1, 2, figsize=(13, 4.6), gridspec_kw={"width_ratios": [1.5, 1]})
    a = ax[0]
    a.bar(t, d80.ACE, color="0.8", label="ACE")
    a.set_ylabel("ACE (10$^4$ kt$^2$)")
    a2 = a.twinx()
    a2.plot(t, d80.RSST - d80.RSST.mean(), "r-o", ms=3, label="MDR − tropical mean SST")
    a2.plot(t, d80.RN34 - d80.RN34.mean(), "b-s", ms=3, label="Niño3.4 − tropical mean SST")
    for v, c in [(d80.RSST, "r"), (d80.RN34, "b")]:
        p = np.polyfit(t, v - v.mean(), 1)
        a2.plot(t, np.polyval(p, t), c + "--", lw=1)
    a2.set_ylabel("ASO SST anomaly (K)")
    a2.legend(loc="upper left", fontsize=8)
    a.set_title("Atlantic ACE and relative SST predictors (ASO, ERSSTv5)")

    a = ax[1]
    for xs, (lab, dd) in zip((0, 4), [("MDR−trop. mean", d80), ("MDR−S. Atlantic", ds)]):
        c, ob = m.bootstrap(dd, "ACE", nb=nboot)
        att = m.attribute(dd, "ACE")
        vals = [att.contrib[0], att.contrib[1], att.obs]
        samples = [c[:, 0], c[:, 1], ob]
        for i, (v, s, col) in enumerate(zip(vals, samples, "rbk")):
            lo, hi = np.percentile(s, [5, 95])
            a.bar(xs + i, 1000 * v, color=col, alpha=0.7)
            a.errorbar(xs + i, 1000 * v, yerr=[[1000 * (v - lo)], [1000 * (hi - v)]], color="k",
                       capsize=3)
        a.text(xs + 1, -9, lab, ha="center", fontsize=9)
    a.set_xticks([0, 1, 2, 4, 5, 6])
    a.set_xticklabels(["Atl. rel.\nSST", "Pacific\n(RN34)", "Observed"] * 2, fontsize=8)
    a.axhline(0, color="k", lw=0.5)
    a.set_ylabel("Trend in ln(ACE), % per decade")
    a.set_title("Attributed vs. observed ACE trend, 1980–2025\n(5–95% block bootstrap)")
    a.set_ylim(-12, 32)
    plt.tight_layout()
    path.parent.mkdir(parents=True, exist_ok=True)
    plt.savefig(path, dpi=150)
    plt.close(fig)
    return path
