import json, os
import numpy as np, pandas as pd
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt, matplotlib.dates as mdates
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, 'outputs'); FIG = os.path.join(HERE, '..', 'poster_corrected', 'figures'); os.makedirs(FIG, exist_ok=True)
R = json.load(open(os.path.join(OUT, 'results_corrected.json'))); pr = R['params_raw_units']
a, b1, b2, b3 = pr['alpha'], pr['beta1'], pr['beta2'], pr['beta3']
P = pd.read_csv(os.path.join(OUT, 'predictions_corrected.csv'), parse_dates=['date'])
NAVY, TEAL, GOLD, RED, GRAY = '#0b2a4a', '#0a8f9c', '#d08a2e', '#c0392b', '#5b6b7d'
plt.rcParams.update({'font.family': 'Helvetica', 'font.size': 25, 'axes.spines.top': False, 'axes.spines.right': False, 'axes.edgecolor': NAVY,
                     'axes.labelcolor': NAVY, 'xtick.color': NAVY, 'ytick.color': NAVY, 'axes.linewidth': 1.8, 'mathtext.fontset': 'cm', 'axes.titlesize': 26,
                     'axes.titleweight': 'bold', 'legend.fontsize': 22, 'xtick.labelsize': 23, 'ytick.labelsize': 23, 'axes.labelsize': 25})
W = 14.0
def save(fig, name):
    fig.savefig(os.path.join(FIG, name + '.png'), dpi=300, facecolor='white'); fig.savefig(os.path.join(FIG, name + '.svg'), facecolor='white'); plt.close(fig)
UG = r'(µg m$^{-3}$)'

# ---- Fig 1 schematic (14 x 4.8)
fig, ax = plt.subplots(figsize=(W, 3.9)); ax.set_xlim(0, 14); ax.set_ylim(0.05, 4.2); ax.axis('off')
def box(x, y, w, h, t, fc, fs=26):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle='round,pad=0.04,rounding_size=0.2', fc=fc, ec='none'))
    ax.text(x + w / 2, y + h / 2, t, ha='center', va='center', color='white', fontsize=fs, fontweight='bold', linespacing=1.2)
box(0.1, 1.2, 3.3, 1.8, 'Baseline\naccumulation\n' + r'$\alpha$', GOLD)
box(5.0, 1.05, 3.6, 2.1, 'PM$_{2.5}$\n$C(t)$', NAVY, 32)
box(10.3, 2.75, 3.6, 1.2, 'Wind  ' + r'$\beta_1U$', TEAL); box(10.3, 1.5, 3.6, 1.0, 'Precip.  ' + r'$\beta_2P$', TEAL); box(10.3, 0.25, 3.6, 1.0, 'Background  ' + r'$\beta_3$', TEAL)
arr = dict(arrowstyle='-|>', mutation_scale=36, lw=4.5, color=GRAY)
ax.add_patch(FancyArrowPatch((3.5, 2.1), (4.9, 2.1), **arr))
for y in (3.35, 2.0, 0.75): ax.add_patch(FancyArrowPatch((8.7, 2.1), (10.2, y), **arr))
ax.text(4.2, 2.5, 'in', ha='center', fontsize=24, color=GRAY); ax.text(9.5, 3.9, 'removal', ha='center', fontsize=24, color=GRAY)
save(fig, 'c_fig1_schematic')

# ---- Fig 2 fit: monthly means (observed days only) + 90-day gap-free window
fig = plt.figure(figsize=(W, 5.8)); gs = fig.add_gridspec(2, 1, height_ratios=[1, 1], hspace=0.78)
ax = fig.add_subplot(gs[0]); s = P.set_index('date')[['C_next_obs', 'C_next_pred']]
mm = s.resample('MS').mean().dropna()
ax.plot(mm.index, mm.C_next_obs, color=NAVY, lw=3.2, label='Observed'); ax.plot(mm.index, mm.C_next_pred, color=TEAL, lw=3.2, ls='--', label='Fitted (one-day-ahead)')
ax.set_ylabel('PM$_{2.5}$ ' + UG); ax.set_title('Monthly means, Jan 2014 – Dec 2025', loc='left', pad=12); ax.legend(frameon=False, ncol=2, loc='upper right')
ax.set_ylim(3, 36)
ax2 = fig.add_subplot(gs[1]); z = P[(P.date >= '2017-10-04') & (P.date <= '2018-01-01')]
assert (z.gap_days == 1).all()
ax2.plot(z.date, z.C_next_obs, color=NAVY, lw=3, marker='o', ms=6, label='Observed daily'); ax2.plot(z.date, z.C_next_pred, color=TEAL, lw=3, ls='--', marker='s', ms=5, label='Fitted')
ax2.set_ylabel('PM$_{2.5}$ ' + UG); ax2.set_title('Daily values, 4 Oct 2017 – 1 Jan 2018 (no record gaps)', loc='left', pad=12)
ax2.xaxis.set_major_formatter(mdates.DateFormatter('%b %d')); ax2.xaxis.set_major_locator(mdates.MonthLocator()); ax2.legend(frameon=False, loc='upper left', ncol=2); ax2.set_ylim(0, 85)
save(fig, 'c_fig2_fit_timeseries')

# ---- Fig 3: (a) predicted vs observed (hexbin), (b) return tendency
fig, (ax, bx) = plt.subplots(1, 2, figsize=(W, 4.7), gridspec_kw=dict(width_ratios=[1, 1.05], wspace=0.36))
hb = ax.hexbin(P.C_next_pred, P.C_next_obs, gridsize=34, extent=(0, 40, 0, 60), bins='log', cmap='GnBu', mincnt=1, linewidths=0.2)
ax.plot([0, 40], [0, 40], color=RED, lw=3.5, label='1:1'); ax.set_xlim(0, 40); ax.set_ylim(0, 60)
ax.set_xlabel('Fitted next-day PM$_{2.5}$'); ax.set_ylabel('Observed ' + UG); ax.set_title('(a) One-day-ahead fit', loc='left', pad=12); ax.legend(frameon=False, loc='upper left')
rt = pd.DataFrame(R['return_tendency']); idx = np.digitize(P.C_t, np.r_[rt.lo.values, 70]) - 1; mid = pd.Series([P.C_t[idx == i].mean() for i in range(len(rt))])
bx.axhline(0, color=GRAY, lw=1.8)
bx.plot(mid, rt.mean_dC, 'o', color=NAVY, ms=14, label='Observed (bin means)', zorder=4)
xx = np.linspace(0, 45, 50); k_m = R['scenarios']['mean_weather']['k']; k_c = R['scenarios']['calm_dry']['k']; k_r = R['scenarios']['rainy_mean_wind']['k']
bx.fill_between(xx, a - k_r * xx, a - k_c * xx, color=TEAL, alpha=.22, lw=0, label='Calm-dry to heavy-rain')
bx.plot(xx, a - k_m * xx, color=TEAL, lw=3.8, label='Model, mean weather')
bx.set_xlim(0, 45); bx.set_ylim(-9, 4); bx.set_xlabel('PM$_{2.5}$ today ' + UG); bx.set_ylabel('Mean next-day change'); bx.set_title('(b) Return tendency', loc='left', pad=12); bx.legend(frameon=False, fontsize=18, loc='upper right', bbox_to_anchor=(1.0, 1.0))
fig.subplots_adjust(bottom=0.22, left=0.09, right=0.98, top=0.87)
save(fig, 'c_fig3_fit_and_return')

# ---- Fig 4: pulse simulation + recovery sensitivity
fig, (ax, bx) = plt.subplots(1, 2, figsize=(W, 4.9), gridspec_kw=dict(width_ratios=[1.15, 1], wspace=0.36))
sc = R['scenarios']; pulse = 25.0
for key, lab, col in [('calm_dry', 'Calm, dry', GOLD), ('mean_weather', 'Mean weather', NAVY), ('rainy_mean_wind', 'Heavy rain', TEAL)]:
    kk, Cs = sc[key]['k'], sc[key]['equilibrium']; days = np.arange(0, 15); C = [Cs + pulse]
    for _ in days[1:]: C.append((1 - kk) * C[-1] + a)
    ax.plot(days, C, color=col, lw=4, marker='o', ms=8, label=f'{lab}  (C* = {Cs:.1f})'); ax.axhline(Cs, color=col, lw=1.8, ls=':')
ax.set_xlabel('Days after a +25 µg m$^{-3}$ pulse'); ax.set_ylabel('PM$_{2.5}$ ' + UG); ax.set_title('(a) Return to equilibrium', loc='left', pad=12); ax.legend(frameon=False, fontsize=20)
Ub, Pb = R['desc']['wind_mean_ms'] * 10, R['desc']['precip_mean_mm'] * 10
mult = np.linspace(0.0, 3, 80); kk = b1 * Ub * mult + b2 * Pb * mult + b3; t90 = np.log(10) / -np.log(1 - kk)
bx.plot(mult, t90, color=NAVY, lw=4.2); bx.scatter([1], [sc['mean_weather']['t90_days']], s=230, color=TEAL, zorder=5, label='Fitted (mean weather)')
bx.set_xlabel('Wind + precip. removal factor'); bx.set_ylabel('Days to remove 90%'); bx.set_title('(b) Recovery time', loc='left', pad=12); bx.legend(frameon=False, fontsize=20)
bx.set_ylim(0, 13.5)
fig.subplots_adjust(bottom=0.22, left=0.09, right=0.98, top=0.87)
save(fig, 'c_fig4_stability_recovery')
print('ok')
