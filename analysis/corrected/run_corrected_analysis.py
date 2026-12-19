"""Corrected-station analysis for the AGU26 poster (Abstract ID 2070542).

Same model and estimator as the submitted work; only the weather input is corrected.
Input : data/cleaned_daily_data_JWA.csv  (daily PM2.5 = mean of EPA site/POC records; wind and precipitation
        from NOAA station USW00093184, John Wayne Airport; built by 02_clean_and_merge.py, copy in data/)
Pairs : (C_t, C_t+1) only for dates exactly one calendar day apart.
Model : C_t+1 - C_t = alpha - (b1*U_t + b2*P_t + b3)*C_t, least squares with b >= 0.
Units : wind and precipitation are converted to tenths of m/s and tenths of mm so that coefficients are directly
        comparable with the submitted analysis (per 0.1 m/s and per 0.1 mm).
"""
import hashlib, json, os, sys
import numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fit_core import build_pairs, fit_nonneg, metrics, predict
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, 'outputs')
SRC = os.path.join(HERE, 'data', 'cleaned_daily_data_JWA.csv'); md5 = hashlib.md5(open(SRC, 'rb').read()).hexdigest()
g = pd.read_csv(SRC, parse_dates=['date'])
d = g.dropna(subset=['pm25', 'wind', 'precip']).copy(); d['wind'] *= 10; d['precip'] *= 10      # tenths
d = d.sort_values('date').reset_index(drop=True)
pr = build_pairs(d, require_consecutive=True)
th = fit_nonneg(pr); m = metrics(th, pr); alpha, b1, b2, b3 = map(float, th)
pred = predict(th, pr); resid = pr['Cn'] - pred
C, U, P = d.pm25.values, d.wind.values, d.precip.values
k = b1 * U + b2 * P + b3
ng = int((d.date.diff().dt.days.values[1:] > 1).sum())
q = lambda x, p: float(np.percentile(x, p))
def scen(Uv, Pv):
    kk = b1 * Uv + b2 * Pv + b3
    return dict(U_tenths_ms=float(Uv), P_tenths_mm=float(Pv), k=float(kk), equilibrium=float(alpha / kk), t90_days=float(np.log(10) / -np.log(1 - kk)) if 0 < kk < 1 else None)
scenarios = dict(calm_dry=scen(q(U, 10), 0.0), mean_weather=scen(float(U.mean()), float(P.mean())), windy_dry=scen(q(U, 90), 0.0), rainy_mean_wind=scen(float(U.mean()), q(P[P > 0], 90)))
bins = np.array([0, 5, 8, 11, 14, 18, 25, 70]); idx = np.digitize(pr['Ct'], bins) - 1
ret = [dict(lo=float(bins[i]), hi=float(bins[i + 1]), n=int((idx == i).sum()), mean_dC=float((pr['Cn'] - pr['Ct'])[idx == i].mean())) for i in range(len(bins) - 1)]
hi25 = pr['Cn'] >= 25
res = dict(
    source=dict(file='cleaned_daily_data_JWA.csv', md5=md5, weather_station_id='USW00093184', weather_station_name='Santa Ana John Wayne Airport',
                first_complete=str(d.date.min().date()), last_complete=str(d.date.max().date()), complete_days=int(len(d)),
                complete_days_through_2024=int((d.date.dt.year <= 2024).sum()), units_note='wind and precipitation converted from m/s and mm to tenths so coefficients match the submitted analysis'),
    sample=dict(N_days=int(len(d)), N_pairs=int(len(pr['Ct'])), calendar_gaps_excluded=ng),
    desc=dict(pm25_mean=float(C.mean()), pm25_sd=float(C.std(ddof=1)), wind_mean_ms=float(U.mean() / 10), wind_sd_ms=float(U.std(ddof=1) / 10),
              precip_mean_mm=float(P.mean() / 10), wet_day_share=float((P > 0).mean())),
    params_raw_units=dict(alpha=alpha, beta1=b1, beta2=b2, beta3=b3), fit=m,
    residual=dict(mean=float(resid.mean()), lag1_autocorr=float(np.corrcoef(resid[:-1], resid[1:])[0, 1])),
    peaks=dict(n_pairs_obs_ge_25=int(hi25.sum()), share_underpredicted=float((resid[hi25] > 0).mean())),
    k_stats=dict(min=float(k.min()), max=float(k.max()), share_0_1=float(((k > 0) & (k < 1)).mean()), n_days_k_ge_1=int((k >= 1).sum()), n_days_k_ge_2=int((k >= 2).sum())),
    scenarios=scenarios, return_tendency=ret,
    submitted_abstract=dict(N=4105, rmse=4.40, mae=2.85, period_text='2014-2024', station='USW00023187'))
json.dump(res, open(os.path.join(OUT, 'results_corrected.json'), 'w'), indent=2)
pd.DataFrame(dict(date=pr['date'], gap_days=1, C_t=pr['Ct'], C_next_obs=pr['Cn'], C_next_pred=pred, wind_tenths=pr['U'], precip_tenths=pr['P'])).to_csv(os.path.join(OUT, 'predictions_corrected.csv'), index=False)
print(json.dumps(res, indent=1))
