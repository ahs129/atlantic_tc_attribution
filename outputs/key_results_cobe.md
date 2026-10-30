# Key results (cobe data, ASO, trop20, 1980-2025)

Trends: RSST +0.139 K/dec, RN34 -0.140 K/dec
corr(RSST, RN34): raw -0.55, detrended -0.52
corr(RN34, CPC RONI): 0.989

| Metric | beta RSST | beta RN34 | obs ln trend/dec | RSST share | RN34 share |
|---|---|---|---|---|---|
| ACE | 0.942 | -0.136 | 0.140 | 93% | 14% |
| HU | 0.778 | -0.152 | 0.103 | 105% | 21% |
| MH | 0.884 | -0.198 | 0.194 | 63% | 14% |
| TS | 0.580 | -0.074 | 0.172 | 47% | 6% |

RN34-only beta (ACE): -0.30/K
Mediation: gamma -0.18, 18% of RSST trend via Pacific, Pacific total share 31%

ACE variants (RSST / RN34 share):
  satl        64% /   34%
  JASO        75% /   12%
  trop30      84% /   18%
  cpc_roni    93% /   13%
ACE by start year (RSST / RN34 share):
  1970-2025   65% /    6%
  1975-2025   71% /   11%
  1980-2025   93% /   14%
  1985-2025   94% /   20%

Block bootstrap (5/50/95%, ln units per decade):
  trop ACE RSST [0.034 0.123 0.329] RN34 [-0.007  0.017  0.05 ] obs [0.043 0.162 0.259] P(RSST>RN34)=0.96 P(RN34>0)=0.88
  trop TS  RSST [0.029 0.077 0.185] RN34 [-0.001  0.01   0.027] obs [0.128 0.191 0.249] P(RSST>RN34)=0.98 P(RN34>0)=0.91
  trop HU  RSST [0.032 0.102 0.264] RN34 [-0.001  0.019  0.049] obs [0.045 0.125 0.194] P(RSST>RN34)=0.96 P(RN34>0)=0.94
  trop MH  RSST [0.03  0.121 0.31 ] RN34 [-0.003  0.023  0.069] obs [0.076 0.212 0.334] P(RSST>RN34)=0.91 P(RN34>0)=0.92
  satl ACE RSST [0.018 0.085 0.219] RN34 [0.007 0.044 0.087] obs [0.043 0.162 0.259] P(RSST>RN34)=0.78 P(RN34>0)=0.97
  satl TS  RSST [0.007 0.052 0.15 ] RN34 [0.003 0.029 0.052] obs [0.128 0.191 0.249] P(RSST>RN34)=0.75 P(RN34>0)=0.97
  satl HU  RSST [0.03  0.084 0.201] RN34 [0.005 0.045 0.082] obs [0.045 0.125 0.194] P(RSST>RN34)=0.82 P(RN34>0)=0.97
  satl MH  RSST [0.024 0.098 0.221] RN34 [0.007 0.055 0.101] obs [0.076 0.212 0.334] P(RSST>RN34)=0.75 P(RN34>0)=0.97

Non-overlapping decomposition of the ACE trend (shares of the observed trend):
Atlantic net of Pacific + Pacific total (direct + via RSST) + fitted time term.
  trop   Atl. 76% + Pac. total 31% + time term -8% = 98% (Pac. direct 14%)
  satl60 Atl. 100% + Pac. total 31% + time term -27% = 103% (Pac. direct 27%)
5-95% ranges (components / point observed trend), by bootstrap block length L:
  trop   L= 3: atl_indep [24%, 181%], pac_total [4%, 61%], pac_direct [-3%, 37%], resid [-107%, 88%]; P(Pac. total > 0) = 0.97
  trop   L= 5: atl_indep [16%, 207%], pac_total [4%, 60%], pac_direct [-5%, 35%], resid [-118%, 89%]; P(Pac. total > 0) = 0.97
  trop   L= 7: atl_indep [11%, 236%], pac_total [4%, 63%], pac_direct [-5%, 35%], resid [-141%, 86%]; P(Pac. total > 0) = 0.96
  trop   L=10: atl_indep [2%, 273%], pac_total [5%, 60%], pac_direct [-9%, 32%], resid [-190%, 80%]; P(Pac. total > 0) = 0.97
  satl60 L= 3: atl_indep [35%, 210%], pac_total [4%, 60%], pac_direct [3%, 52%], resid [-131%, 80%]; P(Pac. total > 0) = 0.97
  satl60 L= 5: atl_indep [25%, 253%], pac_total [4%, 60%], pac_direct [2%, 50%], resid [-151%, 81%]; P(Pac. total > 0) = 0.97
  satl60 L= 7: atl_indep [20%, 290%], pac_total [4%, 61%], pac_direct [2%, 47%], resid [-192%, 85%]; P(Pac. total > 0) = 0.96
  satl60 L=10: atl_indep [11%, 336%], pac_total [5%, 60%], pac_direct [2%, 45%], resid [-237%, 77%]; P(Pac. total > 0) = 0.97

ACE sensitivities by estimator (RSST, RN34):
  trop   Gamma GLM [ 1.06 -0.2 ], OLS ln(ACE) [ 1.05 -0.19]
  satl60 Gamma GLM [ 0.83 -0.34], OLS ln(ACE) [ 0.79 -0.34]

Out of sample (fit 1950-79): beta RN34 0.05 (alone -0.13) -> Pacific share of the 1980-2025 trend: direct -5%, total 13%
