"""Regression tests: the pipeline must reproduce the first-pass key results (CLAUDE.md).

`legacy` = the frozen first-pass tables: must match to the quoted precision.
`rebuilt` = tables rebuilt from HURDAT2/ERSSTv5/CPC: must stay close (HURDAT2 revisions shift
ACE slightly), and the rebuilt inputs must agree with the legacy inputs.
"""
import numpy as np
import pandas as pd
import pytest

from tcattr.analysis import key_results
from tcattr.config import LEGACY, PROCESSED


def _pct(x):
    return np.round(100 * np.asarray(x)).astype(int).tolist()


@pytest.fixture(scope="module")
def legacy():
    return key_results("legacy")


@pytest.fixture(scope="module")
def rebuilt():
    if not (PROCESSED / "atlantic_tc.csv").exists():
        pytest.skip("run `uv run tcattr fetch` first")
    return key_results("rebuilt")


def test_predictors(legacy):
    assert round(legacy["trend_RSST_dec"], 3) == 0.130
    assert round(legacy["trend_RN34_dec"], 3) == -0.141
    assert round(legacy["corr_raw"], 2) == -0.54
    assert round(legacy["corr_detrended"], 2) == -0.51
    assert round(legacy["corr_RN34_RONI"], 3) == 0.996


def test_ace(legacy):
    np.testing.assert_allclose(legacy["ACE"]["beta"], [1.047, -0.136], atol=5e-4)
    assert round(legacy["ACE"]["obs_dec"], 3) == 0.139
    assert _pct(legacy["ACE"]["share"]) == [97, 14]
    assert _pct(legacy["variants"]["satl"]) == [51, 34]
    assert round(legacy["beta_RN34_alone"], 2) == -0.31


def test_mediation(legacy):
    md = legacy["mediation"]
    assert round(md["gamma"], 2) == -0.17
    assert round(100 * md["frac_rsst_via_pacific"]) == 18
    assert round(100 * md["pacific_share_total"]) == 31


@pytest.mark.parametrize("metric,shares", [("HU", [109, 21]), ("MH", [62, 15]), ("TS", [48, 6])])
def test_other_metrics(legacy, metric, shares):
    assert _pct(legacy[metric]["share"]) == shares


def test_robustness(legacy):
    assert _pct(legacy["variants"]["JASO"]) == [76, 13]
    assert _pct(legacy["variants"]["trop30"]) == [87, 18]
    assert _pct(legacy["variants"]["cpc_roni"]) == [98, 13]
    assert _pct(legacy["start_year"][1970])[1] == 4
    assert _pct(legacy["start_year"][1985])[1] == 20


def test_rebuilt_inputs_match_legacy():
    if not (PROCESSED / "atlantic_tc.csv").exists():
        pytest.skip("run `uv run tcattr fetch` first")
    for f, tol in [("ersst5_seasonal", 1e-3), ("cpc_roni_aso", 1e-9)]:
        a, b = pd.read_csv(LEGACY / f"{f}.csv"), pd.read_csv(PROCESSED / f"{f}.csv")
        b = b.set_index("year").loc[a.year].reset_index()
        np.testing.assert_allclose(b[a.columns].values, a.values, atol=tol)
    # TC counts: identical since 1980; ACE within 3% (HURDAT2 revisions vs. the CSU table)
    a, b = pd.read_csv(LEGACY / "atlantic_tc.csv"), pd.read_csv(PROCESSED / "atlantic_tc.csv")
    a, b = a[a.year >= 1980].reset_index(drop=True), b[b.year >= 1980].reset_index(drop=True)
    assert (a[["TS", "HU", "MH"]] == b[["TS", "HU", "MH"]]).all().all()
    np.testing.assert_allclose(b.ACE, a.ACE, rtol=0.03)


def test_rebuilt_close_to_legacy(legacy, rebuilt):
    for k in ("ACE", "HU", "MH", "TS"):
        np.testing.assert_allclose(rebuilt[k]["share"], legacy[k]["share"], atol=0.02)
    np.testing.assert_allclose(rebuilt["variants"]["satl"], legacy["variants"]["satl"], atol=0.02)
    assert abs(rebuilt["mediation"]["pacific_share_total"] - 0.31) < 0.02


def test_decomposition(legacy, rebuilt):
    """Non-overlapping split: Atlantic net of Pacific + Pacific total + time term ~ observed."""
    x = legacy["decomposition"]["trop"]
    assert round(100 * x["pac_total"] / x["obs"]) == 31
    total = (x["atl_indep"] + x["pac_total"] + x["resid"]) / x["obs"]
    assert abs(total - 1) < 0.02
    # identity: the split re-partitions the joint contributions
    np.testing.assert_allclose(x["atl_indep"] + x["pac_total"], x["atl"] + x["pac_direct"])
    r = {k: round(100 * v / rebuilt["decomposition"]["trop"]["obs"])
         for k, v in rebuilt["decomposition"]["trop"].items() if k in ("atl_indep", "pac_total", "resid")}
    assert r == dict(atl_indep=80, pac_total=31, resid=-11)
    s = rebuilt["decomposition"]["satl60"]
    assert [round(100 * s[k] / s["obs"]) for k in ("atl_indep", "pac_total")] == [90, 30]


def test_alt_estimators_and_oos_pacific(rebuilt):
    np.testing.assert_allclose(rebuilt["alt_betas"]["trop"]["gamma_glm"], [1.15, -0.19], atol=0.006)
    np.testing.assert_allclose(rebuilt["alt_betas"]["trop"]["ols_log"], [1.17, -0.17], atol=0.006)
    op = rebuilt["oos_pacific"]
    assert round(op["beta_rn34_alone"], 2) == -0.12
    assert round(100 * op["share_total"]) == 12


def test_out_of_sample():
    """Fit 1950-79 -> predict 1980-2025, and the reverse (ACE, MDR - tropical mean)."""
    from tcattr import oos
    for source, fwd_obs, rev_obs in (("legacy", 0.139, -0.243), ("rebuilt", 0.140, -0.229)):
        if source == "rebuilt" and not (PROCESSED / "atlantic_tc.csv").exists():
            continue
        r = oos.run(source, nb=0, metrics=("ACE",), refs=("trop",))
        fwd, rev = r[("trop", "early->late", "ACE")], r[("trop", "late->early", "ACE")]
        assert round(10 * fwd["observed"], 3) == fwd_obs
        assert round(10 * rev["observed"], 3) == rev_obs
        assert 0.115 < 10 * fwd["predicted"] < 0.122
        assert -0.180 < 10 * rev["predicted"] < -0.170
