"""Split the observed RSST trend into forced (aerosol, GHG, natural) and internal parts.

1. Model RSST for each run, with hist-X spliced onto its ssp245-X continuation (same member).
2. Ensemble-mean forced responses x_aer, x_GHG, x_nat (anomalies over the fit period).
3. Scaling regression of observed RSST on the three: y = sum_i b_i x_i + noise, by
   - OLS, and
   - total least squares (TLS; Allen & Stott 2003): the ensemble means still contain internal noise
     with variance sigma^2 / n_i, which biases OLS toward zero. Scaling column i by sqrt(n_i) gives
     all columns (and y) the same noise variance, and TLS is then the appropriate estimator.
4. Forced part of the 1980-y1 RSST trend from forcing i = b_i x trend(x_i); internal = residual.
5. Uncertainty: moving-block bootstrap over years combined with resampling ensemble members.
6. Perfect-model check: treat each all-forcing (historical+ssp245) member as pseudo-observations;
   the scaling factors should scatter around 1 and the trend residuals measure internal variability.
"""
from dataclasses import dataclass, field

import numpy as np
import pandas as pd

from . import model as m

FORCINGS = ("aer", "GHG", "nat")
SPLICE = {"aer": ("hist-aer", "ssp245-aer"), "GHG": ("hist-GHG", "ssp245-GHG"),
          "nat": ("hist-nat", "ssp245-nat"), "all": ("historical", "ssp245")}


def rsst(tab, atl="mdr", ref="trop", trop="trop20", season="ASO"):
    r = trop if ref == "trop" else ref
    return tab[f"{atl}_{season}"] - tab[f"{r}_{season}"]


def run_matrix(mtab, forcing, period, index, members=None):
    """Years x members array of model RSST for one forcing, spliced across the two experiments.
    Members lacking full coverage of `period` are dropped."""
    hist, ext = SPLICE[forcing]
    t = mtab[mtab.experiment.isin([hist, ext])].copy()
    t["RSST"] = rsst(t, **index)
    w = t.pivot_table(index="year", columns="member", values="RSST")
    w = w.loc[period[0]:period[1]]
    w = w.loc[:, w.notna().all()]
    if members is not None:
        w = w[[c for c in w.columns if c in members]]
    return w


@dataclass
class Fit:
    beta_ols: np.ndarray
    beta_tls: np.ndarray
    n: dict
    years: np.ndarray
    x: pd.DataFrame          # ensemble means (anomalies), columns = FORCINGS
    y: pd.Series             # observed RSST anomaly
    trend_window: tuple
    obs_trend: float         # K/decade
    x_trend: np.ndarray      # K/decade, per forcing
    boot: dict = field(default_factory=dict)

    def contrib(self, which="tls"):
        b = self.beta_tls if which == "tls" else self.beta_ols
        return b * self.x_trend


def tls(X, y):
    Z = np.column_stack([X, y])
    v = np.linalg.svd(Z, full_matrices=False)[2][-1]
    return -v[:-1] / v[-1]


def scale_fit(y, x, n):
    """y: obs anomaly (T,), x: ensemble means (T,k), n: members per forcing (k,).
    Returns (beta_ols, beta_tls)."""
    yc, xc = y - y.mean(), x - x.mean(0)
    b_ols = np.linalg.lstsq(xc, yc, rcond=None)[0]
    s = np.sqrt(np.asarray(n, float))
    b_tls = tls(xc * s, yc) * s
    return b_ols, b_tls


def fit(obs_sst, mtab, index, period, trend_window=(1980, None), members=None, nb=1000,
        L=5, seed=0):
    """index: dict(atl=..., ref=...). members: optional {forcing: [member ids]}."""
    y_all = pd.Series(rsst(obs_sst, **index).values, index=obs_sst.year).loc[period[0]:period[1]]
    W = {f: run_matrix(mtab, f, period, index, None if members is None else members.get(f))
         for f in FORCINGS}
    years = y_all.index.values
    for f in FORCINGS:
        W[f] = W[f].reindex(years)
    x = pd.DataFrame({f: W[f].mean(1) for f in FORCINGS}, index=years)
    n = {f: W[f].shape[1] for f in FORCINGS}
    y = y_all - y_all.mean()
    x = x - x.mean()
    b_ols, b_tls = scale_fit(y.values, x.values, [n[f] for f in FORCINGS])

    tw = (trend_window[0], trend_window[1] or period[1])
    sel = (years >= tw[0]) & (years <= tw[1])
    slope = lambda v: 10 * m.slope(np.asarray(v)[sel], years[sel])
    res = Fit(b_ols, b_tls, n, years, x, y, tw, slope(y.values),
              np.array([slope(x[f]) for f in FORCINGS]))

    if nb:
        rng = np.random.default_rng(seed)
        out = {k: [] for k in ("b_ols", "b_tls", "c_ols", "c_tls", "obs")}
        T = len(years)
        for _ in range(nb):
            # resample members for each forcing's ensemble mean, then years in blocks
            xb = np.column_stack([W[f].values[:, rng.integers(0, n[f], n[f])].mean(1)
                                  for f in FORCINGS])
            idx = m.block_indices(rng, T, L)
            bo, bt = scale_fit(y.values[idx], xb[idx], [n[f] for f in FORCINGS])
            xt = np.array([slope(xb[:, i]) for i in range(3)])
            # trend of obs and contributions evaluated on the full (unresampled) years, with the
            # resampled member means; the block bootstrap enters through the scaling factors
            out["b_ols"].append(bo); out["b_tls"].append(bt)
            out["c_ols"].append(bo * xt); out["c_tls"].append(bt * xt)
        res.boot = {k: np.array(v) for k, v in out.items() if v}
    return res


def perfect_model(mtab, index, period, trend_window=(1980, None)):
    """Each all-forcing member as pseudo-obs, regressed on the single-forcing ensemble means
    (which are independent runs). Returns per-member scaling factors and internal trends."""
    W = {f: run_matrix(mtab, f, period, index) for f in FORCINGS}
    years = W["aer"].index.values
    allf = run_matrix(mtab, "all", period, index).reindex(years)
    x = np.column_stack([W[f].reindex(years).mean(1) for f in FORCINGS])
    n = [W[f].shape[1] for f in FORCINGS]
    tw = (trend_window[0], trend_window[1] or period[1])
    sel = (years >= tw[0]) & (years <= tw[1])
    slope = lambda v: 10 * m.slope(np.asarray(v)[sel], years[sel])
    rows = []
    ens_mean_trend = slope(allf.mean(1))
    for mem in allf.columns:
        yv = allf[mem].values
        bo, bt = scale_fit(yv, x, n)
        rows.append(dict(member=mem, **{f"tls_{f}": bt[i] for i, f in enumerate(FORCINGS)},
                         **{f"ols_{f}": bo[i] for i, f in enumerate(FORCINGS)},
                         trend=slope(yv), internal_trend=slope(yv) - ens_mean_trend))
    pm = pd.DataFrame(rows)
    sum_single = sum(slope(W[f].reindex(years).mean(1)) for f in FORCINGS)
    return pm, dict(all_forcing_trend=ens_mean_trend, sum_single_trends=sum_single,
                    n_all=allf.shape[1])


# ----------------------------------------------------------------------------- report
INDICES = {"MDR − tropical mean": dict(atl="mdr", ref="trop"),
           "MDR − S. Atlantic 0–60S": dict(atl="mdr", ref="satl60")}
PERIODS = {"1950–2025 (members with 2021–25 extensions)": (1950, 2025),
           "1950–2020 (all hist-* members)": (1950, 2020)}


def run_all(model, source="rebuilt", nb=1000):
    from . import cmip6
    from .data import load
    sst, tc, _ = load(source)
    mtab = cmip6.load_model(model)
    results = []
    for plab, period in PERIODS.items():
        for ilab, index in INDICES.items():
            f = fit(sst, mtab, index, period, nb=nb)
            pm, add = perfect_model(mtab, index, period)
            d = m.period(m.build(sst, tc, **index), 1980, period[1])
            a = m.attribute(d, "ACE")
            # residual variability check: obs residual vs model member deviations from the mean
            resid = f.y.values - f.x.values @ f.beta_tls
            W = run_matrix(mtab, "all", period, index)
            dev = (W.sub(W.mean(1), axis=0)).values.ravel()
            raw = raw_trends(sst, mtab, index, period)
            results.append(dict(period_label=plab, period=period, index_label=ilab, index=index, raw=raw,
                                fit=f, pm=pm, add=add, beta_rsst=a.beta[0],
                                ace_obs=10 * a.obs, resid_sd=resid.std(ddof=4),
                                model_sd=np.nanstd(dev) * np.sqrt(W.shape[1] / (W.shape[1] - 1))))
    return results


def format_report(results, model):
    q = lambda a: np.percentile(a, [5, 95], axis=0)
    fm = lambda v: f"{v:+.3f}".replace("-", "−")
    L = [f"# Forced/internal split of the RSST trend: {model}", "",
         "Observed ERSSTv5 RSST (ASO) regressed on the model's ensemble-mean responses to aerosol (aer),",
         "greenhouse-gas (GHG) and natural (nat) forcing; TLS is the primary estimator, OLS for comparison.",
         "Contribution = scaling factor × model forced trend over the trend window. Internal = observed",
         "trend − sum of forced contributions. Brackets: 5–95% (block bootstrap over years × member",
         "resampling). ACE share = β_RSST (observed, same index and window) × contribution / observed",
         "ln(ACE) trend.", "",
         "**Caution (CanESM5):** the scaled (TLS) split below is not reliable. The perfect-model test",
         "fails (scaling factors far from 1 when the model's own runs are the pseudo-observations),",
         "because the forced signals in relative SST are small compared with internal variability and",
         "resemble each other in time. The unscaled model trends in the first table are the robust result.", "",
         "## Unscaled model forced trends vs observed (K/decade; 5–95% = single members)", "",
         "| Index | Window | Observed | Aerosol | GHG | Natural | Sum of three | All forcings |",
         "|---|---|---|---|---|---|---|---|"]
    for r in results:
        rt = r["raw"]
        cell = lambda k: (f"{fm(rt[k]['mean'])} [{fm(rt[k]['lo'])}, {fm(rt[k]['hi'])}]")
        L.append(f"| {r['index_label']} | 1980–{r['period'][1]} | {fm(rt['obs']['mean'])} | "
                 f"{cell('aer')} | {cell('GHG')} | {cell('nat')} | "
                 f"{fm(sum(rt[k]['mean'] for k in FORCINGS))} | {cell('all')} |")
    L += [""]
    for r in results:
        f, pm, add = r["fit"], r["pm"], r["add"]
        c = f.contrib("tls"); bt = q(f.boot["b_tls"]); ct = q(f.boot["c_tls"])
        bo = q(f.boot["b_ols"])
        internal = f.obs_trend - c.sum()
        int_ci = np.percentile(f.obs_trend - f.boot["c_tls"].sum(1), [5, 95])
        L += [f"## {r['index_label']}, fit {r['period_label']}", "",
              f"Members: aer {f.n['aer']}, GHG {f.n['GHG']}, nat {f.n['nat']}. Trend window "
              f"{f.trend_window[0]}–{f.trend_window[1]}. Observed RSST trend {fm(f.obs_trend)} K/decade.",
              "",
              "| Forcing | Scaling TLS [5–95%] | Scaling OLS [5–95%] | Model forced trend (K/dec) | "
              "Contribution (K/dec) [5–95%] | Share of RSST trend | Share of ACE trend |",
              "|---|---|---|---|---|---|---|"]
        for i, fo in enumerate(FORCINGS):
            L.append(f"| {fo} | {f.beta_tls[i]:.2f} [{bt[0, i]:.2f}, {bt[1, i]:.2f}] | "
                     f"{f.beta_ols[i]:.2f} [{bo[0, i]:.2f}, {bo[1, i]:.2f}] | {fm(f.x_trend[i])} | "
                     f"{fm(c[i])} [{fm(ct[0, i])}, {fm(ct[1, i])}] | {100 * c[i] / f.obs_trend:.0f}% | "
                     f"{100 * r['beta_rsst'] * c[i] / r['ace_obs']:.0f}% |")
        L.append(f"| internal (residual) | | | | {fm(internal)} [{fm(int_ci[0])}, {fm(int_ci[1])}] | "
                 f"{100 * internal / f.obs_trend:.0f}% | "
                 f"{100 * r['beta_rsst'] * internal / r['ace_obs']:.0f}% |")
        sd_int = pm.internal_trend.std(ddof=1)
        L += ["",
              f"- Observed ACE (1980–{f.trend_window[1]}): ln trend {fm(r['ace_obs'])}/decade; "
              f"β_RSST = {r['beta_rsst']:.2f}/K.",
              f"- Perfect-model check ({add['n_all']} all-forcing members as pseudo-obs): TLS scaling "
              + ", ".join(f"{fo} median {pm[f'tls_{fo}'].median():.2f} "
                          f"[{pm[f'tls_{fo}'].quantile(.05):.2f}, {pm[f'tls_{fo}'].quantile(.95):.2f}]"
                          for fo in FORCINGS) + ".",
              f"- Internal variability of the {f.trend_window[0]}–{f.trend_window[1]} RSST trend in "
              f"the model (SD across all-forcing members): {sd_int:.3f} K/decade "
              f"(observed internal residual {fm(internal)} = {internal / sd_int:+.1f} SD).",
              f"- Additivity: all-forcing ensemble trend {fm(add['all_forcing_trend'])} vs sum of "
              f"single-forcing trends {fm(add['sum_single_trends'])} K/decade.",
              f"- Year-to-year noise: observed residual SD {r['resid_sd']:.3f} K vs model internal "
              f"SD {r['model_sd']:.3f} K (TLS assumes these are similar).", ""]
    return "\n".join(L)


COLORS = {"aer": "#2a78d6", "GHG": "#eb6834", "nat": "#1baf7a", "all": "#52514e",
          "obs": "#0b0b0b"}
LABELS = {"aer": "Aerosol only", "GHG": "GHG only", "nat": "Natural only",
          "all": "All forcings", "obs": "Observed"}


def raw_trends(obs_sst, mtab, index, period, window=(1980, None)):
    """Unscaled model forced trends (ensemble mean and member 5-95%) vs observed, K/decade."""
    w1 = window[1] or period[1]
    yrs = np.arange(window[0], w1 + 1)
    tr = lambda v: 10 * m.slope(np.asarray(v), yrs)
    obs = pd.Series(rsst(obs_sst, **index).values, index=obs_sst.year).loc[window[0]:w1]
    out = {"obs": dict(mean=tr(obs.values), lo=np.nan, hi=np.nan, n=1)}
    for f in (*FORCINGS, "all"):
        W = run_matrix(mtab, f, period, index).loc[window[0]:w1]
        t = np.array([tr(W[c].values) for c in W.columns])
        out[f] = dict(mean=tr(W.mean(1).values), lo=np.percentile(t, 5), hi=np.percentile(t, 95),
                      n=len(t))
    return out


def figure(obs_sst, mtab, path, model, period=(1950, 2025)):
    """Left: observed RSST vs unscaled model ensemble-mean responses (5-yr running means), with the
    5-95% range of single all-forcing members. Right: 1980-end trends, whiskers = 5-95% of single
    members (what one realization of internal variability can do)."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    fig, axes = plt.subplots(len(INDICES), 2, figsize=(12.5, 4.2 * len(INDICES)),
                             gridspec_kw={"width_ratios": [2.2, 1]})
    sm = lambda v: pd.Series(v).rolling(5, center=True, min_periods=3).mean().values
    for row, (ilab, index) in zip(axes, INDICES.items()):
        a = row[0]
        y = pd.Series(rsst(obs_sst, **index).values, index=obs_sst.year).loc[period[0]:period[1]]
        yrs = y.index.values
        ref = lambda v: v - np.nanmean(v[: 30])  # anomalies relative to 1950-79
        Wall = run_matrix(mtab, "all", period, index).reindex(yrs)
        band = Wall.apply(lambda c: sm(ref(c.values)))
        a.fill_between(yrs, band.quantile(.05, axis=1), band.quantile(.95, axis=1),
                       color="#e4e3df", lw=0, label="All forcings: single members, 5–95%")
        a.plot(yrs, ref(y.values), color=COLORS["obs"], lw=0.8, alpha=0.35)
        a.plot(yrs, sm(ref(y.values)), color=COLORS["obs"], lw=2.2, label="Observed (5-yr mean)")
        a.plot(yrs, sm(ref(Wall.mean(1).values)), color=COLORS["all"], lw=2, ls="--",
               label="All forcings, ensemble mean")
        for f in FORCINGS:
            W = run_matrix(mtab, f, period, index).reindex(yrs)
            a.plot(yrs, sm(ref(W.mean(1).values)), color=COLORS[f], lw=2,
                   label=f"{LABELS[f]}, ensemble mean")
        a.axhline(0, color="#d5d4cf", lw=0.8, zorder=0)
        a.set_ylabel("ASO RSST anomaly vs 1950–79 (K)")
        a.set_title(f"{ilab}: observed vs {model} (unscaled)", fontsize=11, loc="left")
        a.legend(fontsize=8, ncol=2, frameon=False, loc="upper left")
        b = row[1]
        rt = raw_trends(obs_sst, mtab, index, period)
        keys = ["aer", "GHG", "nat", "all", "obs"]
        xs = np.arange(len(keys))
        vals = np.array([rt[k]["mean"] for k in keys])
        b.bar(xs, vals, color=[COLORS[k] for k in keys], width=0.7, edgecolor="white", lw=2)
        lo = np.array([rt[k]["lo"] for k in keys[:-1]]); hi = np.array([rt[k]["hi"] for k in keys[:-1]])
        b.errorbar(xs[:-1], vals[:-1], yerr=[vals[:-1] - lo, hi - vals[:-1]], fmt="none",
                   ecolor="#52514e", capsize=3, lw=1)
        b.axhline(0, color="#52514e", lw=0.8)
        b.set_xticks(xs, [LABELS[k] for k in keys], fontsize=8, rotation=25, ha="right")
        b.set_ylabel(f"RSST trend 1980–{period[1]} (K/decade)")
        b.set_title("Trends; whiskers = single-member 5–95%", fontsize=11, loc="left")
        b.grid(axis="y", color="#ecebe7", lw=0.8)
        b.set_axisbelow(True)
        for ax in row:
            for sp in ("top", "right"):
                ax.spines[sp].set_visible(False)
    fig.tight_layout()
    path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(path, dpi=150)
    plt.close(fig)
    return path
