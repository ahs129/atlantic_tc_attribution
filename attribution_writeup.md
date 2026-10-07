# Atlantic hurricane activity since 1980: Atlantic relative SST vs. the La Niña-like Pacific trend

*First-pass statistical attribution. Data, code, and figure are in this folder.*

## Question
How much of the post-1980 upward trend in North Atlantic TC activity comes from (a) the rising MDR SST relative to the tropical mean (or the South Atlantic), and how much from (b) the trend toward a more La Niña-like equatorial Pacific?

## Data
- **TC activity:** Annual ACE and counts of named storms (TS), hurricanes (HU), and major hurricanes (MH) for 1950–2025. These come from HURDAT2 via the CSU season tables.
- **SST:** ERSSTv5 monthly fields from the PSL THREDDS server, area-averaged with cos(lat) weights and averaged over Aug–Oct (ASO).
  - MDR: 10–20°N, 80–20°W
  - Tropical mean: 20°S–20°N, all longitudes. 30°S–30°N was tested as a variant.
  - South Atlantic: 0–20°S, 30°W–10°E
  - Niño3.4: 5°S–5°N, 170–120°W
- **Predictors:**
  - RSST = MDR − tropical mean (or MDR − South Atlantic)
  - RN34 = Niño3.4 − tropical mean. This is the unscaled analogue of CPC's RONI. For ASO 1980–2025 it correlates 0.996 with CPC's published RONI, which checks the area averaging.

## Method
1. **Sensitivities from year-to-year variability.** I fit a log-link (quasi-)Poisson regression of each activity metric on RSST and RN34, with a linear time term included. The time term means the coefficients come from detrended covariability, not from the trends themselves. Fits without the time term and OLS fits of ACE gave similar results.
2. **Attribution.** Each predictor's contribution to the trend in ln(activity) is its coefficient times that predictor's linear trend over 1980–2025. These contributions are compared with the observed trend in ln(activity), which is also estimated by Poisson regression on year.
3. **Uncertainty.** I used a moving-block bootstrap over years (block length 5, 2000 resamples) and report 5–95% ranges.

## Results (1980–2025, ASO)

The two predictors trend as hypothesized:
- RSST rose by +0.13 K/decade.
- RN34 fell by −0.14 K/decade, i.e. toward La Niña.

Their detrended year-to-year correlation is −0.51.

| Metric | Observed trend (ln units/decade) | RSST share | RN34 share | Sum |
|---|---|---|---|---|
| ACE | 0.14 | ~97% | ~14% | ~111% |
| Hurricanes | 0.10 | ~109% | ~21% | ~130% |
| Major hurricanes | 0.19 | ~62% | ~15% | ~77% |
| Named storms | 0.17 | ~48% | ~6% | ~53% |

*RSST = MDR − tropical mean in this table.*

With **MDR − South Atlantic** as the Atlantic predictor, the split is much more even. For ACE, RSST accounts for ~51% and RN34 for ~34%.

The ACE results with MDR − tropical mean were robust to:
- the season (JASO instead of ASO): RSST ~76%, RN34 ~13%
- the tropical band (30°S–30°N instead of 20°S–20°N): ~87% / ~18%
- using CPC RONI instead of my RN34: ~98% / ~13%
- the start year: the RN34 share rises from 4% (start 1970) to 20% (start 1985) as the Pacific trend strengthens

In the bootstrap with MDR − tropical mean:
- the RSST contribution exceeds the RN34 contribution in 97% of resamples
- the RN34 contribution is positive in 88% (ACE) to 96% (hurricanes) of resamples

![](fig_attribution.png)

## Interpretation and caveats

1. **The headline split depends on how "relative Atlantic SST" is defined, and the reason matters.** MDR − tropical mean is itself partly an ENSO index. After El Niño the tropical mean warms, so RSST falls. In the multiple regression, RSST therefore takes credit for some of the ENSO signal, which shrinks the RN34 coefficient (−0.14 per K, vs. −0.31 when RN34 is the only predictor). MDR − South Atlantic is nearly uncorrelated with ENSO, so RN34 keeps its full coefficient. A fair range for the Pacific share of the ACE trend is about **15–35%**, with the Atlantic relative warming accounting for most of the rest.
2. **Mediation.** A detrended regression of RSST on RN34 gives a slope of −0.17. That implies about 18% of the RSST trend could be a downstream effect of the Pacific trend, because a La Niña-like Pacific cools the tropical mean. Counting that pathway raises the Pacific share for MDR − tropical mean to roughly 30%. This mixes causality with plain covariance, though; a model experiment (e.g., pacemaker runs) would separate them properly.
3. **Interannual vs. decadal sensitivity.** The method assumes the year-to-year sensitivities also apply to the multidecadal trends. That is plausible for the RSST/shear/MPI mechanisms but untested here. Fitting the sensitivity on 1950–1979 only and predicting the post-1980 trend would test it out of sample.
4. **Counts vs. intensity metrics.** The predictors explain most of the ACE and hurricane trends but only about half of the named-storm trend. That is consistent with known detection improvements for short-lived and weak storms.
5. **Aerosols.** The natural next step is a two-stage version. First, regress RSST on an aerosol forcing proxy or on single-forcing large-ensemble means (e.g., CMIP6 hist-aer) to split the RSST trend into its aerosol, greenhouse-gas, and internal parts. Then apply the TC sensitivities above. Murakami (2022) used model experiments to attribute much of the post-1980 Atlantic increase to reduced US/European aerosols.

## Files
- `data/ersst5_seasonal.csv`: ASO and JASO regional means, 1950–2025
- `data/atlantic_tc.csv`: Atlantic ACE, TS, HU, and MH counts, 1950–2025
- `data/cpc_roni_aso.csv`: CPC RONI for ASO, 1980–2025
- `code/attrib.py`: model and bootstrap code
- `code/run*.py`: the scripts that produce the numbers above
- `code/fig.py`: the figure script

## Key references
- Vecchi & Soden (2007), *Nature*: relative SST and TC potential intensity
- Villarini, Vecchi & Smith (2010), *J. Climate*: Poisson regression of Atlantic storm counts on climate indices
- Murakami (2022), *Science Advances*: anthropogenic aerosols and TCs over 1980–2020
- Sobel et al. (2023), *PNAS* 120(33): La Niña-like observed trend vs. model projections, and implications for TC risk
- CPC (2026): adoption of the Relative Oceanic Niño Index
