# Key results (hadisst data, ASO, trop20, 1980-2025)

Trends: RSST +0.128 K/dec, RN34 -0.110 K/dec
corr(RSST, RN34): raw -0.46, detrended -0.43
corr(RN34, CPC RONI): 0.992

| Metric | beta RSST | beta RN34 | obs ln trend/dec | RSST share | RN34 share |
|---|---|---|---|---|---|
| ACE | 1.010 | -0.159 | 0.140 | 92% | 13% |
| HU | 0.848 | -0.172 | 0.103 | 106% | 18% |
| MH | 0.936 | -0.226 | 0.194 | 62% | 13% |
| TS | 0.556 | -0.101 | 0.172 | 41% | 6% |

RN34-only beta (ACE): -0.31/K
Mediation: gamma -0.15, 13% of RSST trend via Pacific, Pacific total share 24%

ACE variants (RSST / RN34 share):
  satl        53% /   28%
  JASO        77% /   11%
  trop30      86% /   16%
  cpc_roni    92% /   15%
ACE by start year (RSST / RN34 share):
  1970-2025   53% /    7%
  1975-2025   64% /   12%
  1980-2025   92% /   13%
  1985-2025   96% /   15%

Block bootstrap (5/50/95%, ln units per decade):
  trop ACE RSST [0.033 0.128 0.348] RN34 [-0.006  0.015  0.046] obs [0.043 0.162 0.259] P(RSST>RN34)=0.96 P(RN34>0)=0.89
  trop TS  RSST [0.025 0.071 0.176] RN34 [-0.     0.011  0.027] obs [0.128 0.191 0.249] P(RSST>RN34)=0.97 P(RN34>0)=0.94
  trop HU  RSST [0.038 0.106 0.267] RN34 [-0.     0.018  0.043] obs [0.045 0.125 0.194] P(RSST>RN34)=0.97 P(RN34>0)=0.95
  trop MH  RSST [0.028 0.126 0.311] RN34 [-0.003  0.022  0.063] obs [0.076 0.212 0.334] P(RSST>RN34)=0.92 P(RN34>0)=0.92
  satl ACE RSST [0.009 0.064 0.184] RN34 [0.    0.037 0.076] obs [0.043 0.162 0.259] P(RSST>RN34)=0.72 P(RN34>0)=0.95
  satl TS  RSST [-0.002  0.033  0.112] RN34 [0.    0.023 0.046] obs [0.128 0.191 0.249] P(RSST>RN34)=0.64 P(RN34>0)=0.95
  satl HU  RSST [0.015 0.062 0.166] RN34 [0.    0.037 0.073] obs [0.045 0.125 0.194] P(RSST>RN34)=0.74 P(RN34>0)=0.95
  satl MH  RSST [0.004 0.068 0.18 ] RN34 [0.    0.045 0.088] obs [0.076 0.212 0.334] P(RSST>RN34)=0.66 P(RN34>0)=0.95

Non-overlapping decomposition of the ACE trend (shares of the observed trend):
Atlantic net of Pacific + Pacific total (direct + via RSST) + fitted time term.
  trop   Atl. 80% + Pac. total 24% + time term -2% = 103% (Pac. direct 13%)
  satl60 Atl. 89% + Pac. total 24% + time term -6% = 107% (Pac. direct 24%)
5-95% ranges (components / point observed trend), by bootstrap block length L:
  trop   L= 3: atl_indep [25%, 202%], pac_total [-2%, 57%], pac_direct [-3%, 36%], resid [-107%, 88%]; P(Pac. total > 0) = 0.94
  trop   L= 5: atl_indep [18%, 227%], pac_total [-0%, 52%], pac_direct [-4%, 32%], resid [-126%, 88%]; P(Pac. total > 0) = 0.95
  trop   L= 7: atl_indep [12%, 265%], pac_total [-1%, 54%], pac_direct [-4%, 33%], resid [-162%, 87%]; P(Pac. total > 0) = 0.94
  trop   L=10: atl_indep [-0%, 321%], pac_total [3%, 52%], pac_direct [-8%, 30%], resid [-221%, 82%]; P(Pac. total > 0) = 0.96
  satl60 L= 3: atl_indep [30%, 199%], pac_total [-2%, 56%], pac_direct [-2%, 52%], resid [-107%, 94%]; P(Pac. total > 0) = 0.94
  satl60 L= 5: atl_indep [20%, 226%], pac_total [0%, 51%], pac_direct [0%, 45%], resid [-126%, 97%]; P(Pac. total > 0) = 0.95
  satl60 L= 7: atl_indep [15%, 260%], pac_total [-1%, 52%], pac_direct [-1%, 46%], resid [-167%, 102%]; P(Pac. total > 0) = 0.94
  satl60 L=10: atl_indep [9%, 304%], pac_total [2%, 51%], pac_direct [2%, 43%], resid [-218%, 104%]; P(Pac. total > 0) = 0.96

ACE sensitivities by estimator (RSST, RN34):
  trop   Gamma GLM [ 1.14 -0.24], OLS ln(ACE) [ 1.16 -0.21]
  satl60 Gamma GLM [ 0.78 -0.4 ], OLS ln(ACE) [ 0.75 -0.38]

Out of sample (fit 1950-79): beta RN34 0.03 (alone -0.12) -> Pacific share of the 1980-2025 trend: direct -2%, total 9%
