"""
Stage 2: build a complete daily calendar grid, aggregate PM2.5 across sites/POCs,
attach station-level wind/precip, apply unit conversions, and write
data/processed/cleaned_daily_data.csv.

Never treats adjacent rows as consecutive days unless their dates differ by
exactly one day -- achieved by reindexing onto an explicit date_range grid
rather than concatenating raw rows.
"""
import json
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw"
PROCESSED = ROOT / "data" / "processed"
PROCESSED.mkdir(parents=True, exist_ok=True)
LOG_DIR = ROOT / "logs"
LOG_DIR.mkdir(exist_ok=True)

log_lines = []


def log(msg):
    log_lines.append(str(msg))
    print(msg)


SEASON_MAP = {12: "winter", 1: "winter", 2: "winter",
              3: "spring", 4: "spring", 5: "spring",
              6: "summer", 7: "summer", 8: "summer",
              9: "fall", 10: "fall", 11: "fall"}

# ---------------------------------------------------------------- load
epa_frames = []
for f in sorted(RAW.glob("ad_viz_plotval_data_*.csv")):
    df = pd.read_csv(f)
    epa_frames.append(df)
epa = pd.concat(epa_frames, ignore_index=True)
epa["Date"] = pd.to_datetime(epa["Date"], format="%m/%d/%Y")
epa = epa.rename(columns={"Daily Mean PM2.5 Concentration": "pm25"})
epa = epa[["Date", "Site ID", "POC", "pm25"]]

wx = pd.read_csv(RAW / "PM25_OC_weather_FINAL.csv")
wx["Date"] = pd.to_datetime(wx["Date"])
wx_pm = wx.rename(columns={"PM25": "pm25"})[["Date", "Site ID", "POC", "pm25"]]

# ------------------------------------------------------------- CORRECTED weather station
# PM25_OC_weather_FINAL.csv's embedded AWND_x/PRCP_x are labeled "NOAA KSNA / John Wayne
# Airport" (per Data_Description.txt) but the STATION_x/STATION_y field actually reads
# "USW00023187", which cross-checking against NOAA's own ghcnd-stations.txt shows is
# SANDBERG, CA (34.7436, -118.7253, elev. 1374.6m) -- a mountain-pass station ~80-90 miles
# from Orange County, NOT John Wayne Airport. The real John Wayne Airport (KSNA) station ID
# is USW00093184 (33.6797, -117.8675, elev. 13m), which has >99.7% AWND/PRCP coverage over
# 2014-2025 (so there was no data-availability reason for the original substitution -- this
# was a station-ID lookup error upstream, not a documented, justified choice). Corrected
# here by pulling wind/precip from the actual John Wayne station file instead of the
# mislabeled embedded columns. See extended_analysis/reports/STATION_CORRECTION.md for the
# full writeup, and data/raw/NOAA_USW00093184_JohnWayne_correct.csv for the source file.
correct_wx = pd.read_csv(RAW / "NOAA_USW00093184_JohnWayne_correct.csv", low_memory=False)
correct_wx["Date"] = pd.to_datetime(correct_wx["DATE"])
assert correct_wx["STATION"].unique().tolist() == ["USW00093184"], "expected only the corrected John Wayne station"
# The corrected station file covers 1999-2026 (full NOAA history); restrict to the study
# period so the calendar grid below isn't inflated by years with no PM2.5 data at all
# (the original mislabeled file happened to already be pre-trimmed to the study window).
correct_wx = correct_wx[(correct_wx["Date"] >= "2014-01-01") & (correct_wx["Date"] <= "2025-12-31")]

# ------------------------------------------------ union PM2.5 observations
# Union rather than replace: the weather file's PM25 is validated identical to
# the original EPA extract wherever both exist (see data_quality_report.md);
# 49 EPA rows have no counterpart in the weather file and are added back here.
pm_all = pd.concat([wx_pm, epa], ignore_index=True)
before = len(pm_all)
pm_all = pm_all.drop_duplicates(subset=["Date", "Site ID", "POC"], keep="first")
log(f"PM2.5 observations after union + de-dup: {len(pm_all)} (from {before} pre-dedup rows; "
    f"{before - len(pm_all)} exact duplicates removed)")

# -------------------------------------------------- daily PM2.5 aggregation
# "When multiple valid PM2.5 measurements were available on the same day, they
# were averaged" -- applied across all site x POC observations for that date.
daily_pm25 = (
    pm_all.dropna(subset=["pm25"])
    .groupby("Date")
    .agg(pm25=("pm25", "mean"), n_pm25_obs=("pm25", "size"))
    .reset_index()
)
log(f"Distinct calendar dates with >=1 valid PM2.5 observation: {len(daily_pm25)}")
multi = (daily_pm25["n_pm25_obs"] > 1).sum()
log(f"Dates with >1 PM2.5 observation averaged together (multiple sites/POCs): {multi}")

# --------------------------------------------------------- daily weather
# Sourced from the CORRECTED John Wayne Airport station file (see note above),
# one row per date already (station-level, not site/POC-level).
daily_wx = correct_wx[["Date", "AWND", "PRCP"]].rename(columns={"AWND": "awnd_raw", "PRCP": "prcp_raw"})
# GHCN-Daily raw convention: tenths of m/s and tenths of mm (same magnitude check
# as the original Stage 1 audit, reconfirmed for this station in STATION_CORRECTION.md).
daily_wx["wind"] = daily_wx["awnd_raw"] / 10.0
daily_wx["precip"] = daily_wx["prcp_raw"] / 10.0

# --------------------------------------------------------------- calendar grid
full_range = pd.date_range(
    min(daily_pm25["Date"].min(), daily_wx["Date"].min()),
    max(daily_pm25["Date"].max(), daily_wx["Date"].max()),
    freq="D",
)
grid = pd.DataFrame({"date": full_range})
grid = grid.merge(daily_pm25.rename(columns={"Date": "date"}), on="date", how="left")
grid = grid.merge(
    daily_wx[["Date", "wind", "precip"]].rename(columns={"Date": "date"}),
    on="date", how="left",
)
grid["season"] = grid["date"].dt.month.map(SEASON_MAP)
grid["year"] = grid["date"].dt.year

log(f"Complete calendar grid: {len(grid)} days, {grid['date'].min().date()} to {grid['date'].max().date()}")
log(f"Days with missing pm25: {int(grid['pm25'].isna().sum())} "
    f"({grid['pm25'].isna().mean() * 100:.1f}%)")
log(f"Days with missing wind: {int(grid['wind'].isna().sum())} "
    f"({grid['wind'].isna().mean() * 100:.1f}%)")
log(f"Days with missing precip: {int(grid['precip'].isna().sum())} "
    f"({grid['precip'].isna().mean() * 100:.1f}%)")

# sanity: negative concentrations/wind/precip
neg_pm25_rows = grid[grid["pm25"] < 0][["date", "pm25"]]
neg_wind = (grid["wind"] < 0).sum()
neg_precip = (grid["precip"] < 0).sum()
log(f"Negative pm25 values: {len(neg_pm25_rows)}; negative wind: {neg_wind}; negative precip: {neg_precip}")
if len(neg_pm25_rows):
    log("Negative PM2.5 dates/values:\n" + neg_pm25_rows.to_string(index=False))
    log(
        "DECISION: small negative PM2.5 values (all |value| <= 0.4 ug/m3, from Anaheim POC 3, "
        "2022-12-31 / 2023-03-20) are RETAINED, not clamped to 0 or excluded. This matches EPA's "
        "own documented convention: FRM/FEM instruments can report small negative readings as "
        "measurement noise around a true near-zero concentration, and EPA guidance is not to "
        "truncate them, since truncation biases statistics upward. Magnitude is far below any "
        "episode threshold used in this study, so this has no material effect on episode "
        "identification. Recorded here rather than silently dropped or clamped."
    )
# wind/precip have no equivalent near-zero-noise convention -- a negative value there would be a
# real data problem, not measurement noise, so that check stays a hard stop.
assert neg_wind == 0 and neg_precip == 0, "impossible negative wind/precip values found -- stop and inspect"

out_cols = ["date", "pm25", "wind", "precip", "season", "year", "n_pm25_obs"]
grid[out_cols].to_csv(PROCESSED / "cleaned_daily_data.csv", index=False)
log(f"\nWrote {PROCESSED / 'cleaned_daily_data.csv'} ({len(grid)} rows)")

(LOG_DIR / "02_clean_and_merge.log").write_text("\n".join(log_lines) + "\n")

summary = {
    "n_days_total": int(len(grid)),
    "date_min": str(grid["date"].min().date()),
    "date_max": str(grid["date"].max().date()),
    "n_days_missing_pm25": int(grid["pm25"].isna().sum()),
    "n_days_missing_wind": int(grid["wind"].isna().sum()),
    "n_days_missing_precip": int(grid["precip"].isna().sum()),
    "n_multi_obs_days": int(multi),
}
(ROOT / "checkpoints" / "02_clean_and_merge.json").write_text(json.dumps(summary, indent=2))
