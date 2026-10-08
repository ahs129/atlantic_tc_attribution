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
