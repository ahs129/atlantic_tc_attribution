# Relative Atlantic Warming and a La Niña-Like Pacific Trend in the Post-1980 Increase in North Atlantic Hurricane Activity: A Statistical Decomposition

**Adam H. Sobel**<sup>1,2</sup>

<sup>1</sup>Lamont-Doherty Earth Observatory, Columbia University, New York, NY, USA
<sup>2</sup>Department of Applied Physics and Applied Mathematics, Columbia University, New York, NY, USA

Corresponding author: Adam H. Sobel (ahs129@columbia.edu)

*This study was carried out with substantial assistance from the AI model Claude (Anthropic); see the Use of AI Tools section.*

*Preprint draft (arXiv). Every number is produced by the `tcattr` pipeline in this repository (rebuilt data, ERSSTv5 unless stated otherwise).*

---

## Key Points

1. Relative MDR warming and a La Niña-like relative Pacific trend together statistically reproduce the post-1980 rise in Atlantic ACE.
2. Assigning their covariance to the Pacific, the Pacific trend is associated with ~30% of the ACE trend, with a 5–95% range of 7–63%.
3. Sensitivities fit on 1950–1979 predict 85–104% of the post-1980 trend, supporting the Atlantic sensitivity more than the Pacific one.

---

## Abstract

Atlantic tropical cyclone activity has risen since 1980. We decompose this trend statistically into contributions from two relative sea surface temperature (SST) indices: Main Development Region (MDR) SST minus the tropical mean, which has risen, and Niño3.4 SST minus the tropical mean, which has trended toward La Niña. Sensitivities come from year-to-year covariability in quasi-Poisson regressions; each contribution is a sensitivity times a trend. Over 1980–2025 the two indices reproduce the observed accumulated cyclone energy (ACE) trend of 0.14 ln units per decade. If the covariance between the indices is assigned to the Pacific, the Pacific index contributes 31% (5–95%: 7–63%), and 24–31% across three SST datasets. Sensitivities fit on 1950–1979 predict 85–104% of the post-1980 trend for MDR-based indices. This test mainly supports the Atlantic sensitivity; it implies a smaller Pacific contribution, about 12%.

---

## Plain Language Summary

Since about 1980, Atlantic hurricane seasons have become more active. Two ocean changes may explain this. First, the part of the tropical Atlantic where most hurricanes form has warmed faster than the tropical oceans overall. Second, the eastern equatorial Pacific has warmed more slowly than the rest of the tropics, as in a weak, persistent La Niña. La Niña conditions are known to favor Atlantic hurricanes. We measured how strongly hurricane activity responds to each of these changes from one year to the next, and then asked how much of the long-term increase those responses explain. Together, the two changes can statistically reproduce the whole increase. Our best estimate is that the Pacific change goes with about a third of it and the Atlantic change with most of the rest, although the Pacific part is quite uncertain. The method works when tested on data it was not fitted to: relationships learned from 1950–1979 predict most of the increase after 1980. That test, however, mainly confirms the Atlantic part.

---

## 1. Introduction

Atlantic tropical cyclone (TC) activity, measured by accumulated cyclone energy (ACE) or by hurricane counts, has risen since about 1980 (Goldenberg et al., 2001). Over the same period, SST in the Atlantic Main Development Region (MDR) has warmed faster than the tropical mean. Declining anthropogenic aerosol emissions from North America and Europe are a likely cause of this relative warming, and perhaps the most important one (Booth et al., 2012; Dunstone et al., 2013; Murakami, 2022).

Theory and models indicate that what matters for Atlantic TCs is local SST *relative* to the tropical mean, not absolute SST. Relative SST controls potential intensity and vertical wind shear (Vecchi & Soden, 2007; Swanson, 2008; Vecchi et al., 2008; Ramsay & Sobel, 2011). The Pacific matters too. El Niño suppresses Atlantic activity through upper-level westerlies and increased shear (Gray, 1984). Since 1980 the observed equatorial Pacific has trended toward a La Niña-like state, a stronger zonal SST gradient. Most coupled models do not reproduce this trend (Seager et al., 2019), and Sobel et al. (2023) argued that the discrepancy matters for near-term TC risk. The Climate Prediction Center now expresses ENSO as a relative index (RONI; L'Heureux et al., 2024), which removes the tropical-mean warming that would otherwise contaminate trends in Niño3.4.

Here we ask how much of the post-1980 Atlantic TC trend is statistically associated with (a) relative Atlantic SST and (b) the relative Pacific trend. We use a simple statistical framework in which sensitivities come from interannual variability. The framework is checked out of sample, across Atlantic index definitions, and across three SST datasets. We take the trends in the two SST indices as given and do not try to explain what caused them.

## 2. Data and Methods

### 2.1 Tropical cyclone data

Annual Atlantic ACE (Bell et al., 2000) and counts of named storms (TS), hurricanes (HU), and major hurricanes (MH) for 1950–2025 are computed from the HURDAT2 post-season best-track data (Landsea & Franklin, 2013), in the release of 23 September 2026, which includes the 2025 season. ACE is the sum of squared maximum winds at 6-hourly synoptic times for tropical and subtropical fixes of at least 34 kt. Subtropical storms are counted, and fixes on the East Pacific side of a divide along the Central American isthmus are excluded. Since 1980, the counts match the Colorado State University season tables exactly, and ACE matches to within 3%.

### 2.2 SST indices

Monthly ERSSTv5 (Huang et al., 2017) is averaged over August–October (ASO) with cos(latitude) weights over ocean points. The baseline predictors are

- **RSST** = MDR (10–20°N, 80–20°W) minus the tropical mean (20°S–20°N);
- **RN34** = Niño3.4 (5°S–5°N, 170–120°W) minus the same tropical mean.

RN34 is the unscaled analogue of RONI. For ASO 1980–2025 it correlates at 0.996 with CPC's published RONI. As alternative Atlantic indices, we use MDR or the basin-masked North Atlantic (0–60°N), each referenced to one of four regions: the tropical mean, the global mean (60°S–60°N; Trenberth & Shea, 2006), the South Atlantic 0–20°S (30°W–10°E), or the South Atlantic 0–60°S. To test sensitivity to the SST dataset, we repeat the analysis with HadISST1.1 (Rayner et al., 2003) and COBE-SST2 (Hirahara et al., 2014), using identical regions and code.

### 2.3 Decomposition framework

For each activity metric *Y*, we fit a log-link quasi-Poisson generalized linear model (cf. Villarini et al., 2010),

ln E[*Y*ₜ] = α + β_A RSSTₜ + β_P RN34ₜ + δ *t*.  (1)

ACE is not a count. For ACE the quasi-Poisson model is used as a log-link quasi-likelihood model for a nonnegative seasonal total, which assumes only that the variance is proportional to the mean (McCullagh & Nelder, 1989); a Gamma GLM and least squares on ln(ACE) give similar sensitivities (Section 3.1).

Because the model includes the linear time term, β_A and β_P come from detrended covariability, not from the coincident trends. Fitting explicitly detrended predictors gives identical coefficients. The contribution of predictor *X* to the trend in ln *Y* is β_X × d*X*/d*t*. We compare it with the observed trend from a Poisson regression of *Y* on year. We express contributions as shares of the observed trend. Uncertainty is estimated with a moving-block bootstrap over years (block length 5, 2000 resamples; Künsch, 1989); we report 5–95% ranges of each contribution divided by the observed trend, and give the range of the observed trend separately. Block lengths of 3, 7, and 10 years give nearly the same ranges.

The two predictors are correlated, because both are referenced to the tropical mean: El Niño warms the tropical mean and so lowers RSST. The detrended correlation of RSST with RN34 is −0.51. The joint contributions β_A dRSST/d*t* and β_P dRN34/d*t* therefore depend on how the shared variance is divided. We split the explained trend into two non-overlapping parts,

**Atlantic (net)** = β_A (dRSST/d*t* − γ dRN34/d*t*),  **Pacific (total)** = (β_P + β_A γ) dRN34/d*t*,  (2)

where γ is the detrended regression slope of RSST on RN34. The Pacific total includes the direct effect of RN34 and the part of the RSST trend that covaries with RN34. Its coefficient β_P + β_A γ equals the coefficient β_P^alone from a regression on RN34 and time alone, exactly for least squares and approximately for the GLM. The two parts sum to the joint contributions, and adding the fitted time term δ approximately recovers the observed trend. Assigning the shared covariance to the Pacific is an assumption. It is plausible on interannual time scales, when ENSO changes the tropical-mean temperature, but we cannot test it for multidecadal trends. We therefore also report the direct contribution β_P dRN34/d*t*, which assigns the shared covariance to the Atlantic instead.

### 2.4 Out-of-sample test

The central assumption is that interannual sensitivities also apply to multidecadal trends. To test it, we fit the sensitivities on 1950–1979 and multiply them by the 1980–2025 predictor trends ("forward"). We also do the reverse: fit on 1980–2025 and hindcast 1950–1979. Only the predictor terms are used; the fitted time term is not carried from one period to the other. Uncertainty comes from independent block bootstraps of each period.

## 3. Results

### 3.1 In-sample decomposition, 1980–2025

Over 1980–2025, RSST rose by +0.130 K decade⁻¹ and RN34 fell by −0.141 K decade⁻¹, i.e., toward La Niña (Figure 1a). ln(ACE) increased by 0.140 decade⁻¹ (5–95%: 0.041–0.257), about 15% per decade. The ACE sensitivities are β_A = 1.06 K⁻¹ and β_P = −0.13 K⁻¹. The joint contributions are 98% of the observed trend for RSST and 13% for RN34, and the fitted time term is −11%, so the two predictors slightly over-explain the trend. Splitting the explained trend with equation 2 gives 80% (5–95%: 22–182%) for the Atlantic net of the Pacific and 31% (7–63%) for the Pacific total (Figure 1b). The Pacific total is positive in 98% of bootstrap resamples, but its size is poorly constrained. The hurricane trend is similarly well explained (109% / 21%), the major-hurricane trend less so (62% / 15%), and the named-storm trend only about half (48% / 6%). The named-storm shortfall is consistent with improved detection of short-lived, weak storms (Landsea, 2007; Vecchi & Knutson, 2008).

The ACE result is robust to using JASO instead of ASO (76% / 12%), a 30°S–30°N tropical mean (87% / 18%), and CPC's RONI in place of RN34 (98% / 13%). It is also robust to the estimator and the detrending method. A Gamma GLM with a log link gives β_A = 1.15 and β_P = −0.19 K⁻¹, and least squares on ln(ACE) gives 1.17 and −0.17 K⁻¹. High-pass filtering, first differencing, or OLS on detrended ln(ACE) give β_A from 1.02 to 1.36 K⁻¹. The Pacific share grows with later start years, from 5% (1970–2025) to 19% (1985–2025), as the La Niña-like trend strengthens. Ending the record in 2020 instead of 2025 lowers the baseline split to 76% / 9%, because 2021–2025 includes record MDR warmth and persistent La Niña conditions.

### 3.2 Dependence on the Atlantic index

The direct Pacific share depends strongly on how relative Atlantic SST is defined (Table 1). When RN34 is the only predictor, its coefficient is −0.30 K⁻¹, more than twice the joint estimate. Part of the ENSO signal is carried by MDR − tropical mean, because the two share the tropical-mean reference (γ = −0.17). With MDR − South Atlantic 0–20°S, which is weakly and positively correlated with RN34, β_P stays near −0.33 K⁻¹ and the direct Pacific share rises to 33%.

The Pacific total (equation 2) is 30–31% for all eight Atlantic indices (Table 1). This invariance follows from the decomposition rather than being independent evidence of robustness: the Pacific total is β_P^alone times the RN34 trend, and neither depends on the Atlantic index. Its bootstrap range is wide, about 6–64% for every index. The direct share (10–34%) tracks how correlated each Atlantic index is with RN34 (−0.66 to +0.18). The Atlantic share net of the Pacific ranges from 55% to 125% across indices, and its bootstrap ranges are also wide (22–182% for the baseline). The fitted time term ranges from −47% to +18%.

### 3.3 Out-of-sample prediction

Forward prediction is a stringent test, because the two periods have trends of opposite sign. Over 1950–1979, RSST fell (−0.165 K decade⁻¹) while RN34 had almost no trend. Sensitivities fit on 1950–1979 (β_A = 0.94 ± 0.44, β_P = 0.01 ± 0.13 K⁻¹) predict a 1980–2025 ln(ACE) trend of +0.119 decade⁻¹ (5–95%: 0.069–0.259) against an observed +0.140, or 85%. Reverse hindcasting recovers 77% of the observed 1950–1979 decline (−0.176 vs. −0.229 decade⁻¹). Hurricanes and major hurricanes are predicted within uncertainty in both directions. Named storms are not: the forward prediction is 0.00 against an observed +0.17 decade⁻¹, again pointing to changes in detection rather than climate.

This test mainly checks the Atlantic sensitivity. In the joint fit to 1950–1979 the Pacific coefficient is near zero, so the direct Pacific term contributes −1% of the forward prediction; nearly all of it comes from RSST. The regression on RN34 and time alone gives β_P^alone = −0.12 K⁻¹ for 1950–1979, compared with −0.30 K⁻¹ for 1980–2025. Applied to the post-1980 RN34 trend, the 1950–1979 value implies a Pacific total of 12% rather than 31%. The out-of-sample test therefore supports a positive Pacific contribution, but a smaller one than the in-sample estimate, which rests on post-1980 data.

Two indices behave differently out of sample (Table 1). **MDR − South Atlantic 0–60°S** is the most stable. It is nearly uncorrelated with RN34 (−0.05), its β_A barely changes between periods (0.75 vs. 0.78 K⁻¹), and it predicts 104% (forward) and 102% (reverse) of the ACE trend. Its in-sample split is 90% Atlantic (net) and 30% Pacific (total). **Whole-North-Atlantic (0–60°N) indices fail the forward test**, recovering only 4–66% of the trend, because their pre-1980 sensitivity is near zero. This holds even for 0–30°N alone. Among the indices tested, MDR-based indices carry the most stable interannual TC signal. Basin-wide indices fit the recent trend well in sample, but out of sample they do not.

### 3.4 SST-dataset dependence

The Atlantic side of the attribution is consistent across datasets (Table 2). The 1980–2025 RSST trend is 0.128–0.139 K decade⁻¹, β_A is 0.94–1.06 K⁻¹, and both the baseline index and MDR − South Atlantic 0–60°S pass the forward test in all three datasets (82–113%). The Pacific side differs more. HadISST's tropical mean warms less after 1980 (+0.094 K decade⁻¹, vs. +0.118 for ERSSTv5 and +0.130 for COBE-SST2), which weakens its relative Niño3.4 trend to −0.110 K decade⁻¹. The Pacific total is accordingly 24–25% with HadISST, compared with 30–31% with ERSSTv5 and COBE-SST2, and its 5–95% range reaches zero (0–52%). In all three datasets, the 1950–1979 sensitivity implies a much smaller Pacific total (9–13%). Over 1950–2025 the ordering reverses: HadISST and COBE-SST2 are both more La Niña-like than ERSSTv5. The 1950–1979 hindcast is weakest with COBE-SST2 (52% for the baseline index).

## 4. Discussion and Conclusions

Statistically, relative MDR warming together with a La Niña-like trend in the relative equatorial Pacific reproduces the post-1980 increase in Atlantic ACE. If the covariance between the two indices is assigned to the Pacific, the Pacific trend is associated with about 30% of the increase (5–95%: 7–63%; 24–31% across datasets), and relative Atlantic warming net of the Pacific with about 80%, offset by a small negative residual trend. The Atlantic contribution is poorly constrained in magnitude but robustly positive. The framework is not merely a fit to coincident trends. Interannual sensitivities from 1950–1979, a period with opposite-signed trends, predict most of the post-1980 increase, and with the MDR − South Atlantic 0–60°S index they predict all of it. That test constrains the Atlantic sensitivity much better than the Pacific one.

The results bear on three issues. First, they support the relative-SST view of Atlantic TC activity, with a refinement: among the indices tested, only MDR-based indices show a TC sensitivity that is stable across periods, whereas basin-wide North Atlantic indices do not. Second, about a third of the recent Atlantic increase is tied to a Pacific trend that most coupled models do not simulate (Seager et al., 2019; Sobel et al., 2023). Third, the Pacific contribution is the less certain part: its sensitivity was weaker before 1980, and the 1950–1979 sensitivity implies a Pacific share of about 12% rather than 30%.

The framework has limitations. Attributions to statistical predictors are not causal. The indirect Pacific path assumes that the Pacific drives the RN34–RSST covariance, which pacemaker experiments could test. The HURDAT2 record contains inhomogeneities, which matter most for named-storm counts. The SST indices are for the same season as the TC activity. Cooling by the storms themselves would bias β_A low, but same-season SST anomalies can also reflect atmospheric conditions that directly favor TCs, as in the Atlantic Meridional Mode (Vimont & Kossin, 2007; Kossin & Vimont, 2007); predictors from earlier in the year would help separate the two. Finally, we have not addressed what caused the trends in the two SST indices; that is a separate question. Even so, the present results suggest a simple decomposition of the post-1980 increase in Atlantic ACE: if the covariance between the indices is Pacific-driven, about a third of the increase is associated with the Pacific and most of the remainder with relative MDR warming.

---

## Figures and Tables

![Figure 1](figures/fig1_attribution.png)

**Figure 1.** (a) Atlantic ACE (bars), ASO MDR − tropical-mean SST (red), and Niño3.4 − tropical-mean SST (blue), 1980–2025, with linear trends (dashed). (b) Non-overlapping decomposition of the 1980–2025 ln(ACE) trend (equation 2): the Atlantic contribution net of the Pacific-related part of the Atlantic index, the Pacific total (direct plus via the Atlantic index), and the fitted time term, compared with the observed trend. Left: MDR − tropical mean; right: MDR − South Atlantic 0–60°S. Whiskers are 5–95% block-bootstrap ranges and include uncertainty in both the sensitivities and the predictor trends. ERSSTv5.

**Table 1.** Decomposition of the 1980–2025 ACE trend (ERSSTv5, ASO) by Atlantic index, as shares of the observed trend. RN34 = Niño3.4 − 20°S–20°N throughout. "Atl. net" and "Pac. total" are the non-overlapping parts of equation 2; with the time term δ they sum to about 100%. "Pac. direct" is β_P dRN34/d*t* from the joint fit. Brackets are 5–95% block-bootstrap ranges. OOS = predicted/observed ACE trend, fitting on 1950–1979 and predicting 1980–2025 (fwd), or the reverse (rev).

| Atlantic region | Reference | β_A (K⁻¹) | Detr. corr. with RN34 | Atl. net [5–95%] | Pac. direct | Pac. total [5–95%] | Time term | OOS fwd / rev |
|---|---|---|---|---|---|---|---|---|
| MDR | 20°S–20°N | 1.06 ± 0.28 | −0.51 | 80% [22, 182] | 13% | 31% [7, 63] | −11% | 85 / 77% |
| MDR | 60°S–60°N | 1.05 ± 0.27 | −0.27 | 66% [16, 163] | 22% | 31% [6, 62] | 5% | 77 / 66% |
| MDR | S. Atl. 0–20°S | 0.47 ± 0.19 | +0.15 | 55% [9, 114] | 33% | 30% [6, 63] | 18% | 53 / 46% |
| MDR | S. Atl. 0–60°S | 0.78 ± 0.23 | −0.05 | 90% [24, 217] | 29% | 30% [6, 61] | −16% | 104 / 102% |
| N. Atl. 0–60°N | 20°S–20°N | 1.24 ± 0.44 | −0.66 | 102% [24, 231] | 10% | 31% [7, 64] | −32% | 14 / 93% |
| N. Atl. 0–60°N | 60°S–60°N | 1.57 ± 0.45 | −0.42 | 110% [38, 223] | 18% | 31% [7, 63] | −35% | 4 / 102% |
| N. Atl. 0–60°N | S. Atl. 0–20°S | 0.48 ± 0.25 | +0.18 | 59% [2, 115] | 34% | 30% [6, 63] | 14% | 36 / 48% |
| N. Atl. 0–60°N | S. Atl. 0–60°S | 1.03 ± 0.36 | −0.07 | 125% [28, 255] | 29% | 31% [7, 62] | −47% | 66 / 135% |

**Table 2.** Sensitivity of the ACE decomposition to the SST dataset (1980–2025 unless stated otherwise). Trends in K decade⁻¹.

| | ERSSTv5 | HadISST1.1 | COBE-SST2 |
|---|---|---|---|
| RN34 trend, 1980–2025 / 1950–2025 | −0.141 / −0.049 | −0.110 / −0.065 | −0.140 / −0.064 |
| RSST trend | +0.130 | +0.128 | +0.139 |
| β_A / β_P (β_P alone), K⁻¹ | 1.06 / −0.13 (−0.30) | 1.01 / −0.16 (−0.31) | 0.94 / −0.14 (−0.30) |
| Baseline: Atl. net / Pac. direct / Pac. total | 80 / 13 / 31% | 80 / 13 / 24% | 76 / 14 / 31% |
| Baseline: Pac. total, 5–95% range | 7–63% | 0–52% | 4–60% |
| MDR − S. Atl. 0–60°S: Atl. net / Pac. total | 90 / 30% | 89 / 24% | 100 / 31% |
| Pac. total, all eight indices | 30–31% | 24–25% | 30–31% |
| Pac. total implied by 1950–1979 fit | 12% | 9% | 13% |
| OOS fwd / rev, baseline | 85 / 77% | 100 / 74% | 106 / 52% |
| OOS fwd / rev, MDR − S. Atl. 0–60°S | 104 / 102% | 82 / 90% | 113 / 71% |

---

## Open Research

HURDAT2 is available from the NOAA National Hurricane Center (https://www.nhc.noaa.gov/data/hurdat/; file `hurdat2-1851-2025-092326.txt`). ERSSTv5 and COBE-SST2 were obtained from the NOAA PSL THREDDS server (https://psl.noaa.gov/data/gridded/). HadISST1.1 is available from the Met Office Hadley Centre (https://www.metoffice.gov.uk/hadobs/hadisst/). CPC RONI is available from the NOAA Climate Prediction Center. The analysis code (`tcattr`), including source URLs and checksums of all inputs, is available at https://github.com/ahs129/atlantic_tc_attribution and archived on Zenodo (https://doi.org/10.5281/zenodo.24759806).

## Use of AI Tools

The author posed the research question and the hypothesis that the post-1980 increase reflects both relative Atlantic warming and a La Niña-like Pacific trend, decided the scope and framing of the paper, and directed the analysis and revisions. Claude (Anthropic), an AI model used through the Claude Code software, wrote the analysis code (data retrieval and processing, the regression, decomposition, bootstrap and out-of-sample calculations), ran the analyses, made the figures and tables, and wrote the first draft of the manuscript and its revisions. A draft was reviewed by ChatGPT (OpenAI), acting as a peer reviewer; the revisions made in response include the non-overlapping decomposition, the uncertainty range on the Pacific contribution, and the alternative-estimator and block-length checks. The author reviewed the results and the text and takes full responsibility for the content of this paper.

## Conflict of Interest Disclosure

AHS receives research funding from Aon, a reinsurance broker. Aon had no role in the design, analysis or interpretation of this study.

## Acknowledgments

AHS acknowledges funding from the National Science Foundation, Department of Energy, and Aon. We thank ChatGPT (OpenAI) for a review of an earlier draft.

## References

Bell, G. D., Halpert, M. S., Schnell, R. C., Higgins, R. W., Lawrimore, J., Kousky, V. E., et al. (2000). Climate assessment for 1999. *Bulletin of the American Meteorological Society, 81*(6), S1–S50.

Booth, B. B. B., Dunstone, N. J., Halloran, P. R., Andrews, T., & Bellouin, N. (2012). Aerosols implicated as a prime driver of twentieth-century North Atlantic climate variability. *Nature, 484*, 228–232.

Dunstone, N. J., Smith, D. M., Booth, B. B. B., Hermanson, L., & Eade, R. (2013). Anthropogenic aerosol forcing of Atlantic tropical storms. *Nature Geoscience, 6*, 534–539.

Goldenberg, S. B., Landsea, C. W., Mestas-Nuñez, A. M., & Gray, W. M. (2001). The recent increase in Atlantic hurricane activity: Causes and implications. *Science, 293*, 474–479.

Gray, W. M. (1984). Atlantic seasonal hurricane frequency. Part I: El Niño and 30 mb quasi-biennial oscillation influences. *Monthly Weather Review, 112*, 1649–1668.

Hirahara, S., Ishii, M., & Fukuda, Y. (2014). Centennial-scale sea surface temperature analysis and its uncertainty. *Journal of Climate, 27*, 57–75.

Huang, B., Thorne, P. W., Banzon, V. F., Boyer, T., Chepurin, G., Lawrimore, J. H., et al. (2017). Extended Reconstructed Sea Surface Temperature, version 5 (ERSSTv5): Upgrades, validations, and intercomparisons. *Journal of Climate, 30*, 8179–8205.

Kossin, J. P., & Vimont, D. J. (2007). A more general framework for understanding Atlantic hurricane variability and trends. *Bulletin of the American Meteorological Society, 88*(11), 1767–1782.

Künsch, H. R. (1989). The jackknife and the bootstrap for general stationary observations. *Annals of Statistics, 17*, 1217–1241.

L'Heureux, M. L., Tippett, M. K., Wheeler, M. C., Nguyen, H., Narsey, S., Johnson, N., et al. (2024). A relative sea surface temperature index for classifying ENSO events in a changing climate. *Journal of Climate, 37*, 1197–1211.

Landsea, C. W. (2007). Counting Atlantic tropical cyclones back to 1900. *Eos, 88*(18), 197–202.

Landsea, C. W., & Franklin, J. L. (2013). Atlantic hurricane database uncertainty and presentation of a new database format. *Monthly Weather Review, 141*, 3576–3592.

McCullagh, P., & Nelder, J. A. (1989). *Generalized linear models* (2nd ed.). London: Chapman and Hall.

Murakami, H. (2022). Substantial global influence of anthropogenic aerosols on tropical cyclones over the past 40 years. *Science Advances, 8*, eabn9493.

Ramsay, H. A., & Sobel, A. H. (2011). Effects of relative and absolute sea surface temperature on tropical cyclone potential intensity using a single-column model. *Journal of Climate, 24*, 183–193.

Rayner, N. A., Parker, D. E., Horton, E. B., Folland, C. K., Alexander, L. V., Rowell, D. P., et al. (2003). Global analyses of sea surface temperature, sea ice, and night marine air temperature since the late nineteenth century. *Journal of Geophysical Research, 108*(D14), 4407.

Seager, R., Cane, M., Henderson, N., Lee, D.-E., Abernathey, R., & Zhang, H. (2019). Strengthening tropical Pacific zonal sea surface temperature gradient consistent with rising greenhouse gases. *Nature Climate Change, 9*, 517–522.

Sobel, A. H., Lee, C.-Y., Bowen, S. G., Camargo, S. J., Cane, M. A., Clement, A., et al. (2023). Near-term tropical cyclone risk and coupled Earth system model biases. *Proceedings of the National Academy of Sciences, 120*(33), e2209631120.

Swanson, K. L. (2008). Nonlocality of Atlantic tropical cyclone intensities. *Geochemistry, Geophysics, Geosystems, 9*, Q04V01.

Trenberth, K. E., & Shea, D. J. (2006). Atlantic hurricanes and natural variability in 2005. *Geophysical Research Letters, 33*, L12704.

Vecchi, G. A., & Knutson, T. R. (2008). On estimates of historical North Atlantic tropical cyclone activity. *Journal of Climate, 21*, 3580–3600.

Vecchi, G. A., & Soden, B. J. (2007). Effect of remote sea surface temperature change on tropical cyclone potential intensity. *Nature, 450*, 1066–1070.

Vecchi, G. A., Swanson, K. L., & Soden, B. J. (2008). Whither hurricane activity? *Science, 322*, 687–689.

Villarini, G., Vecchi, G. A., & Smith, J. A. (2010). Modeling the dependence of tropical storm counts in the North Atlantic basin on climate indices. *Monthly Weather Review, 138*, 2681–2705.

Vimont, D. J., & Kossin, J. P. (2007). The Atlantic Meridional Mode and hurricane activity. *Geophysical Research Letters, 34*, L07709.
