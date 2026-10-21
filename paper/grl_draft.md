# Relative Atlantic Warming and a La Niña-Like Pacific Trend as Drivers of the Post-1980 Increase in North Atlantic Hurricane Activity

**[Author list and affiliations]**

*Draft for Geophysical Research Letters. Every number is produced by the `tcattr` pipeline in this repository (rebuilt data, ERSSTv5 unless stated otherwise).*

---

## Key Points

1. Relative Atlantic warming and a La Niña-like Pacific trend together statistically account for the post-1980 rise in Atlantic ACE.
2. Including its effect via tropical-mean SST, the Pacific trend explains ~30% of the ACE trend (24–31% across SST datasets).
3. Sensitivities fit on 1950–1979 predict 85–104% of the 1980–2025 ACE trend; basin-wide North Atlantic indices fail this test.

---

## Abstract

Atlantic tropical cyclone activity has risen since 1980. We attribute this trend to two sea surface temperature (SST) drivers, warming of the Main Development Region (MDR) relative to the tropical mean, and a trend toward a more La Niña-like equatorial Pacific. Sensitivities come from year-to-year covariability in quasi-Poisson regressions; each driver's contribution is its sensitivity times its trend. Over 1980–2025 the two drivers account for the observed accumulated cyclone energy (ACE) trend of 0.14 ln units per decade. Counting both its direct effect and its effect via the tropical-mean SST, the Pacific trend contributes about 30%; the value is the same for all eight Atlantic indices tested and is 24–31% across three SST datasets. Sensitivities fit on 1950–1979 predict 85% of the post-1980 trend for the baseline index and 104% for MDR minus the South Atlantic. In CanESM5, aerosol forcing explains about 30% of the relative Atlantic warming.

---

## Plain Language Summary

Since about 1980, Atlantic hurricane seasons have become more active. Two ocean changes may explain this. First, the part of the tropical Atlantic where most hurricanes form has warmed faster than the tropical oceans overall. Second, the eastern equatorial Pacific has warmed more slowly than the rest of the tropics, as in a weak, persistent La Niña. La Niña conditions are known to favor Atlantic hurricanes. We measured how strongly hurricane activity responds to each of these changes from one year to the next, and then asked how much of the long-term increase those responses explain. Together, the two changes account for the whole increase. The Pacific accounts for nearly a third of it and the Atlantic for most of the rest. The method works when tested on data it was not fitted to: relationships learned from 1950–1979 correctly predict most of the increase after 1980. A first look at one climate model suggests that the reduction of air pollution over North America and Europe explains roughly a quarter to a third of the faster Atlantic warming.

---

## 1. Introduction

Atlantic tropical cyclone (TC) activity, measured by accumulated cyclone energy (ACE) or by hurricane counts, has risen since about 1980 (Goldenberg et al., 2001). Interpretations differ. The rise has been linked to the Atlantic Multidecadal Variability (AMV), to declining anthropogenic aerosol emissions from North America and Europe (Booth et al., 2012; Dunstone et al., 2013; Murakami, 2022), and to greenhouse warming. Whether the aerosol-driven part of the AMV is as large as models suggest is still debated (Zhang et al., 2013).

Theory and models indicate that what matters for Atlantic TCs is local SST *relative* to the tropical mean, not absolute SST. Relative SST controls potential intensity and vertical wind shear (Vecchi & Soden, 2007; Swanson, 2008; Vecchi et al., 2008; Ramsay & Sobel, 2011). The Pacific matters too. El Niño suppresses Atlantic activity through upper-level westerlies and increased shear (Gray, 1984). Since 1980 the observed equatorial Pacific has trended toward a La Niña-like state, a stronger zonal SST gradient. Most coupled models do not reproduce this trend (Seager et al., 2019), and Sobel et al. (2023) argued that the discrepancy matters for near-term TC risk. The Climate Prediction Center now expresses ENSO as a relative index (RONI; L'Heureux et al., 2024), which removes the tropical-mean warming that would otherwise contaminate trends in Niño3.4.

Here we ask how much of the post-1980 Atlantic TC trend can be attributed to (a) relative Atlantic SST and (b) the relative Pacific trend. We use a simple statistical framework in which sensitivities come from interannual variability. The framework is checked out of sample, across Atlantic index definitions, and across three SST datasets. We then take a first step toward splitting the Atlantic contribution into forced and internal parts.

## 2. Data and Methods

### 2.1 Tropical cyclone data

Annual Atlantic ACE (Bell et al., 2000) and counts of named storms (TS), hurricanes (HU), and major hurricanes (MH) for 1950–2025 are computed from HURDAT2 (Landsea & Franklin, 2013). ACE is the sum of squared maximum winds at 6-hourly synoptic times for tropical and subtropical fixes of at least 34 kt. Subtropical storms are counted, and fixes on the East Pacific side of a divide along the Central American isthmus are excluded. Since 1980, the counts match the Colorado State University season tables exactly, and ACE matches to within 3%.

### 2.2 SST indices

Monthly ERSSTv5 (Huang et al., 2017) is averaged over August–October (ASO) with cos(latitude) weights over ocean points. The baseline predictors are

- **RSST** = MDR (10–20°N, 80–20°W) minus the tropical mean (20°S–20°N);
- **RN34** = Niño3.4 (5°S–5°N, 170–120°W) minus the same tropical mean.

RN34 is the unscaled analogue of RONI. For ASO 1980–2025 it correlates at 0.996 with CPC's published RONI. As alternative Atlantic indices, we use MDR or the basin-masked North Atlantic (0–60°N), each referenced to one of four regions: the tropical mean, the global mean (60°S–60°N; Trenberth & Shea, 2006), the South Atlantic 0–20°S (30°W–10°E), or the South Atlantic 0–60°S. To test sensitivity to the SST dataset, we repeat the analysis with HadISST1.1 (Rayner et al., 2003) and COBE-SST2 (Hirahara et al., 2014), using identical regions and code.

### 2.3 Attribution framework

For each activity metric *Y*, we fit a log-link quasi-Poisson generalized linear model (cf. Villarini et al., 2010),

ln E[*Y*ₜ] = α + β_A RSSTₜ + β_P RN34ₜ + δ *t*.

Because the model includes the linear time term, β_A and β_P come from detrended covariability, not from the coincident trends. Fitting explicitly detrended predictors gives identical coefficients. The contribution of predictor *X* to the trend in ln *Y* is β_X × d*X*/d*t*. We compare it with the observed trend from a Poisson regression of *Y* on year. Uncertainty is estimated with a moving-block bootstrap over years (block length 5, 2000 resamples; Künsch, 1989), and we report 5–95% ranges.

The two predictors are correlated, because both are referenced to the tropical mean: El Niño warms the tropical mean and so lowers RSST. The detrended correlation of RSST with RN34 is −0.51. We therefore also report a **total** Pacific contribution. This includes the indirect path through RSST, using β_P^alone ≈ β_P + β_A γ, where γ is the detrended regression slope of RSST on RN34. This identity is exact for least squares and approximate for the GLM. Counting the indirect path in this way treats the RN34–RSST covariance as Pacific-driven.

### 2.4 Out-of-sample test

The central assumption is that interannual sensitivities also apply to multidecadal trends. To test it, we fit the sensitivities on 1950–1979 and multiply them by the 1980–2025 predictor trends ("forward"). We also do the reverse: fit on 1980–2025 and hindcast 1950–1979. Uncertainty comes from independent block bootstraps of each period.

### 2.5 Forced response in a climate model

We compute the same indices from CanESM5 (Swart et al., 2019) DAMIP single-forcing experiments (Gillett et al., 2016): hist-aer, hist-GHG and hist-nat, extended to 2025 with the corresponding ssp245 runs. We also use historical/ssp245 runs with all forcings. Indices are calculated from monthly `ts` over cells with land fraction below 50%, floored at −1.8 °C under sea ice. We use 10 members per experiment through 2025 and 15–25 through 2020.

## 3. Results

### 3.1 In-sample attribution, 1980–2025

Over 1980–2025, RSST rose by +0.130 K decade⁻¹ and RN34 fell by −0.141 K decade⁻¹, i.e., toward La Niña (Figure 1a). ln(ACE) increased by 0.140 decade⁻¹ (5–95%: 0.041–0.257), about 15% per decade. The ACE sensitivities are β_A = 1.06 K⁻¹ and β_P = −0.13 K⁻¹. RSST accounts for 98% of the observed trend and RN34 directly for 13% (Figure 1b). RSST's contribution exceeds RN34's in 97% of bootstrap resamples, and RN34's contribution is positive in 88%. The hurricane trend is similarly well explained (109% / 21%), the major-hurricane trend less so (62% / 15%), and the named-storm trend only about half (48% / 6%). The named-storm shortfall is consistent with improved detection of short-lived, weak storms (Landsea, 2007; Vecchi & Knutson, 2008).

The ACE result is robust to using JASO instead of ASO (76% / 12%), a 30°S–30°N tropical mean (87% / 18%), and CPC's RONI in place of RN34 (98% / 13%). It is also robust to the detrending method: high-pass filtering, first differencing, or OLS on detrended ln(ACE) give β_A from 1.02 to 1.36 K⁻¹. The Pacific share grows with later start years, from 5% (1970–2025) to 19% (1985–2025), as the La Niña-like trend strengthens. Ending the record in 2020 instead of 2025 lowers the baseline split to 76% / 9%, because 2021–2025 includes record MDR warmth and persistent La Niña conditions.

### 3.2 How much of the attribution depends on the Atlantic index

The direct Pacific share depends strongly on how relative Atlantic SST is defined (Table 1). When RN34 is the only predictor, its coefficient is −0.30 K⁻¹, more than twice the joint estimate. Part of the ENSO signal is carried by MDR − tropical mean, because the two share the tropical-mean reference (γ = −0.17). With MDR − South Atlantic 0–20°S, which is weakly and positively correlated with RN34, β_P stays near −0.33 K⁻¹ and the direct Pacific share rises to 33%.

The **total** Pacific share avoids this ambiguity. Adding the indirect path gives 30–31% for all eight Atlantic indices (Table 1), equal to the RN34-only regression. The direct share (10–34%) simply tracks how correlated each Atlantic index is with RN34 (−0.66 to +0.18). The Atlantic share is much less certain. It ranges from 52% to 127% across indices, and its bootstrap ranges are wide (25–251% for the baseline).

### 3.3 Out-of-sample prediction

Forward prediction is a stringent test, because the two periods have trends of opposite sign. Over 1950–1979, RSST fell (−0.165 K decade⁻¹) while RN34 had almost no trend. Sensitivities fit on 1950–1979 (β_A = 0.94 ± 0.44, β_P = 0.01 ± 0.13 K⁻¹) predict a 1980–2025 ln(ACE) trend of +0.119 decade⁻¹ (5–95%: 0.069–0.259) against an observed +0.140, or 85%. Reverse hindcasting recovers 77% of the observed 1950–1979 decline (−0.176 vs. −0.229 decade⁻¹). Hurricanes and major hurricanes are predicted within uncertainty in both directions. Named storms are not: the forward prediction is 0.00 against an observed +0.17 decade⁻¹, again pointing to changes in detection rather than climate.

Two indices behave differently out of sample (Table 1). **MDR − South Atlantic 0–60°S** is the most stable. It is nearly uncorrelated with RN34 (−0.05), its β_A barely changes between periods (0.75 vs. 0.78 K⁻¹), and it predicts 104% (forward) and 102% (reverse) of the ACE trend. Its in-sample split is 91% Atlantic and 29% Pacific. **Whole-North-Atlantic (0–60°N) indices fail the forward test**, recovering only 4–66% of the trend, because their pre-1980 sensitivity is near zero. This holds even for 0–30°N alone. Only the MDR carries a stable interannual TC signal. Basin-wide AMV-style indices fit the recent trend well in sample, but that fit does not show they are the cause.

The Pacific sensitivity is also period-dependent. β_P alone is −0.12 K⁻¹ for 1950–1979 and −0.30 K⁻¹ for 1980–2025, so the Pacific share rests on post-1980 data.

### 3.4 SST-dataset dependence

The Atlantic side of the attribution is consistent across datasets (Table 2). The 1980–2025 RSST trend is 0.128–0.139 K decade⁻¹, β_A is 0.94–1.06 K⁻¹, and both the baseline index and MDR − South Atlantic 0–60°S pass the forward test in all three datasets (82–113%). The Pacific side differs more. HadISST's tropical mean warms less after 1980 (+0.094 K decade⁻¹, vs. +0.118 for ERSSTv5 and +0.130 for COBE-SST2), which weakens its relative Niño3.4 trend to −0.110 K decade⁻¹. The total Pacific share is accordingly 24–25% with HadISST, compared with 30–31% with ERSSTv5 and COBE-SST2. Over 1950–2025 the ordering reverses: HadISST and COBE-SST2 are both more La Niña-like than ERSSTv5. The 1950–1979 hindcast is weakest with COBE-SST2 (52% for the baseline index).

### 3.5 A first look at forced versus internal Atlantic warming

Splitting the RSST contribution into its forced and internal parts requires climate models. In CanESM5, the unscaled ensemble-mean RSST trend over 1980–2025 is +0.057 K decade⁻¹ with all forcings, or 44% of the observed trend, for MDR − tropical mean (Figure 2). The observed trend lies above the 95th percentile of individual members. For MDR − South Atlantic 0–60°S the model gives +0.140 K decade⁻¹, or 85% of the observed trend. In both indices the aerosol-only response is about +0.04 K decade⁻¹, or 26–31% of the observed RSST trend. Multiplied by the observed sensitivities, this implies an aerosol contribution of about 23–30% of the observed ACE trend. The model's forced response does not reproduce the observed RSST minimum of the 1970s–1980s and the recovery that followed (Figure 2). In addition, the single-forcing responses for the 0–60°S index sum to less than the all-forcing response (0.095 vs. 0.140 K decade⁻¹).

We also tried an optimal-fingerprint-style scaling (total least squares regression of the observed indices on the three forced responses). It did not give usable results for this model. The scaling factors were implausible, and a perfect-model test using all-forcing members as pseudo-observations failed. The reason is that the forced RSST signals (0.01–0.04 K decade⁻¹) are small compared with the spread of 46-year trends from internal variability (~0.04 K decade⁻¹), and they resemble one another in time. Relative SST indices remove much of the forced warming by design, which makes them hard targets for detection and attribution. We therefore treat the CanESM5 numbers as indicative only.

## 4. Discussion and Conclusions

Statistically, the post-1980 increase in Atlantic ACE is fully accounted for by relative MDR warming together with a La Niña-like trend in the relative equatorial Pacific. Counting both direct and indirect paths, the Pacific trend accounts for about 30% (24–31% across datasets). The rest comes from Atlantic relative warming, which is poorly constrained in magnitude but robustly positive. The framework is not merely a fit to coincident trends. Interannual sensitivities from 1950–1979, a period with opposite-signed trends, predict most of the post-1980 increase, and with the MDR − South Atlantic 0–60°S index they predict all of it.

The results bear on three issues. First, they support the relative-SST view of Atlantic TC activity, with a refinement: only the MDR shows a TC sensitivity that is stable across periods, whereas the basin-wide North Atlantic does not. Second, if the La Niña-like Pacific trend is forced but missing from models (Seager et al., 2019), or internal and therefore likely to reverse, about a third of the recent Atlantic increase depends on a feature that coupled models do not simulate (Sobel et al., 2023). Third, the Pacific sensitivity was weak before 1980, so the Pacific share rests on 46 years of data and is less certain than the Atlantic sensitivity.

The framework has limitations. Attributions to statistical predictors are not causal. The indirect Pacific path assumes that the Pacific drives the RN34–RSST covariance, which pacemaker experiments could test. The HURDAT2 record contains inhomogeneities, which matter most for named-storm counts. The forced-response estimate comes from a single model and is unscaled. A multi-model DAMIP analysis, using model spread as the uncertainty and a scaling approach that passes perfect-model tests, is the next step. Even so, the present results suggest a simple decomposition of the post-1980 increase in Atlantic ACE: about a third comes from the Pacific, and most of the remainder from relative MDR warming, of which a fraction (perhaps a third) may be aerosol-forced.

---

## Figures and Tables

![Figure 1](../outputs/fig_attribution_rebuilt.png)

**Figure 1.** (a) Atlantic ACE (bars), ASO MDR − tropical-mean SST (red), and Niño3.4 − tropical-mean SST (blue), 1980–2025, with linear trends (dashed). (b) Contributions of relative Atlantic SST and RN34 to the 1980–2025 ln(ACE) trend, compared with the observed trend, for MDR − tropical mean and MDR − South Atlantic (0–20°S). Whiskers are 5–95% block-bootstrap ranges. ERSSTv5.

![Figure 2](../outputs/fig_forced_CanESM5.png)

**Figure 2.** Observed (black; 5-yr running mean) and CanESM5 ASO relative SST anomalies relative to 1950–1979, for (top) MDR − tropical mean and (bottom) MDR − South Atlantic 0–60°S. Colored lines are unscaled ensemble means of the aerosol-only, GHG-only and natural-only experiments. The dashed line and shading are the all-forcing ensemble mean and its single-member 5–95% range. The right panels show 1980–2025 trends; whiskers are single-member 5–95% ranges.

**Table 1.** ACE attribution, 1980–2025 (ERSSTv5, ASO), by Atlantic index. RN34 = Niño3.4 − 20°S–20°N throughout. "Pac. total" includes the path from RN34 to the Atlantic index. OOS = predicted/observed ACE trend, fitting on 1950–1979 and predicting 1980–2025 (fwd), or the reverse (rev).

| Atlantic region | Reference | β_A (K⁻¹) | Detr. corr. with RN34 | Atl. share [5–95%] | Pac. direct | Pac. total | OOS fwd / rev |
|---|---|---|---|---|---|---|---|
| MDR | 20°S–20°N | 1.06 ± 0.28 | −0.51 | 98% [25, 251] | 13% | 31% | 85 / 77% |
| MDR | 60°S–60°N | 1.05 ± 0.27 | −0.27 | 75% [17, 206] | 22% | 31% | 77 / 66% |
| MDR | S. Atl. 0–20°S | 0.47 ± 0.19 | +0.15 | 52% [5, 142] | 33% | 30% | 53 / 46% |
| MDR | S. Atl. 0–60°S | 0.78 ± 0.23 | −0.05 | 91% [18, 263] | 29% | 30% | 104 / 102% |
| N. Atl. 0–60°N | 20°S–20°N | 1.24 ± 0.44 | −0.66 | 123% [20, 284] | 10% | 31% | 14 / 93% |
| N. Atl. 0–60°N | 60°S–60°N | 1.57 ± 0.45 | −0.42 | 123% [35, 300] | 18% | 31% | 4 / 102% |
| N. Atl. 0–60°N | S. Atl. 0–20°S | 0.48 ± 0.25 | +0.18 | 56% [−4, 149] | 34% | 30% | 36 / 48% |
| N. Atl. 0–60°N | S. Atl. 0–60°S | 1.03 ± 0.36 | −0.07 | 127% [21, 337] | 29% | 31% | 66 / 135% |

**Table 2.** Sensitivity of the ACE attribution to the SST dataset (1980–2025 unless stated otherwise). Trends in K decade⁻¹.

| | ERSSTv5 | HadISST1.1 | COBE-SST2 |
|---|---|---|---|
| RN34 trend, 1980–2025 / 1950–2025 | −0.141 / −0.049 | −0.110 / −0.065 | −0.140 / −0.064 |
| RSST trend | +0.130 | +0.128 | +0.139 |
| β_A / β_P (β_P alone), K⁻¹ | 1.06 / −0.13 (−0.30) | 1.01 / −0.16 (−0.31) | 0.94 / −0.14 (−0.30) |
| Baseline: Atlantic / Pacific direct / Pacific total | 98 / 13 / 31% | 92 / 13 / 24% | 93 / 14 / 31% |
| MDR − S. Atl. 0–60°S: Atlantic / Pacific | 91 / 29% | 89 / 24% | 104 / 27% |
| Pacific total, all eight indices | 30–31% | 24–25% | 30–31% |
| OOS fwd / rev, baseline | 85 / 77% | 100 / 74% | 106 / 52% |
| OOS fwd / rev, MDR − S. Atl. 0–60°S | 104 / 102% | 82 / 90% | 113 / 71% |

---

## Open Research

HURDAT2 is available from the NOAA National Hurricane Center (https://www.nhc.noaa.gov/data/hurdat/; file `hurdat2-1851-2025-092326.txt`). ERSSTv5 and COBE-SST2 were obtained from the NOAA PSL THREDDS server (https://psl.noaa.gov/data/gridded/). HadISST1.1 is available from the Met Office Hadley Centre (https://www.metoffice.gov.uk/hadobs/hadisst/). CPC RONI is available from the NOAA Climate Prediction Center. CMIP6 DAMIP and ScenarioMIP output for CanESM5 was obtained from ESGF and the Pangeo CMIP6 cloud catalog. The analysis code (`tcattr`), including source URLs and checksums of all inputs, is available at **[repository / Zenodo DOI to be added]**.

## Acknowledgments

**[Funding and acknowledgments.]** We acknowledge the World Climate Research Programme, which coordinated CMIP6, and the CCCma modeling group for producing and making available the CanESM5 output.

## References

Bell, G. D., Halpert, M. S., Schnell, R. C., Higgins, R. W., Lawrimore, J., Kousky, V. E., et al. (2000). Climate assessment for 1999. *Bulletin of the American Meteorological Society, 81*(6), S1–S50.

Booth, B. B. B., Dunstone, N. J., Halloran, P. R., Andrews, T., & Bellouin, N. (2012). Aerosols implicated as a prime driver of twentieth-century North Atlantic climate variability. *Nature, 484*, 228–232.

Dunstone, N. J., Smith, D. M., Booth, B. B. B., Hermanson, L., & Eade, R. (2013). Anthropogenic aerosol forcing of Atlantic tropical storms. *Nature Geoscience, 6*, 534–539.

Gillett, N. P., Shiogama, H., Funke, B., Hegerl, G., Knutti, R., Matthes, K., et al. (2016). The Detection and Attribution Model Intercomparison Project (DAMIP v1.0) contribution to CMIP6. *Geoscientific Model Development, 9*, 3685–3697.

Goldenberg, S. B., Landsea, C. W., Mestas-Nuñez, A. M., & Gray, W. M. (2001). The recent increase in Atlantic hurricane activity: Causes and implications. *Science, 293*, 474–479.

Gray, W. M. (1984). Atlantic seasonal hurricane frequency. Part I: El Niño and 30 mb quasi-biennial oscillation influences. *Monthly Weather Review, 112*, 1649–1668.

Hirahara, S., Ishii, M., & Fukuda, Y. (2014). Centennial-scale sea surface temperature analysis and its uncertainty. *Journal of Climate, 27*, 57–75.

Huang, B., Thorne, P. W., Banzon, V. F., Boyer, T., Chepurin, G., Lawrimore, J. H., et al. (2017). Extended Reconstructed Sea Surface Temperature, version 5 (ERSSTv5): Upgrades, validations, and intercomparisons. *Journal of Climate, 30*, 8179–8205.

Künsch, H. R. (1989). The jackknife and the bootstrap for general stationary observations. *Annals of Statistics, 17*, 1217–1241.

Landsea, C. W. (2007). Counting Atlantic tropical cyclones back to 1900. *Eos, 88*(18), 197–202.

Landsea, C. W., & Franklin, J. L. (2013). Atlantic hurricane database uncertainty and presentation of a new database format. *Monthly Weather Review, 141*, 3576–3592.

L'Heureux, M. L., Tippett, M. K., Wheeler, M. C., Nguyen, H., Narsey, S., Johnson, N., et al. (2024). A relative sea surface temperature index for classifying ENSO events in a changing climate. *Journal of Climate, 37*, 1197–1211.

Murakami, H. (2022). Substantial global influence of anthropogenic aerosols on tropical cyclones over the past 40 years. *Science Advances, 8*, eabn9493.

Ramsay, H. A., & Sobel, A. H. (2011). Effects of relative and absolute sea surface temperature on tropical cyclone potential intensity using a single-column model. *Journal of Climate, 24*, 183–193.

Rayner, N. A., Parker, D. E., Horton, E. B., Folland, C. K., Alexander, L. V., Rowell, D. P., et al. (2003). Global analyses of sea surface temperature, sea ice, and night marine air temperature since the late nineteenth century. *Journal of Geophysical Research, 108*(D14), 4407.

Seager, R., Cane, M., Henderson, N., Lee, D.-E., Abernathey, R., & Zhang, H. (2019). Strengthening tropical Pacific zonal sea surface temperature gradient consistent with rising greenhouse gases. *Nature Climate Change, 9*, 517–522.

Sobel, A. H., Lee, C.-Y., Bowen, S. G., Camargo, S. J., Cane, M. A., Clement, A., et al. (2023). Near-term tropical cyclone risk and coupled Earth system model biases. *Proceedings of the National Academy of Sciences, 120*(33), e2209631120.

Swanson, K. L. (2008). Nonlocality of Atlantic tropical cyclone intensities. *Geochemistry, Geophysics, Geosystems, 9*, Q04V01.

Swart, N. C., Cole, J. N. S., Kharin, V. V., Lazare, M., Scinocca, J. F., Gillett, N. P., et al. (2019). The Canadian Earth System Model version 5 (CanESM5.0.3). *Geoscientific Model Development, 12*, 4823–4873.

Trenberth, K. E., & Shea, D. J. (2006). Atlantic hurricanes and natural variability in 2005. *Geophysical Research Letters, 33*, L12704.

Vecchi, G. A., & Knutson, T. R. (2008). On estimates of historical North Atlantic tropical cyclone activity. *Journal of Climate, 21*, 3580–3600.

Vecchi, G. A., & Soden, B. J. (2007). Effect of remote sea surface temperature change on tropical cyclone potential intensity. *Nature, 450*, 1066–1070.

Vecchi, G. A., Swanson, K. L., & Soden, B. J. (2008). Whither hurricane activity? *Science, 322*, 687–689.

Villarini, G., Vecchi, G. A., & Smith, J. A. (2010). Modeling the dependence of tropical storm counts in the North Atlantic basin on climate indices. *Monthly Weather Review, 138*, 2681–2705.

Zhang, R., Delworth, T. L., Sutton, R., Hodson, D. L. R., Dixon, K. W., Held, I. M., et al. (2013). Have aerosols caused the observed Atlantic multidecadal variability? *Journal of the Atmospheric Sciences, 70*, 1135–1144.
