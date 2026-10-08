"""TLS scaling regression: recovers known scaling factors when the regressors are noisy
ensemble means (where OLS is biased toward zero)."""
import numpy as np

from tcattr.forced import scale_fit


def test_tls_recovers_scaling_factors():
    rng = np.random.default_rng(1)
    T, sigma, n = 76, 0.15, np.array([3, 3, 3])
    t = np.arange(T)
    signals = np.column_stack([-0.004 * t + 0.3 * np.sin(t / 9),       # aerosol-like
                               0.006 * t + 0.05 * np.sin(t / 5),        # GHG-like
                               0.2 * np.sin(t / 3.3) * np.exp(-t / 60)])  # natural-like
    true = np.array([0.8, 0.6, 1.0])
    est_tls, est_ols = [], []
    for _ in range(400):
        y = signals @ true + sigma * rng.standard_normal(T)
        x = signals + sigma / np.sqrt(n) * rng.standard_normal((T, 3))
        b_ols, b_tls = scale_fit(y, x, n)
        est_tls.append(b_tls); est_ols.append(b_ols)
    med_tls, med_ols = np.median(est_tls, 0), np.median(est_ols, 0)
    assert np.all(np.abs(med_tls - true) < 0.1)
    assert np.abs(med_tls - true).sum() < np.abs(med_ols - true).sum()
