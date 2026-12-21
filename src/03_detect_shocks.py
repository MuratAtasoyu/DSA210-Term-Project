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
3. Robust z-score = (daily change - normal change) / spread, where
   spread = max(1.4826 * MAD, 0.1% of the account's followers, 10).
   The lower limit stops small or quiet accounts (MAD close to 0) from
   turning a change of a few followers into a "shock".
4. A day is a shock if |z| > 3.5 (the usual cut-off for robust z-scores,
   Iglewicz & Hoaglin, 1993). Positive = gain shock, negative = loss shock.
5. Data errors: if a change is almost fully reversed within the next two
   records (less than 20% of it remains), it is marked as "data_error" and
   not counted as a shock. Example: -36,944 followers and +36,998 two days later.
"""
from pathlib import Path

import numpy as np
import pandas as pd

STATS_FILE = Path("data/processed/account_stats_long.csv")
OUT_FILE = Path("data/processed/daily_changes.csv")

WINDOW = 30        # number of previous records used as the baseline
MIN_PERIODS = 10   # minimum records needed before a z-score is computed
THRESHOLD = 3.5    # |z| above this is a shock
MIN_SPREAD = 10            # spread is never smaller than 10 followers per day
MIN_SPREAD_SHARE = 0.001   # ... or 0.1% of the account's followers
REVERSAL_SHARE = 0.2       # change that keeps less than 20% after 2 records = data error


def followers_column(df):
    cols = [c for c in df.columns if "follower" in c.lower()]
    if not cols:
        raise SystemExit(f"No followers column found. Columns: {list(df.columns)}")
    return cols[0]


def mad(values):
    return np.nanmedian(np.abs(values - np.nanmedian(values)))


def baseline(change):
    """Median and MAD of the previous WINDOW records (the day itself is not used)."""
    rolling = change.shift(1).rolling(WINDOW, min_periods=MIN_PERIODS)
    return pd.DataFrame({"median": rolling.median(),
                         "mad": rolling.apply(mad, raw=True)})


def main():
    df = pd.read_csv(STATS_FILE, parse_dates=["date"])
    col = followers_column(df)
    df = df.sort_values(["user_id", "date"]).reset_index(drop=True)

    by_user = df.groupby("user_id")
    df["gap_days"] = by_user["date"].diff().dt.days
    df["delta"] = by_user[col].diff()
    df["daily_change"] = df["delta"] / df["gap_days"]

    base = df.groupby("user_id", group_keys=False)["daily_change"].apply(baseline)
    spread = np.maximum.reduce([1.4826 * base["mad"].to_numpy(),
                                MIN_SPREAD_SHARE * by_user[col].shift(1).to_numpy(),
                                np.full(len(df), MIN_SPREAD)])
    df["z"] = (df["daily_change"] - base["median"]) / spread

    # Changes that are reversed almost completely within two records are data errors
    next_two = (by_user["delta"].shift(-1).fillna(0) + by_user["delta"].shift(-2).fillna(0))
    remaining = (df["delta"] + next_two).abs()
    big = df["z"].abs() > THRESHOLD
    error = big & (remaining < REVERSAL_SHARE * df["delta"].abs())
    # The record that undoes an error is not a shock either
    errors_by_user = error.groupby(df["user_id"])
    undo = errors_by_user.shift(1, fill_value=False) | errors_by_user.shift(2, fill_value=False)
    df["data_error"] = error | (big & undo)

    is_shock = (df["z"].abs() > THRESHOLD) & ~df["data_error"]
    df["shock"] = np.select([is_shock & (df["z"] > 0), is_shock & (df["z"] < 0)], ["gain", "loss"], "")

    out = df[["user_id", "screen_name", "name", "date", col,
              "gap_days", "daily_change", "z", "data_error", "shock"]]
    OUT_FILE.parent.mkdir(parents=True, exist_ok=True)
    out.to_csv(OUT_FILE, index=False)

    # ---- Summary ----
    shocks = out[out["shock"] != ""]
    print("days with a z-score:", out["z"].notna().sum())
    print("data errors removed:", out["data_error"].sum())
    print("accounts with shocks:", shocks["user_id"].nunique(), "of", out["user_id"].nunique())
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
