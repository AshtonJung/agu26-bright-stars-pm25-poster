# Verification report — AGU26 Bright STaRS iPoster, Abstract 2070542 (final version)

Final files: `poster_corrected/`.  Analysis: `corrected/run_corrected_analysis.py` (+ `fit_core.py`); results in `corrected/outputs/results_corrected.json`.
The same scripts reproduce the submitted-abstract numbers from the original file (`original/`, results in `original/outputs/results_original.json`).

## 1. Data source, period and sample (poster)
| Item | Value |
|---|---|
| PM2.5 | U.S. EPA Air Quality System daily means, Anaheim and Mission Viejo monitors; all records on a date averaged to one county value |
| Weather | NOAA GHCN-Daily station USW00093184 (Santa Ana John Wayne Airport): wind speed (AWND) and precipitation (PRCP), converted from tenths of m/s and mm |
| Processing | `jei-pm25-episode-recovery/src/02_clean_and_merge.py` (copy in `corrected/data/`); data file md5 `8097cf9ad714f699105df8976f6dc680` |
| Complete days | **4,337**, 2014-01-01 to 2025-12-16 |
| Pairs (C_t, C_t+1) | **4,320** dates exactly one calendar day apart (16 gaps in the record excluded) |
| Model | C_t+1 − C_t = α − (β₁U + β₂P + β₃)C_t; least squares with β ≥ 0 (all positive) |

## 2. Results on the poster
α = 3.6999 µg m⁻³ d⁻¹; β₁ = 0.006124 d⁻¹ per 0.1 m s⁻¹ (0.0612 per m s⁻¹); β₂ = 0.001568 d⁻¹ per 0.1 mm (0.0157 per mm); β₃ = 0.208635 d⁻¹.
RMSE 4.304, MAE 2.792 µg m⁻³ (N = 4,320 pairs); residual lag-1 autocorrelation 0.049.
Removal rate at mean weather 0.352 d⁻¹ (background 59%, wind 38%, precipitation 3%). k over all days: 0.221–1.658 (12 days ≥ 1, none ≥ 2).
For observed C(t+1) ≥ 25 µg m⁻³ (143 pairs) the fit was too low in 88%.
Scenario table (equilibrium and 90% recovery) is computed from the fitted coefficients and the percentiles of U and P in the data; the +25 µg m⁻³ pulse is a display choice.

## 3. Relation to the submitted abstract
| | Abstract | Original file, recomputed | Poster (corrected station) |
|---|---|---|---|
| Weather station | not stated | USW00023187 | USW00093184 |
| Period | "2014–2024" | 2014-01-01 to 2025-08-26 | 2014-01-01 to 2025-12-16 |
| Complete days (N) | 4,105 | 4,105 | 4,337 |
| Pairs | 4,104 "consecutive day pairs" | 4,104 adjacent rows (44 span gaps) | 4,320 consecutive days |
| α / β₁ / β₂ / β₃ (per 0.1 units) | — | 3.4293 / 0.001926 / 0.001064 / 0.193103 | 3.6999 / 0.006124 / 0.001568 / 0.208635 |
| RMSE / MAE | 4.40 / 2.85 | 4.404 / 2.853 | 4.304 / 2.792 |

The abstract's N, RMSE and MAE (and the coefficients quoted in your message) were reproduced exactly from the original file. The poster states the difference in the Methods panel.

## 4. Remaining uncertainties (not stated on the poster)
* The original fitting code was not found; the original numbers were reproduced with a new script using the method described in the abstract. The unconstrained least-squares solution equals the constrained one.
* Units of AWND/PRCP (tenths of m/s and mm) follow the GHCN-Daily convention and were inferred by magnitude in the earlier project.
* The abstract's "2014–2024" does not match the data span (data run to 2025); the poster gives the actual span.
* Scenario definitions (10th/90th percentile wind; 90th percentile of wet-day precipitation) and the +25 µg m⁻³ pulse are my choices; the abstract does not specify the simulation settings.
* Equilibrium at mean weather (10.5) is close to the observed mean (11.0); this follows from least squares and is not offered as validation.
* Not computed (as in the original analysis): confidence intervals, hold-out validation, baseline comparisons, significance tests. The poster makes no claims that rely on them.

## 5. References (verified in Crossref)
Tai, Mickley & Jacob (2010), Atmos. Environ. 44(32):3976–3984, doi:10.1016/j.atmosenv.2010.06.060; Jacob & Winner (2009), Atmos. Environ. 43(1):51–63, doi:10.1016/j.atmosenv.2008.09.051; Tai et al. (2012), Atmos. Chem. Phys. 12(6):3131–3145, doi:10.5194/acp-12-3131-2012. Logan (2015) is a textbook already cited in the OCSEF poster.
