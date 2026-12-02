"""
Merge all monthly account_statistics files into one long table.

Input : data/raw/profiles/account_statistics_*.jsons(.gz)
Output: data/processed/account_stats_long.csv
        one row per (account, date): followers, friends, tweets, listed, favourites

Also prints a coverage report so we can see which dates are missing
(important around the election days: 14 May and 28 May 2023).
"""
import gzip
import json
from pathlib import Path

import pandas as pd

RAW_DIR = Path("data/raw/profiles")
OUT_FILE = Path("data/processed/account_stats_long.csv")


def open_any(path):
    """Open both compressed (.gz) and already extracted files."""
    if path.suffix == ".gz":
        return gzip.open(path, "rt", encoding="utf-8")
    return open(path, encoding="utf-8")


def main():
    files = sorted(RAW_DIR.glob("account_statistics_*.jsons*"))
    if not files:
        raise SystemExit(f"No files found in {RAW_DIR}. Check the folder.")

    rows = []
    for path in files:
        with open_any(path) as fh:
            for line in fh:
                acc = json.loads(line)
                for date, stats in acc["stats"].items():
                    rows.append({
                        "user_id": acc["id"],
                        "screen_name": acc["screen_name"],
                        "name": acc["name"],
                        "date": date,
                        **stats,
                    })
        print(f"read {path.name}")

    df = pd.DataFrame(rows)
    df["date"] = pd.to_datetime(df["date"])
    # The same account/date may appear in two monthly files
    df = (df.drop_duplicates(["user_id", "date"])
            .sort_values(["user_id", "date"])
            .reset_index(drop=True))

    OUT_FILE.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(OUT_FILE, index=False)

    # ---- Coverage report ----
    print("\n=== Summary ===")
    print("rows      :", len(df))
    print("accounts  :", df["user_id"].nunique())
    print("date range:", df["date"].min().date(), "->", df["date"].max().date())

    all_days = pd.date_range(df["date"].min(), df["date"].max(), freq="D")
    present = set(df["date"])
    missing = [d.date() for d in all_days if d not in present]
    print("missing days:", len(missing))
    for d in missing:
        print("  ", d)

    print("\naccounts recorded per month:")
    print(df.groupby(df["date"].dt.to_period("M"))["user_id"].nunique())

    for day in ["2023-02-06", "2023-05-14", "2023-05-22", "2023-05-28"]:
        n = (df["date"] == day).sum()
        print(f"accounts with data on {day}: {n}")


if __name__ == "__main__":
    main()
