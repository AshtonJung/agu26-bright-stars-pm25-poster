"""Core routines for the one-day accumulation-removal model (numpy only).

Discrete update (Euler step of dC/dt = a - (b1*U + b2*P + b3)*C, dt = 1 day):
    C[t+1] - C[t] = a - b1*U[t]*C[t] - b2*P[t]*C[t] - b3*C[t]
which is linear in (a, b1, b2, b3).  Least squares with b1,b2,b3 >= 0 is solved exactly
by enumerating which betas are active at zero (8 cases) and keeping the feasible fit
with the smallest residual sum of squares.
"""
import itertools
import numpy as np


def build_pairs(df, require_consecutive=True):
    df = df.sort_values('date').reset_index(drop=True)
    gap = df['date'].diff().dt.days.values
    idx = np.arange(len(df) - 1)
    if require_consecutive:
        idx = idx[gap[1:] == 1]
    C, U, P = df['pm25'].values, df['wind'].values, df['precip'].values
    return dict(Ct=C[idx], Cn=C[idx + 1], U=U[idx], P=P[idx], date=df['date'].values[idx])


def design(pr):
    Ct = pr['Ct']
    return np.c_[np.ones_like(Ct), -pr['U'] * Ct, -pr['P'] * Ct, -Ct], pr['Cn'] - Ct


def fit_nonneg(pr):
    X, y = design(pr)
    best = None
    for zero in itertools.chain.from_iterable(itertools.combinations([1, 2, 3], k) for k in range(4)):
        keep = [j for j in range(4) if j not in zero]
        th_k, *_ = np.linalg.lstsq(X[:, keep], y, rcond=None)
        th = np.zeros(4); th[keep] = th_k
        if np.any(th[1:] < -1e-12):
            continue
        rss = float(((y - X @ th) ** 2).sum())
        if best is None or rss < best[0]:
            best = (rss, th)
    return best[1]


def predict(th, pr):
    X, _ = design(pr)
    return pr['Ct'] + X @ th


def metrics(th, pr):
    e = pr['Cn'] - predict(th, pr)
    return dict(n=int(len(e)), rmse=float(np.sqrt((e ** 2).mean())), mae=float(np.abs(e).mean()), bias=float(e.mean()))


def equilibrium(th, U, P):
    a, b1, b2, b3 = th
    k = b1 * U + b2 * P + b3
    return a / k if k > 0 else np.nan, k
