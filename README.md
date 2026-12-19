# AGU26 Bright STaRS Poster: PM2.5 Recovery in Orange County

**Modeling Meteorological Controls on PM2.5 Recovery in Orange County, California Using a First-Order Accumulation-Removal System**

Ashton Jung · Troy High School, Fullerton, California, USA
AGU26 Bright STaRS (Bright Students Training as Research Scientists) · Abstract ID 2070542 · Online poster

![Poster preview](poster/AGU26_iPoster_2070542_FINAL_preview.png)

[Poster PDF](poster/AGU26_iPoster_2070542_FINAL.pdf) · [Editable PPTX](poster/AGU26_iPoster_2070542_FINAL_editable.pptx) · [3-minute script](poster/script_3min_FINAL.md) · [Verification report](VERIFICATION_REPORT.md)

## Research question
Can daily PM2.5 in Orange County be described by a first-order accumulation-removal model in which wind, precipitation and a background term set the removal rate?

    C(t+1) = C(t) + α − (β1·U(t) + β2·P(t) + β3)·C(t)

C is PM2.5 (µg m⁻³), U is wind speed, P is precipitation, α is baseline accumulation, and β1, β2, β3 ≥ 0. The removal rate is k = β1·U + β2·P + β3, and the equilibrium is C* = α/k.

## Data
- **PM2.5:** U.S. EPA Air Quality System daily means; Anaheim and Mission Viejo monitors averaged to one county value per day
- **Weather:** NOAA GHCN-Daily wind speed and precipitation, John Wayne Airport (USW00093184)
- **Sample:** 4,337 complete days (1 Jan 2014 – 16 Dec 2025); 4,320 pairs of consecutive days

## Key results
| Quantity | Value |
|---|---|
| One-day-ahead RMSE / MAE | 4.30 / 2.79 µg m⁻³ (N = 4,320) |
| α | 3.6999 µg m⁻³ d⁻¹ |
| β1 (wind) | 0.006124 d⁻¹ per 0.1 m s⁻¹ |
| β2 (precipitation) | 0.001568 d⁻¹ per 0.1 mm |
| β3 (background loss) | 0.208635 d⁻¹ |
| Removal at mean weather (k = 0.352 d⁻¹) | background 59%, wind 38%, precipitation 3% |
| 90% recovery from a +25 µg m⁻³ pulse | 2.1 days (heavy rain) to 7.1 days (calm, dry); 5.3 days at mean weather |

## Limitations
Linear, spatially uniform removal with constant α; weather from a single airport station; in-sample fit statistics; peaks are underestimated; 16 calendar gaps excluded. Next: time-varying α, nonlinear removal, temperature and wildfire terms.

## Repository layout
- `poster/`: final poster (PDF, PNG, PPTX), figures, build script, presentation script
- `analysis/corrected/`: final analysis (John Wayne Airport station): `run_corrected_analysis.py`, `fit_core.py`, data, outputs
- `analysis/original/`: reproduction of the numbers in the submitted abstract (different station and period); see the comparison table in `VERIFICATION_REPORT.md`
- `VERIFICATION_REPORT.md`: data sources, how each poster number was checked, and remaining uncertainties

## Reproduce
```bash
cd analysis/corrected
python run_corrected_analysis.py
```
Requires Python 3 with numpy and pandas (figures need matplotlib).

## References
1. Tai, Mickley & Jacob (2010). *Atmos. Environ.* 44(32), 3976–3984. doi:10.1016/j.atmosenv.2010.06.060
2. Jacob & Winner (2009). *Atmos. Environ.* 43(1), 51–63. doi:10.1016/j.atmosenv.2008.09.051
3. Tai et al. (2012). *Atmos. Chem. Phys.* 12(6), 3131–3145. doi:10.5194/acp-12-3131-2012
4. Logan (2015). *A First Course in Differential Equations.* Springer.

Contact: ajung0705@gmail.com
