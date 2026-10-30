"""Predictors, GLM sensitivities, trend attribution, mediation, and block bootstrap."""
from dataclasses import dataclass

import numpy as np
import pandas as pd
import statsmodels.api as sm

METRICS = ["ACE", "TS", "HU", "MH"]


def build(sst, tc, season="ASO", trop="trop20", ref="trop", roni=None, atl="mdr"):
    """Predictor table: RSST = `atl` region minus `ref` region ("trop" = the tropical mean
    `trop`), RN34 = Nino3.4 - tropical mean.

    If `roni` is given, CPC RONI replaces RN34 (years without RONI are dropped).
    """
    df = sst.merge(tc, on="year")
    base = df[f"{trop if ref == 'trop' else ref}_{season}"]
    d = pd.DataFrame({"year": df.year,
                      "RSST": df[f"{atl}_{season}"] - base,
                      "RN34": df[f"n34_{season}"] - df[f"{trop}_{season}"]})
    for k in METRICS:
        d[k] = df[k]
    if roni is not None:
        d = d.merge(roni.rename(columns={roni.columns[1]: "RONI"}), on="year")
        d["RN34"] = d.pop("RONI")
    return d


def period(d, y0=1980, y1=2100):
    return d[(d.year >= y0) & (d.year <= y1)].reset_index(drop=True)


def slope(v, t):
    """OLS linear trend (per year)."""
    return np.polyfit(np.asarray(t, float), np.asarray(v, float), 1)[0]


def detrend(v, t):
    t = np.asarray(t, float)
    return np.asarray(v, float) - np.polyval(np.polyfit(t, v, 1), t)


def glm(X, y, quasi=True):
    """Log-link Poisson GLM with intercept. quasi=True estimates the dispersion (Pearson X2/df),
    which leaves coefficients unchanged and only rescales standard errors (needed for ACE,
    which is not a count)."""
    res = sm.GLM(np.asarray(y, float), sm.add_constant(np.asarray(X, float), has_constant="add"),
                 family=sm.families.Poisson()).fit(scale="X2" if quasi else 1.0)
    return res


@dataclass
class Attribution:
    beta: np.ndarray      # dlnY/dK for [RSST, RN34], from fit with a time term
    trend: np.ndarray     # predictor trends, K/yr
    contrib: np.ndarray   # beta * trend, ln units / yr
    obs: float            # observed ln(Y) trend from Poisson-on-year, per yr
    fit: object = None

    @property
    def share(self):
        return self.contrib / self.obs


def attribute(d, resp, predictors=("RSST", "RN34"), with_time=True):
    """Sensitivities from a GLM of `resp` on predictors (+ centered year); contributions are
    sensitivity x predictor trend, compared with the Poisson trend of `resp` on year."""
    t = d.year.values.astype(float)
    tc = t - t.mean()
    X = d[list(predictors)].values
    y = d[resp].values.astype(float)
    fit = glm(np.column_stack([X, tc]) if with_time else X, y)
    beta = fit.params[1:1 + len(predictors)]
    obs = glm(tc[:, None], y).params[1]
    trend = np.array([slope(d[p], t) for p in predictors])
    return Attribution(beta, trend, beta * trend, obs, fit)


def single_predictor_beta(d, resp, pred):
    t = d.year.values.astype(float)
    return glm(np.column_stack([d[pred].values, t - t.mean()]), d[resp].values).params[1]


def mediation(d, resp="ACE"):
    """Detrended OLS of RSST on RN34 (gamma); the part of the RSST trend implied by the RN34
    trend (gamma * RN34 trend) is credited to the Pacific."""
    x = decompose(d, resp)
    return dict(gamma=x["gamma"], frac_rsst_via_pacific=x["frac_rsst_via_pacific"],
                pacific_share_total=x["pac_total"] / x["obs"])


def decompose(d, resp="ACE"):
    """Non-overlapping split of the ln(resp) trend (per yr):

        atl_indep = beta_A * (RSST trend - gamma * RN34 trend)   Atlantic, net of the Pacific
        pac_total = (beta_P + beta_A * gamma) * RN34 trend       Pacific, direct + via RSST
        resid     = delta                                        fitted linear time term

    atl_indep + pac_total = beta_A * RSST trend + beta_P * RN34 trend, and adding the time term
    approximately recovers the observed (Poisson-on-year) trend `obs`.
    """
    t = d.year.values.astype(float)
    a = attribute(d, resp)
    gamma = sm.OLS(detrend(d.RSST.values, t),
                   sm.add_constant(detrend(d.RN34.values, t))).fit().params[1]
    rsst_via_pac = gamma * a.trend[1]
    return dict(obs=a.obs, atl=a.contrib[0], pac_direct=a.contrib[1], gamma=gamma,
                frac_rsst_via_pacific=rsst_via_pac / a.trend[0],
                atl_indep=a.beta[0] * (a.trend[0] - rsst_via_pac),
                pac_total=a.contrib[1] + a.beta[0] * rsst_via_pac,
                resid=a.fit.params[3])


DECOMP_KEYS = ("atl_indep", "pac_total", "pac_direct", "resid")


def bootstrap_decomposition(d, resp="ACE", nb=2000, L=5, seed=0):
    """Moving-block bootstrap of `decompose`. Returns (nb x 4) components in DECOMP_KEYS order
    and the (nb,) observed trends, all per yr."""
    rng = np.random.default_rng(seed)
    comp, obs = [], []
    for _ in range(nb):
        try:
            x = decompose(d.iloc[block_indices(rng, len(d), L)], resp)
        except (np.linalg.LinAlgError, ValueError):
            continue
        comp.append([x[k] for k in DECOMP_KEYS])
        obs.append(x["obs"])
    return np.array(comp), np.array(obs)


def alt_betas(d, resp="ACE"):
    """[RSST, RN34] sensitivities from estimators other than quasi-Poisson: a Gamma GLM with a
    log link, and OLS on ln(resp) (both with the time term)."""
    t = d.year.values.astype(float)
    X = sm.add_constant(np.column_stack([d.RSST, d.RN34, t - t.mean()]))
    y = d[resp].values.astype(float)
    gam = sm.GLM(y, X, family=sm.families.Gamma(sm.families.links.Log())).fit(scale="X2")
    ols = sm.OLS(np.log(y), X).fit()
    return dict(gamma_glm=gam.params[1:3], ols_log=ols.params[1:3])


def block_indices(rng, n, L):
    starts = rng.integers(0, n - L + 1, int(np.ceil(n / L)))
    return np.concatenate([np.arange(s, s + L) for s in starts])[:n]


def bootstrap(d, resp, nb=2000, L=5, seed=0):
    """Moving-block bootstrap over years (rows keep their year). Returns contributions
    (nb x 2, per yr) and observed trends (nb,)."""
    rng = np.random.default_rng(seed)
    contrib, obs = [], []
    for _ in range(nb):
        dd = d.iloc[block_indices(rng, len(d), L)]
        try:
            a = attribute(dd, resp)
        except (np.linalg.LinAlgError, ValueError):
            continue
        contrib.append(a.contrib)
        obs.append(a.obs)
    return np.array(contrib), np.array(obs)


def out_of_sample(d_fit, d_pred, resp, nb=2000, L=5, seed=0):
    """Fit sensitivities on `d_fit`, multiply by predictor trends in `d_pred`, and compare the
    predicted ln(resp) trend with the trend observed in `d_pred`. Uncertainty: independent
    block bootstraps of the fit period (sensitivities) and the prediction period (trends)."""
    fit = attribute(d_fit, resp)
    tgt = attribute(d_pred, resp)
    pred = fit.beta * tgt.trend
    out = dict(beta_fit=fit.beta, beta_fit_se=fit.fit.bse[1:3], beta_pred_period=tgt.beta, trend=tgt.trend,
               contrib=pred, predicted=pred.sum(), observed=tgt.obs,
               in_sample=tgt.contrib.sum())
    if nb:
        rng = np.random.default_rng(seed)
        bb, tt, oo = [], [], []
        while len(bb) < nb:
            try:
                b = attribute(d_fit.iloc[block_indices(rng, len(d_fit), L)], resp).beta
                p = d_pred.iloc[block_indices(rng, len(d_pred), L)]
                a = attribute(p, resp)
            except (np.linalg.LinAlgError, ValueError):
                continue
            bb.append(b); tt.append(a.trend); oo.append(a.obs)
        bb, tt, oo = map(np.array, (bb, tt, oo))
        pp = (bb * tt).sum(1)
        out.update(beta_fit_ci=np.percentile(bb, [5, 95], axis=0),
                   predicted_ci=np.percentile(pp, [5, 95]),
                   observed_ci=np.percentile(oo, [5, 95]),
                   diff_ci=np.percentile(pp - oo, [5, 95]))
    return out
