"""All headline numbers in one place (used by the CLI report and the regression tests)."""
import numpy as np

from . import model as m
from .data import load


def key_results(source="rebuilt", y0=1980, nboot=0):
    sst, tc, roni = load(source)
    d = m.period(m.build(sst, tc), y0)
    t = d.year.values
    r = {}

    r["trend_RSST_dec"] = 10 * m.slope(d.RSST, t)
    r["trend_RN34_dec"] = 10 * m.slope(d.RN34, t)
    r["corr_raw"] = np.corrcoef(d.RSST, d.RN34)[0, 1]
    r["corr_detrended"] = np.corrcoef(m.detrend(d.RSST.values, t), m.detrend(d.RN34.values, t))[0, 1]

    for k in m.METRICS:
        a = m.attribute(d, k)
        r[k] = dict(beta=a.beta, se=a.fit.bse[1:3], trend_dec=10 * a.trend,
                    contrib_dec=10 * a.contrib, obs_dec=10 * a.obs, share=a.share)
    r["beta_RN34_alone"] = m.single_predictor_beta(d, "ACE", "RN34")
    r["mediation"] = m.mediation(d)

    variants = {
        "satl": m.build(sst, tc, ref="satl"),
        "JASO": m.build(sst, tc, season="JASO"),
        "trop30": m.build(sst, tc, trop="trop30"),
        "cpc_roni": m.build(sst, tc, roni=roni),
    }
    var_att = {k: m.attribute(m.period(v, y0), "ACE") for k, v in variants.items()}
    r["variants"] = {k: a.share for k, a in var_att.items()}
    r["variant_detail"] = {k: dict(beta=a.beta, se=a.fit.bse[1:3], trend_dec=10 * a.trend,
                                   contrib_dec=10 * a.contrib, obs_dec=10 * a.obs, share=a.share)
                           for k, a in var_att.items()}
    full = m.build(sst, tc)
    sy_att = {s: m.attribute(m.period(full, s), "ACE") for s in (1970, 1975, 1980, 1985)}
    r["start_year"] = {s: a.share for s, a in sy_att.items()}
    r["start_year_detail"] = {s: dict(beta=a.beta, se=a.fit.bse[1:3], trend_dec=10 * a.trend,
                                      share=a.share) for s, a in sy_att.items()}

    dr = m.period(m.build(sst, tc, roni=roni), y0)
    r["corr_RN34_RONI"] = np.corrcoef(d.set_index("year").RN34.loc[dr.year], dr.RN34)[0, 1]

    if nboot:
        r["bootstrap"] = {}
        for lab, dd in (("trop", d), ("satl", m.period(variants["satl"], y0))):
            for k in m.METRICS:
                c, ob = m.bootstrap(dd, k, nb=nboot)
                r["bootstrap"][(lab, k)] = dict(
                    contrib_dec=np.percentile(10 * c, [5, 50, 95], axis=0),
                    obs_dec=np.percentile(10 * ob, [5, 50, 95]),
                    p_rsst_gt_rn34=np.mean(c[:, 0] > c[:, 1]),
                    p_rn34_pos=np.mean(c[:, 1] > 0))
    return r


def format_report(r, source):
    pct = lambda s: f"{100 * s[0]:4.0f}% / {100 * s[1]:4.0f}%"
    L = [f"# Key results ({source} data, ASO, trop20, 1980-2025)", "",
         f"Trends: RSST {r['trend_RSST_dec']:+.3f} K/dec, RN34 {r['trend_RN34_dec']:+.3f} K/dec",
         f"corr(RSST, RN34): raw {r['corr_raw']:+.2f}, detrended {r['corr_detrended']:+.2f}",
         f"corr(RN34, CPC RONI): {r['corr_RN34_RONI']:.3f}", "",
         "| Metric | beta RSST | beta RN34 | obs ln trend/dec | RSST share | RN34 share |",
         "|---|---|---|---|---|---|"]
    for k in ["ACE", "HU", "MH", "TS"]:
        x = r[k]
        L.append(f"| {k} | {x['beta'][0]:.3f} | {x['beta'][1]:.3f} | {x['obs_dec']:.3f} | "
                 f"{100 * x['share'][0]:.0f}% | {100 * x['share'][1]:.0f}% |")
    md = r["mediation"]
    L += ["", f"RN34-only beta (ACE): {r['beta_RN34_alone']:.2f}/K",
          f"Mediation: gamma {md['gamma']:.2f}, {100 * md['frac_rsst_via_pacific']:.0f}% of RSST trend "
          f"via Pacific, Pacific total share {100 * md['pacific_share_total']:.0f}%", "",
          "ACE variants (RSST / RN34 share):"]
    L += [f"  {k:9s} {pct(v)}" for k, v in r["variants"].items()]
    L += ["ACE by start year (RSST / RN34 share):"]
    L += [f"  {k}-2025 {pct(v)}" for k, v in r["start_year"].items()]
    if "bootstrap" in r:
        L += ["", "Block bootstrap (5/50/95%, ln units per decade):"]
        for (lab, k), b in r["bootstrap"].items():
            c = b["contrib_dec"]
            L.append(f"  {lab:4s} {k:3s} RSST {np.round(c[:, 0], 3)} RN34 {np.round(c[:, 1], 3)} "
                     f"obs {np.round(b['obs_dec'], 3)} P(RSST>RN34)={b['p_rsst_gt_rn34']:.2f} "
                     f"P(RN34>0)={b['p_rn34_pos']:.2f}")
    return "\n".join(L)
