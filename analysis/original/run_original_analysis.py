"""ORIGINAL analysis reproduction for the AGU26 abstract (ID 2070542).

Input : data/PM25_OC_weather_FINAL_original.csv  (the merged file used in the original work; copy of
        Downloads/drive-download-20260801T060522Z-1-001/PM25_OC_weather_FINAL.csv, md5 recorded in results)
Method: county-day PM2.5 = mean over site records of that date; wind = AWND_x, precip = PRCP_x as stored in the
        file (raw GHCN-Daily units: tenths of m/s and tenths of mm); complete cases only; rows sorted by date;
        pairs (C_t, C_t+1) = ADJACENT COMPLETE ROWS (this reproduces N=4,104 pairs; calendar gaps are not skipped).
Model : C_t+1 - C_t = alpha - (b1*U_t + b2*P_t + b3)*C_t, least squares (b >= 0 enforced; none active).
"""
import hashlib, json, os, sys
import numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fit_core import fit_nonneg, metrics, predict

HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, 'outputs'); os.makedirs(OUT, exist_ok=True)
SRC = os.path.join(HERE, 'data', 'PM25_OC_weather_FINAL_original.csv')
md5 = hashlib.md5(open(SRC, 'rb').read()).hexdigest()

raw = pd.read_csv(SRC, low_memory=False); raw['date'] = pd.to_datetime(raw['Date'])
daily = (raw.groupby('date').agg(pm25=('PM25', 'mean'), wind=('AWND_x', 'first'), precip=('PRCP_x', 'first'),
                                  n_site_records=('PM25', 'size')).reset_index())
all_dates = len(daily)
d = daily.dropna(subset=['pm25', 'wind', 'precip']).sort_values('date').reset_index(drop=True)

C, U, P = d.pm25.values, d.wind.values, d.precip.values
gap = d.date.diff().dt.days.values[1:]
pr = dict(Ct=C[:-1], Cn=C[1:], U=U[:-1], P=P[:-1], date=d.date.values[:-1], gap=gap)
th = fit_nonneg(pr); m = metrics(th, pr)
alpha, b1, b2, b3 = map(float, th)
pred = predict(th, pr); resid = pr['Cn'] - pred

# ---- numbers quoted in the task / abstract (verification) ----
TARGET = dict(N=4105, alpha=3.4293, beta1=0.001926, beta2=0.001064, beta3=0.193103, rmse=4.404, mae=2.853)
chk = dict(N=len(d) == TARGET['N'], alpha=abs(alpha - TARGET['alpha']) < 5e-5, beta1=abs(b1 - TARGET['beta1']) < 5e-7,
           beta2=abs(b2 - TARGET['beta2']) < 5e-7, beta3=abs(b3 - TARGET['beta3']) < 5e-7,
           rmse=abs(m['rmse'] - TARGET['rmse']) < 5e-4, mae=abs(m['mae'] - TARGET['mae']) < 5e-4)

# ---- removal rate k_t = b1*U + b2*P + b3 over the data ----
k = b1 * U + b2 * P + b3
kstats = dict(min=float(k.min()), p5=float(np.percentile(k, 5)), median=float(np.median(k)), p95=float(np.percentile(k, 95)), max=float(k.max()),
              share_0_1=float(((k > 0) & (k < 1)).mean()), share_1_2=float(((k >= 1) & (k < 2)).mean()), share_ge_2=float((k >= 2).mean()),
              n_days_k_ge_1=int((k >= 1).sum()), n_days_k_ge_2=int((k >= 2).sum()))

def scen(Uv, Pv):
    kk = b1 * Uv + b2 * Pv + b3
    t90 = float(np.log(10) / -np.log(1 - kk)) if 0 < kk < 1 else None
    return dict(U_tenths_ms=float(Uv), P_tenths_mm=float(Pv), k=float(kk), equilibrium=float(alpha / kk), t90_days=t90)
q = lambda x, p: float(np.percentile(x, p))
scenarios = {
    'calm_dry': scen(q(U, 10), 0.0),
    'mean_weather': scen(float(U.mean()), float(P.mean())),
    'windy_dry': scen(q(U, 90), 0.0),
    'rainy_mean_wind': scen(float(U.mean()), q(P[P > 0], 90)),
}
# return tendency: mean next-day change in bins of C_t
bins = np.array([0, 5, 8, 11, 14, 18, 25, 70]); idx = np.digitize(pr['Ct'], bins) - 1
ret = [dict(lo=float(bins[i]), hi=float(bins[i + 1]), n=int((idx == i).sum()), mean_dC=float((pr['Cn'] - pr['Ct'])[idx == i].mean())) for i in range(len(bins) - 1)]

res = dict(
    source=dict(file='PM25_OC_weather_FINAL.csv', md5=md5, rows=int(len(raw)), unique_dates=all_dates, complete_days=int(len(d)),
                first_complete=str(d.date.min().date()), last_complete=str(d.date.max().date()),
                complete_days_2014_2024=int((d.date.dt.year <= 2024).sum()), complete_days_2025=int((d.date.dt.year == 2025).sum()),
                weather_station_id=str(raw['STATION_x'].iloc[0]), sites=raw['Local Site Name'].value_counts().to_dict(),
                units_note='AWND_x in tenths of m/s, PRCP_x in tenths of mm (GHCN-Daily convention; inferred by magnitude in the project README)'),
    sample=dict(N_days=int(len(d)), N_pairs=int(len(pr['Ct'])), pairs_gap_eq_1_day=int((gap == 1).sum()), pairs_gap_gt_1_day=int((gap > 1).sum()),
                max_gap_days=int(gap.max())),
    desc=dict(pm25_mean=float(C.mean()), pm25_sd=float(C.std(ddof=1)), pm25_median=float(np.median(C)), pm25_p95=q(C, 95), pm25_max=float(C.max()),
              wind_mean_ms=float(U.mean() / 10), wind_sd_ms=float(U.std(ddof=1) / 10), precip_mean_mm=float(P.mean() / 10), wet_day_share=float((P > 0).mean()),
              precip_max_mm=float(P.max() / 10)),
    params_raw_units=dict(alpha=alpha, beta1=b1, beta2=b2, beta3=b3),
    params_SI=dict(alpha_ug_m3_per_day=alpha, beta1_per_day_per_ms=b1 * 10, beta2_per_day_per_mm=b2 * 10, beta3_per_day=b3),
    fit=m, residual=dict(mean=float(resid.mean()), sd=float(resid.std(ddof=1)), min=float(resid.min()), max=float(resid.max()),
                         lag1_autocorr=float(np.corrcoef(resid[:-1], resid[1:])[0, 1])),
    k_stats=kstats, scenarios=scenarios, return_tendency=ret,
    verification_against_reported=dict(target=TARGET, matches=chk, all_match=all(chk.values())))
json.dump(res, open(os.path.join(OUT, 'results_original.json'), 'w'), indent=2)
pd.DataFrame(dict(date=pr['date'], gap_days=gap, C_t=pr['Ct'], C_next_obs=pr['Cn'], C_next_pred=pred, wind_tenths=pr['U'], precip_tenths=pr['P'], k_t=k[:-1])).to_csv(os.path.join(OUT, 'predictions_original.csv'), index=False)
print(json.dumps(res, indent=1))
