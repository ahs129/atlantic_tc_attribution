# Session notes

A running log of what was done, why, and results that aren't stored anywhere else.
CLAUDE.md holds the current state of the project; this file holds the history and reasoning.

## 2026-10-07: pipeline rebuild, out-of-sample tests, index sensitivity

Full readable transcript: [session_2026-10-07_transcript.md](session_2026-10-07_transcript.md).
The raw app export (`session-export-1791395383847.zip`) is in ~/Downloads.

### 1. Rebuilt the first pass as a reproducible pipeline
- **What:** the `tcattr` package (uv project). Data now come straight from the sources (HURDAT2, ERSSTv5 over OPeNDAP, CPC RONI). Hand-rolled IRLS is replaced by a statsmodels quasi-Poisson GLM. Paths are relative.
- **Check:** on the frozen first-pass tables (`data/legacy/`), every key result in CLAUDE.md reproduces exactly. Regression tests in `tests/` enforce this.
- **Rebuilt data:** results agree within ~1 percentage point. The baseline ACE split is 98% / 13%, vs 97% / 14% on the legacy data.
- **Data decisions and why:**
  - *Subtropical storms count* toward ACE and named storms. This matches the CSU table the first pass used, and without it the counts don't match.
  - *East Pacific portions of crossover storms are dropped,* using a hand-drawn divide along Central America. Without it, Bonnie 2022 adds 16 ACE and a hurricane.
  - Since 1980, HURDAT2 counts match the CSU table exactly; ACE is within 3%. Before 1976 the values differ more, because the HURDAT reanalysis now runs through 1975.
  - *ERSST is fetched in 5-year chunks.* One big OPeNDAP request silently returned all zeros. Each chunk is now sanity-checked.

### 2. Out-of-sample test
- **Why:** the 1980–2025 attribution takes the sensitivities, trends and observed trend all from the same years. That can't test whether year-to-year sensitivities also apply to multidecadal trends.
- **How:** fit on 1950–79 and predict the 1980–2025 trend (forward); fit on 1980–2025 and hindcast 1950–79 (reverse).
- **Result (ACE, MDR − tropical mean):**
  - Forward: predicted +0.119 vs observed +0.140 ln/decade (85%).
  - Reverse: predicted −0.176 vs observed −0.229 (77%).
  - Hurricanes and major hurricanes are also OK both ways.
  - Named storms fail: forward prediction ~0 vs observed +0.17. This is consistent with detection improvements.
- **The RN34 sensitivity is unstable:** ~0 before 1980 (−0.12 alone) vs −0.13 after (−0.30 alone).

### 3. Why the Pacific coefficient depends on the Atlantic index (explanation)
- Coefficients are partial effects. The baseline Atlantic index (MDR − tropical mean) shares the tropical mean with RN34, so it partly acts as an ENSO index (detrended corr −0.51).
- The identity β_RN34(alone) ≈ β_RN34(joint) + β_RSST(joint) × γ splits the total ENSO effect (≈ −0.30/K) into the part carried by the Atlantic index and the direct part. Here γ is the detrended slope of RSST on RN34. The identity is exact for OLS and approximate for the log-link GLM.
- Counting the indirect path, the Pacific share is ~30% regardless of index. This is now slide 10 of the deck.

### 4. Atlantic-index sensitivity (Adam's suggestion: AMO-style indices)
- **Indices added:**
  - North Atlantic 0–60N (basin mask, including the Gulf of Mexico and Caribbean)
  - South Atlantic 0–60S
  - Global 60S–60N (Trenberth & Shea 2006)
- **Definitions:** the Enfield AMO can't be used, because it's detrended. Adam's North-minus-South version is closer to an interhemispheric gradient.
- **Mask fixes found by plotting:** the Great Lakes, the Chilean Pacific coast, and the Gulf of Tehuantepec had been included.
- **Mask check:** detrended North Atlantic ASO correlates 0.88 with PSL's AMO.
- **Results** (`outputs/atlantic_index_variants_rebuilt.md`, deck slides 11 and 15):
  - Pacific total share is 30–31% for all 8 indices; the direct share is 10–34%.
  - Atlantic share ranges from 52% to 127% and is very uncertain (bootstrap 5–95% e.g. 25–251%).
  - **MDR − S. Atl 0–60S is the cleanest index:**
    - corr with RN34 is −0.05
    - β is 0.75 vs 0.78 across periods
    - out-of-sample forward/reverse is 104% / 102%
    - shares are ~91% Atlantic / 29% Pacific
  - North Atlantic 0–60N indices fail the forward test: β ≈ 0 before 1980, even for 0–30N alone, so the subpolar region isn't the cause.

### 5. Detrending check (one-off; not in the pipeline)
Adam asked whether the indices are detrended before the regressions, to avoid double counting.

**Answer:** yes, effectively. The GLM includes a linear time term, which is equivalent to detrending. Fitting on explicitly detrended predictors with the time term gives identical coefficients.

Comparison (ACE, 1980–2025; β Atlantic / Pacific per K, then shares of the observed trend):

| Approach | MDR − trop: β | shares | MDR − S. Atl 0–60S: β | shares |
|---|---|---|---|---|
| Pipeline: raw predictors + time term | 1.06 / −0.13 | 98% / 13% | 0.78 / −0.29 | 91% / 29% |
| Detrended predictors + time term | 1.06 / −0.13 | 98% / 13% | 0.78 / −0.29 | 91% / 29% |
| Detrended predictors, no time term | 1.08 / −0.12 | 99% / 12% | 0.78 / −0.28 | 91% / 28% |
| OLS on detrended ln(ACE) | 1.17 / −0.17 | 108% / 17% | 0.76 / −0.35 | 89% / 35% |
| 11-yr high-pass filter, OLS | 1.36 / −0.15 | 125% / 15% | 0.84 / −0.35 | 98% / 35% |
| First differences, OLS | 1.20 / −0.16 | 111% / 16% | 0.67 / −0.32 | 78% / 32% |
| No detrending at all | 1.02 / −0.13 | 94% / 14% | 0.73 / −0.28 | 85% / 29% |

**Takeaways:**
- Trends have little influence on the fitted β.
- Removing low-frequency variability makes the baseline Atlantic β *larger*, not smaller.
- The conclusions hold under every version of detrending.

**Possible follow-up:** add a high-pass/differenced option to the pipeline.

### Other
- **Deck:** `outputs/Atlantic_TC_attribution_AGU_rebuilt.pptx` (17 slides) is generated by `uv run tcattr deck`. It's for Adam's own use, not a talk, so its length doesn't matter. The Villarini et al. (2010) citation was changed from *J. Climate* to *Mon. Wea. Rev.*, which is still to be confirmed.
- **Git:** first commit `6d41b95` on `main`. There is no remote yet; a GitHub backup is optional.

### Open next steps
1. Aerosol/GHG/internal split of RSST using CMIP6 DAMIP single-forcing runs, with a CESM2 single-forcing ensemble check (see CLAUDE.md). Consider using MDR − S. Atl 0–60S alongside the baseline index.
2. Optional: a high-pass/differenced sensitivity option in the pipeline.

## 2026-10-07/08: aerosol split started (CanESM5), then SST-dataset sensitivity

### 1. Plan for the aerosol split (agreed defaults)
- **Indices:** run both the baseline and MDR − S. Atl. 0–60S.
- **Scaling regression:** total least squares (TLS), with OLS alongside for comparison.
- **Models:** require ≥3 members per experiment.
- **CESM2 single-forcing ensemble:** last.
- **Order:** Adam asked to do one model first and look before scaling up. He's fine with stopping the analysis at 2020 where the 2021–25 extensions are missing.

### 2. CMIP6 availability survey
`outputs/cmip6_damip_availability.md`.
- **Where the data are:**
  - Pangeo's cloud catalogs have the hist-* runs only.
  - The ssp245-aer/GHG/nat extensions are only on ESGF. The DKRZ and ORNL indexes each list different subsets.
- **Complete through 2025:** only CanESM5, GISS-E2-1-G and MIROC6.
- **Complete through 2020:** about 9 more models.
- **Note:** some groups end their hist-* runs in 2014 (GISS, CESM2, MPI).

### 3. CanESM5 first look (now paused)
- **Data:**
  - p1 physics only; CanESM5's p1 and p2 variants shouldn't be mixed.
  - 135 runs.
  - ESGF sometimes returns 404 for OPeNDAP, so there's now an HTTP-download fallback.
- **The scaling regression doesn't work for this model.**
  - TLS factors are implausible (e.g. 4.2 / 8.3 / −3.9).
  - The perfect-model test fails (factors from −110 to +170 on the baseline index).
  - Cause: forced RSST signals are small (0.01–0.04 K/decade) next to the internal 46-year trend spread (~0.04), and they're similar in shape.
- **Explanation given to Adam:** scaling uses observations to correct the *amplitude* of each forced response while trusting the model for its *shape*.
- **Unscaled trends (1980–2025, K/decade):**

  | | Observed | Aerosol | All forcings |
  |---|---|---|---|
  | MDR − trop | +0.130 | +0.040 | +0.057 |
  | MDR − S. Atl. 0–60S | +0.164 | +0.042 | +0.140 |

  So aerosols give about 26–31% of the RSST trend in this model. The model's forced response lacks the observed 1960s–80s dip and recovery.
- **Unexplained gap:** on the 0–60S index, all-forcing (0.140) exceeds the sum of the three single forcings (0.095). This is possibly ozone, to be checked in other models.
- **Status:** paused at Adam's request. Options when resuming are recorded in CLAUDE.md.

### 4. Observations stopped at 2020 instead of 2025 (one-off check)

| | ERSST 1980–2025 | ERSST 1980–2020 |
|---|---|---|
| ACE ln trend per decade | +0.140 | +0.162 |
| Baseline shares: Atlantic / Pacific / Pacific total | 98% / 13% / 31% | 76% / 9% / 25% |
| MDR − S. Atl. 0–60S shares: Atlantic / Pacific | 91% / 29% | 87% / 21% |

The 2021–25 years matter: they add record MDR warmth and lengthen the La Niña-like trend.

### 5. HadISST1.1 instead of ERSSTv5 (`--source hadisst`)
Adam recalled that HadISST has a stronger La Niña-like trend.
- **His recollection holds for 1950–2025:** RN34 −0.065 vs −0.049 K/decade.
- **It's the reverse for 1980–2025:** −0.110 vs −0.141. HadISST's tropical mean warms less (+0.094 vs +0.118).
- **RSST is nearly identical:** +0.128 vs +0.130.
- **ACE, 1980–2025:**

  | | ERSST | HadISST |
  |---|---|---|
  | Baseline shares: Atlantic / Pacific / Pacific total | 98% / 13% / 31% | 92% / 13% / 24% |
  | Pacific total share, all 8 indices | 30–31% | 24–25% |
  | Out-of-sample, baseline (forward / reverse) | 85% / 77% | 100% / 74% |
  | Out-of-sample, MDR − S. Atl. 0–60S | 104% / 102% | 82% / 90% |

- **Interpretation:** the dataset is a real source of uncertainty for the Pacific share (~24–31%). The Atlantic side is robust.

### 6. COBE-SST2 as a third dataset (`--source cobe`)
- **Post-1980, COBE matches ERSST, not HadISST:**
  - RN34 trend −0.140 K/decade.
  - Pacific total share 30–31% for all 8 indices.
  - Baseline shares 93% / 14% / 31%.
- **Over 1950–2025, COBE matches HadISST:** RN34 trend −0.064, more La Niña-like than ERSST's −0.049.
- **So HadISST is the post-1980 outlier,** because its tropical mean warms less (+0.094 vs +0.118 ERSST, +0.130 COBE).
- **Out of sample, the forward test passes for MDR indices in all datasets** (85–113%).
  - The reverse hindcast is weaker with COBE: 52% (baseline) and 71% (0–60S).
  - The whole-North-Atlantic indices still fail forward in all three datasets.
- Three-dataset table in CLAUDE.md.

### Open next steps
1. Resume the aerosol split (unscaled multi-model and/or better-posed scaling; MIROC6 next).
2. Optional: a high-pass/differenced sensitivity option in the pipeline.

## 2026-10-22 to 2026-12-02: GRL paper, peer-review revision, public release

### 1. GRL / arXiv draft (`paper/`)
- AGU `agujournal2019` LaTeX (`grl_paper.tex`) with a Markdown mirror (`grl_draft.md`); every number comes from `tcattr`.
- Adam dropped the aerosol (CanESM5) section and the SST-trend attribution framing: the aerosol split is not needed for this paper and stays on hold.

### 2. Revision after a ChatGPT peer review (2026-10-29/30)
- Added the non-overlapping decomposition (`model.decompose`, `bootstrap_decomposition`): Atlantic net 80% [22, 182], Pacific total 31% [7, 63], time term −11% (rebuilt ERSST, baseline). Details in CLAUDE.md.
- Added the Pacific-share uncertainty range and the alternative-estimator (Gamma GLM, OLS) and block-length (3–10) checks.

### 3. Finishing for arXiv (2026-12-01/02)
- All 25 references checked against Crossref; all real. One fix (Kossin & Vimont 2007 pages end at 1782); DOIs added to every entry.
- Author block (Sobel, LDEO and APAM, Columbia), Use of AI Tools section, funding (NSF, DOE, Aon).
- Repo made public with an MIT LICENSE, README and CITATION.cff (ORCID 0000-0003-3602-0567). Release v1.0.0 archived on Zenodo: version DOI 10.5281/zenodo.24759807, concept DOI 10.5281/zenodo.24759806 (cited in the paper).
- Adam chose to keep CLAUDE.md, docs/notes.md and the session transcript in the public repo.

### Open next steps
1. Post to arXiv; then journal submission.
2. Aerosol split of RSST: on hold (not needed for this paper).
