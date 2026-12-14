"""
Hypothesis test: do political decisions cause follower loss?

H0: On days with a political decision, a politician's follower change is not
    different from their normal change.
H1: On days with a political decision, a politician's follower change is lower
    than their normal change.

Input : data/processed/account_stats_long.csv
        data/processed/events_matched.csv  (created by 02_check_events.py)

Method
------
For each event on day d:
  * Event change    = followers(d+1) - followers(d-1).
    This 2-day window covers the announcement whatever time of day the data
    was collected.
  * Normal changes  = the same 2-day change for every day in the 60 days
    before the event (d-61 ... d-2).
  * Percentile      = share of normal days with a smaller change than the event.
    0.05 means "the event was in the bottom 5% of this politician's days".

If H0 is true, the event is just a random day, so its percentile is equally
likely to be anywhere between 0 and 1 and the average percentile is 0.5.
If H1 is true, decision days are low, so the average percentile is below 0.5.

Test: one-sample t-test, H0: mean percentile = 0.5, H1: mean percentile < 0.5,
alpha = 0.05. The Wilcoxon signed-rank test is reported as a check because the
sample is small. Missing days are filled by linear interpolation.
"""
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats

STATS_FILE = Path("data/processed/account_stats_long.csv")
EVENTS_FILE = Path("data/processed/events_matched.csv")
OUT_FILE = Path("data/processed/event_results.csv")

ALPHA = 0.05
BASELINE_DAYS = 60
MIN_BASELINE = 20


def followers_column(df):
    return [c for c in df.columns if "follower" in c.lower()][0]


def event_percentile(series, day):
    """Return (event change, percentile) for one politician and one event day."""
    start = day - pd.Timedelta(days=BASELINE_DAYS + 2)
    end = day + pd.Timedelta(days=1)
    daily = (series.reindex(pd.date_range(start, end, freq="D"))
                   .interpolate(limit_area="inside"))
    two_day = daily.shift(-1) - daily.shift(1)  # value at t = followers(t+1) - followers(t-1)

    event_change = two_day.get(day, np.nan)
    baseline = two_day[start + pd.Timedelta(days=1): day - pd.Timedelta(days=2)].dropna()
    if np.isnan(event_change) or len(baseline) < MIN_BASELINE:
        return event_change, np.nan
    smaller = (baseline < event_change).sum() + 0.5 * (baseline == event_change).sum()
    return event_change, smaller / len(baseline)


def run_test(percentiles, label):
    p = np.asarray(percentiles)
    t = stats.ttest_1samp(p, 0.5, alternative="less")
    w = stats.wilcoxon(p - 0.5, alternative="less")
    print(f"\n--- {label} (n = {len(p)}) ---")
    print(f"mean percentile : {p.mean():.3f}   (0.5 expected under H0)")
    print(f"t-test          : t = {t.statistic:.2f}, p = {t.pvalue:.4f}")
    print(f"Wilcoxon check  : p = {w.pvalue:.4f}")
    if t.pvalue < ALPHA:
        print(f"Decision        : p < {ALPHA} -> reject H0")
    else:
        print(f"Decision        : p >= {ALPHA} -> fail to reject H0")


def main():
    stats_df = pd.read_csv(STATS_FILE, parse_dates=["date"])
    col = followers_column(stats_df)
    events = pd.read_csv(EVENTS_FILE, parse_dates=["date"])
    events = events[events["usable"]].copy()

    series_by_user = {uid: g.set_index("date")[col].sort_index()
                      for uid, g in stats_df.groupby("user_id")}
    handle_by_user = stats_df.drop_duplicates("user_id").set_index("user_id")["screen_name"]

    rows = []
    for _, ev in events.iterrows():
        uid = int(ev["user_id"])
        change, pct = event_percentile(series_by_user[uid], ev["date"])
        rows.append({"date": ev["date"].date(), "politician": ev["politician"],
                     "matched_account": handle_by_user[uid], "event_type": ev["event_type"],
                     "change_2_days": change, "percentile": pct})
    res = pd.DataFrame(rows)
    OUT_FILE.parent.mkdir(parents=True, exist_ok=True)
    res.to_csv(OUT_FILE, index=False)

    print(res.assign(percentile=res["percentile"].round(3)).to_string(index=False))

    decisions = res[(res["event_type"] == "taking_sides") & res["percentile"].notna()]
    run_test(decisions["percentile"], "Decision events")

    is_ogan = (decisions["politician"] == "Sinan Oğan") & (decisions["date"].astype(str) == "2023-05-22")
    run_test(decisions.loc[~is_ogan, "percentile"], "Decision events without Oğan (22 May)")

    visibility = res[(res["event_type"] == "visibility") & res["percentile"].notna()]
    print(f"\nFor comparison, mean percentile of visibility events: "
          f"{visibility['percentile'].mean():.3f} (n = {len(visibility)})")


if __name__ == "__main__":
    main()
