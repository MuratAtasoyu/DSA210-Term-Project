"""
Make the figures used in the README.

Input : data/processed/account_stats_long.csv
        data/processed/event_results.csv  (created by 04_test_hypothesis.py)
Output: figures/ogan_followers.png
        figures/event_percentiles.png
"""
from pathlib import Path

import matplotlib.pyplot as plt
import matplotlib.dates as mdates
import pandas as pd

STATS_FILE = Path("data/processed/account_stats_long.csv")
RESULTS_FILE = Path("data/processed/event_results.csv")
FIG_DIR = Path("figures")

BLUE, ORANGE = "#257de0", "#f47230"
INK, INK_2, GRID, AXIS = "#191919", "#666666", "#e7e7e7", "#c2c2c2"

plt.rcParams.update({
    "font.size": 11, "axes.edgecolor": AXIS, "axes.labelcolor": INK_2,
    "xtick.color": INK_2, "ytick.color": INK_2, "axes.titlecolor": INK,
    "axes.spines.top": False, "axes.spines.right": False,
})


def ogan_figure(stats):
    col = [c for c in stats.columns if "follower" in c.lower()][0]
    ogan = stats[stats["screen_name"].str.lower() == "drsinanogan"]
    ogan = ogan[(ogan["date"] >= "2023-05-01") & (ogan["date"] <= "2023-06-09")]

    fig, ax = plt.subplots(figsize=(9, 4.5))
    ax.plot(ogan["date"], ogan[col] / 1e6, color=BLUE, lw=2, marker="o", ms=4)
    ax.axvspan(pd.Timestamp("2023-05-25"), pd.Timestamp("2023-06-01"),
               color=GRID, alpha=0.6, lw=0)
    ax.text(pd.Timestamp("2023-05-28"), ax.get_ylim()[0], "no data\n26–31 May",
            ha="center", va="bottom", color=INK_2, fontsize=9)
    for day, label in [("2023-05-14", "First round"), ("2023-05-22", "Supports Erdoğan")]:
        ax.axvline(pd.Timestamp(day), color=INK_2, lw=1, ls="--")
        ax.text(pd.Timestamp(day), ax.get_ylim()[1], f" {label}", color=INK,
                va="top", ha="left", fontsize=9)

    ax.set_title("Sinan Oğan's followers, May–June 2023", loc="left")
    ax.set_ylabel("Followers (millions)")
    ax.xaxis.set_major_formatter(mdates.DateFormatter("%d %b"))
    ax.grid(axis="y", color=GRID, lw=0.8)
    fig.tight_layout()
    fig.savefig(FIG_DIR / "ogan_followers.png", dpi=150)
    plt.close(fig)


def percentile_figure(results):
    res = results.dropna(subset=["percentile"]).copy()
    res["label"] = res["politician"] + " (" + pd.to_datetime(res["date"]).dt.strftime("%d %b") + ")"
    res = res.sort_values(["event_type", "percentile"])

    groups = [("taking_sides", "Decision (taking sides)", ORANGE, "D"),
              ("visibility", "Visibility", BLUE, "o")]
    fig, ax = plt.subplots(figsize=(9, 2 + 0.35 * (len(res) + 1)))
    y = 0
    ticks, labels = [], []
    for key, name, color, marker in groups:
        part = res[res["event_type"] == key]
        ys = range(y, y + len(part))
        ax.scatter(part["percentile"], list(ys), color=color, marker=marker, s=60,
                   label=name, zorder=3, edgecolor="white", linewidth=1.5)
        ticks += list(ys)
        labels += list(part["label"])
        y += len(part) + 1

    ax.axvline(0.5, color=INK_2, lw=1, ls="--")
    ax.text(0.5, 1.0, " 0.5 = expected under H₀", color=INK_2, fontsize=9, va="bottom",
            transform=ax.get_xaxis_transform())
    ax.set_ylim(-0.7, y - 1.3)
    ax.set_yticks(ticks, labels)
    ax.set_xlim(-0.03, 1.03)
    ax.set_xlabel("Percentile of the event's 2-day follower change\n"
                  "(0 = worst day of the previous 60 days, 1 = best day)")
    ax.set_title("Follower change on event days", loc="left")
    ax.grid(axis="x", color=GRID, lw=0.8)
    ax.legend(frameon=False, loc="upper center", bbox_to_anchor=(0.5, -0.2), ncol=2)
    fig.tight_layout()
    fig.savefig(FIG_DIR / "event_percentiles.png", dpi=150)
    plt.close(fig)


def main():
    FIG_DIR.mkdir(exist_ok=True)
    stats = pd.read_csv(STATS_FILE, parse_dates=["date"])
    ogan_figure(stats)
    percentile_figure(pd.read_csv(RESULTS_FILE))
    print("saved:", *sorted(p.name for p in FIG_DIR.glob("*.png")))


if __name__ == "__main__":
    main()
