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
