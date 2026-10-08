# Forced/internal split of the RSST trend: CanESM5

Observed ERSSTv5 RSST (ASO) regressed on the model's ensemble-mean responses to aerosol (aer),
greenhouse-gas (GHG) and natural (nat) forcing; TLS is the primary estimator, OLS for comparison.
Contribution = scaling factor × model forced trend over the trend window. Internal = observed
trend − sum of forced contributions. Brackets: 5–95% (block bootstrap over years × member
resampling). ACE share = β_RSST (observed, same index and window) × contribution / observed
ln(ACE) trend.

**Caution (CanESM5):** the scaled (TLS) split below is not reliable. The perfect-model test
fails (scaling factors far from 1 when the model's own runs are the pseudo-observations),
because the forced signals in relative SST are small compared with internal variability and
resemble each other in time. The unscaled model trends in the first table are the robust result.

## Unscaled model forced trends vs observed (K/decade; 5–95% = single members)

| Index | Window | Observed | Aerosol | GHG | Natural | Sum of three | All forcings |
|---|---|---|---|---|---|---|---|
| MDR − tropical mean | 1980–2025 | +0.130 | +0.040 [−0.033, +0.096] | −0.014 [−0.071, +0.033] | +0.015 [−0.026, +0.055] | +0.041 | +0.057 [+0.006, +0.107] |
| MDR − S. Atlantic 0–60S | 1980–2025 | +0.164 | +0.042 [−0.018, +0.099] | +0.038 [−0.013, +0.085] | +0.015 [−0.045, +0.069] | +0.095 | +0.140 [+0.081, +0.191] |
| MDR − tropical mean | 1980–2020 | +0.111 | +0.034 [−0.034, +0.099] | −0.008 [−0.067, +0.072] | +0.023 [−0.035, +0.073] | +0.049 | +0.052 [+0.007, +0.115] |
| MDR − S. Atlantic 0–60S | 1980–2020 | +0.160 | +0.032 [−0.061, +0.110] | +0.049 [−0.016, +0.124] | +0.030 [−0.069, +0.101] | +0.111 | +0.126 [+0.052, +0.216] |

## MDR − tropical mean, fit 1950–2025 (members with 2021–25 extensions)

Members: aer 10, GHG 10, nat 10. Trend window 1980–2025. Observed RSST trend +0.130 K/decade.

| Forcing | Scaling TLS [5–95%] | Scaling OLS [5–95%] | Model forced trend (K/dec) | Contribution (K/dec) [5–95%] | Share of RSST trend | Share of ACE trend |
|---|---|---|---|---|---|---|
| aer | 4.23 [-0.71, 3.39] | 1.05 [-0.02, 1.08] | +0.040 | +0.170 [−0.023, +0.137] | 131% | 128% |
| GHG | 8.31 [-4.52, 6.90] | 0.28 [-0.52, 0.80] | −0.014 | −0.120 [−0.086, +0.062] | -92% | -90% |
| nat | -3.88 [-2.52, 3.32] | 0.25 [-0.24, 0.82] | +0.015 | −0.058 [−0.029, +0.052] | -44% | -43% |
| internal (residual) | | | | +0.137 [−0.006, +0.179] | 106% | 103% |

- Observed ACE (1980–2025): ln trend +0.140/decade; β_RSST = 1.06/K.
- Perfect-model check (25 all-forcing members as pseudo-obs): TLS scaling aer median -1.19 [-30.86, 48.88], GHG median -6.75 [-109.85, 169.02], nat median 3.97 [-90.76, 58.40].
- Internal variability of the 1980–2025 RSST trend in the model (SD across all-forcing members): 0.033 K/decade (observed internal residual +0.137 = +4.1 SD).
- Additivity: all-forcing ensemble trend +0.057 vs sum of single-forcing trends +0.041 K/decade.
- Year-to-year noise: observed residual SD 0.704 K vs model internal SD 0.268 K (TLS assumes these are similar).

## MDR − S. Atlantic 0–60S, fit 1950–2025 (members with 2021–25 extensions)

Members: aer 10, GHG 10, nat 10. Trend window 1980–2025. Observed RSST trend +0.164 K/decade.

| Forcing | Scaling TLS [5–95%] | Scaling OLS [5–95%] | Model forced trend (K/dec) | Contribution (K/dec) [5–95%] | Share of RSST trend | Share of ACE trend |
|---|---|---|---|---|---|---|
| aer | 3.20 [-0.83, 3.23] | 1.30 [0.02, 1.22] | +0.042 | +0.134 [−0.029, +0.146] | 82% | 75% |
| GHG | 1.87 [-0.77, 3.76] | 0.81 [-0.26, 1.23] | +0.038 | +0.072 [−0.024, +0.154] | 44% | 40% |
| nat | -0.65 [-1.74, 3.00] | 0.24 [-0.36, 0.98] | +0.015 | −0.010 [−0.018, +0.074] | -6% | -5% |
| internal (residual) | | | | −0.033 [−0.083, +0.151] | -20% | -18% |

- Observed ACE (1980–2025): ln trend +0.140/decade; β_RSST = 0.78/K.
- Perfect-model check (25 all-forcing members as pseudo-obs): TLS scaling aer median 1.72 [-0.26, 3.46], GHG median 2.61 [1.84, 3.67], nat median -0.81 [-2.60, 1.97].
- Internal variability of the 1980–2025 RSST trend in the model (SD across all-forcing members): 0.039 K/decade (observed internal residual −0.033 = -0.8 SD).
- Additivity: all-forcing ensemble trend +0.140 vs sum of single-forcing trends +0.095 K/decade.
- Year-to-year noise: observed residual SD 0.399 K vs model internal SD 0.290 K (TLS assumes these are similar).

## MDR − tropical mean, fit 1950–2020 (all hist-* members)

Members: aer 15, GHG 25, nat 15. Trend window 1980–2020. Observed RSST trend +0.111 K/decade.

| Forcing | Scaling TLS [5–95%] | Scaling OLS [5–95%] | Model forced trend (K/dec) | Contribution (K/dec) [5–95%] | Share of RSST trend | Share of ACE trend |
|---|---|---|---|---|---|---|
| aer | 2.67 [-0.47, 2.86] | 1.10 [-0.13, 1.32] | +0.034 | +0.090 [−0.015, +0.105] | 81% | 62% |
| GHG | 2.75 [-1.94, 3.79] | 0.44 [-0.63, 1.20] | −0.008 | −0.022 [−0.031, +0.026] | -20% | -15% |
| nat | 0.85 [-0.67, 2.49] | 0.62 [-0.19, 1.17] | +0.023 | +0.020 [−0.012, +0.070] | 18% | 14% |
| internal (residual) | | | | +0.023 [−0.015, +0.121] | 21% | 16% |

- Observed ACE (1980–2020): ln trend +0.162/decade; β_RSST = 1.12/K.
- Perfect-model check (25 all-forcing members as pseudo-obs): TLS scaling aer median -0.52 [-7.22, 3.64], GHG median -5.20 [-43.08, 13.61], nat median 1.63 [-3.30, 4.85].
- Internal variability of the 1980–2020 RSST trend in the model (SD across all-forcing members): 0.035 K/decade (observed internal residual +0.023 = +0.7 SD).
- Additivity: all-forcing ensemble trend +0.052 vs sum of single-forcing trends +0.049 K/decade.
- Year-to-year noise: observed residual SD 0.302 K vs model internal SD 0.268 K (TLS assumes these are similar).

## MDR − S. Atlantic 0–60S, fit 1950–2020 (all hist-* members)

Members: aer 15, GHG 25, nat 15. Trend window 1980–2020. Observed RSST trend +0.160 K/decade.

| Forcing | Scaling TLS [5–95%] | Scaling OLS [5–95%] | Model forced trend (K/dec) | Contribution (K/dec) [5–95%] | Share of RSST trend | Share of ACE trend |
|---|---|---|---|---|---|---|
| aer | 2.21 [-0.71, 3.07] | 1.30 [-0.09, 1.44] | +0.032 | +0.071 [−0.016, +0.113] | 44% | 38% |
| GHG | 0.89 [-0.57, 2.42] | 0.58 [-0.33, 1.36] | +0.049 | +0.043 [−0.026, +0.116] | 27% | 23% |
| nat | 1.90 [-0.69, 3.14] | 0.78 [-0.13, 1.27] | +0.030 | +0.058 [−0.016, +0.117] | 36% | 31% |
| internal (residual) | | | | −0.012 [−0.062, +0.142] | -7% | -6% |

- Observed ACE (1980–2020): ln trend +0.162/decade; β_RSST = 0.87/K.
- Perfect-model check (25 all-forcing members as pseudo-obs): TLS scaling aer median 0.56 [-0.76, 2.00], GHG median 1.54 [0.84, 2.46], nat median 1.62 [-2.07, 4.55].
- Internal variability of the 1980–2020 RSST trend in the model (SD across all-forcing members): 0.048 K/decade (observed internal residual −0.012 = -0.2 SD).
- Additivity: all-forcing ensemble trend +0.126 vs sum of single-forcing trends +0.111 K/decade.
- Year-to-year noise: observed residual SD 0.334 K vs model internal SD 0.289 K (TLS assumes these are similar).

