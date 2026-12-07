"""
Match the event calendar with the follower data.

Input : data/events.csv
        data/processed/account_stats_long.csv  (created by 01_build_account_stats.py)
Output: data/processed/events_matched.csv

For every event this script:
  1. finds the politician's account (by screen name, otherwise by display name),
  2. checks whether there is follower data on the event day and on the day before.

It does NOT look at the follower numbers themselves. The calendar is fixed
before the analysis, so that event days are not chosen after seeing the data.
"""
from pathlib import Path

import pandas as pd

EVENTS_FILE = Path("data/events.csv")
STATS_FILE = Path("data/processed/account_stats_long.csv")
OUT_FILE = Path("data/processed/events_matched.csv")


def normalize(text):
    """Lowercase and remove Turkish characters so that names can be compared."""
    table = str.maketrans("çğıöşüâîû", "cgiosuaiu")
    return str(text).casefold().translate(table).strip()


def find_account(event, accounts):
    """Return the user_id of the politician, or None if not found."""
    if isinstance(event["screen_name"], str) and event["screen_name"]:
        hit = accounts[accounts["screen_name_norm"] == normalize(event["screen_name"])]
        if len(hit) > 0:
            return hit["user_id"].iloc[0]
    hit = accounts[accounts["name_norm"].str.contains(normalize(event["politician"]), regex=False)]
    if len(hit) == 1:
        return hit["user_id"].iloc[0]
    return None


def main():
    events = pd.read_csv(EVENTS_FILE, parse_dates=["date"])
    stats = pd.read_csv(STATS_FILE, usecols=["user_id", "screen_name", "name", "date"],
                        parse_dates=["date"])

    accounts = stats.drop_duplicates("user_id")[["user_id", "screen_name", "name"]].copy()
    accounts["screen_name_norm"] = accounts["screen_name"].map(normalize)
    accounts["name_norm"] = accounts["name"].map(normalize)

    dates_per_user = stats.groupby("user_id")["date"].apply(set)

    rows = []
    for _, event in events.iterrows():
        user_id = find_account(event, accounts)
        dates = dates_per_user.get(user_id, set()) if user_id is not None else set()
        rows.append({
            **event.to_dict(),
            "user_id": user_id,
            "data_on_day": event["date"] in dates,
            "data_on_day_before": (event["date"] - pd.Timedelta(days=1)) in dates,
        })

    out = pd.DataFrame(rows)
    out["user_id"] = out["user_id"].astype("Int64")
    out["usable"] = out["user_id"].notna() & out["data_on_day"] & out["data_on_day_before"]
    OUT_FILE.parent.mkdir(parents=True, exist_ok=True)
    out.to_csv(OUT_FILE, index=False)

    # ---- Report ----
    pd.set_option("display.width", 200)
    print(out[["date", "politician", "event_type", "user_id",
               "data_on_day", "data_on_day_before", "usable"]]
          .assign(date=out["date"].dt.date).to_string(index=False))

    print("\naccount not found:", out["user_id"].isna().sum())
    print("usable events by type:")
    print(out[out["usable"]]["event_type"].value_counts())


if __name__ == "__main__":
    main()
