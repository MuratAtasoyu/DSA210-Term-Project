"""
Detect follower shocks for every account.

Input : data/processed/account_stats_long.csv
Output: data/processed/daily_changes.csv

Method
------
1. Daily change = (followers today - followers at previous record) / days between them.
   Dividing by the gap means a 7-day gap does not look like a one-day jump.
2. "Normal" change of an account = median of its previous 30 records.
   "Normal spread" = MAD (median absolute deviation) of the same 30 records.
   Median and MAD are used instead of mean and standard deviation because
   a few extreme days would otherwise distort the baseline.
3. Robust z-score = (daily change - normal change) / (1.4826 * MAD)
4. A day is a shock if |z| > 3.5 (the usual cut-off for robust z-scores,
   Iglewicz & Hoaglin, 1993). Positive = gain shock, negative = loss shock.
"""
from pathlib import Path

import numpy as np
import pandas as pd

STATS_FILE = Path("data/processed/account_stats_long.csv")
OUT_FILE = Path("data/processed/daily_changes.csv")

WINDOW = 30        # number of previous records used as the baseline
MIN_PERIODS = 10   # minimum records needed before a z-score is computed
THRESHOLD = 3.5    # |z| above this is a shock


def followers_column(df):
    cols = [c for c in df.columns if "follower" in c.lower()]
    if not cols:
        raise SystemExit(f"No followers column found. Columns: {list(df.columns)}")
    return cols[0]


def mad(values):
    return np.nanmedian(np.abs(values - np.nanmedian(values)))


def robust_z(change):
    previous = change.shift(1)  # baseline uses only earlier days
    rolling = previous.rolling(WINDOW, min_periods=MIN_PERIODS)
    median = rolling.median()
    spread = (1.4826 * rolling.apply(mad, raw=True)).clip(lower=1.0)  # avoid division by 0
    return (change - median) / spread


def main():
    df = pd.read_csv(STATS_FILE, parse_dates=["date"])
    col = followers_column(df)
    df = df.sort_values(["user_id", "date"]).reset_index(drop=True)

    by_user = df.groupby("user_id")
    df["gap_days"] = by_user["date"].diff().dt.days
    df["daily_change"] = by_user[col].diff() / df["gap_days"]
    df["z"] = by_user["daily_change"].transform(robust_z)
    df["shock"] = np.select([df["z"] > THRESHOLD, df["z"] < -THRESHOLD], ["gain", "loss"], "")

    out = df[["user_id", "screen_name", "name", "date", col,
              "gap_days", "daily_change", "z", "shock"]]
    OUT_FILE.parent.mkdir(parents=True, exist_ok=True)
    out.to_csv(OUT_FILE, index=False)

    # ---- Summary ----
    shocks = out[out["shock"] != ""]
    print("days with a z-score:", out["z"].notna().sum())
    print("shock days         :", len(shocks))
    print(shocks["shock"].value_counts())

    print("\n15 strongest shocks:")
    top = shocks.reindex(shocks["z"].abs().sort_values(ascending=False).index).head(15)
    print(top[["date", "screen_name", "daily_change", "z", "shock"]]
          .assign(date=top["date"].dt.date, z=top["z"].round(1),
                  daily_change=top["daily_change"].round(0))
          .to_string(index=False))


if __name__ == "__main__":
    main()
