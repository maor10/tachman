import pandas as pd
from matplotlib import pyplot as plt

from smallmoney.polymarket import fetch_game
from smallmoney.nfl import load_plays
from matplotlib.dates import MinuteLocator, DateFormatter

def points(r):
    if r.get("touchdown", 0) == 1: return 6
    if r.get("field_goal_result") == "made": return 3
    if r.get("extra_point_result") == "good": return 1
    if r.get("two_point_conv_result") == "success": return 2
    if r.get("safety", 0) == 1: return 2
    raise Exception("OH no")

def annotate_scoring_points(ax, scoring: pd.DataFrame):
    """
    time_of_day is already UTC. Draw a vertical line per scoring play
    and label with only the points from that play.
    """
    def _desc(r):
        return f"{r['posteam']} {points(r)}"

    s = scoring.copy()
    s["utc_time"] = pd.to_datetime(scoring["time_of_day"], errors="raise", format='mixed', utc=True)
    s["desc"] = s.apply(_desc, axis=1)
    s = s.sort_values('utc_time')

    ymax = ax.get_ylim()[1]
    for _, row in s.iterrows():
        t = row["utc_time"]
        ax.axvline(t, linestyle="--", linewidth=1, alpha=0.7)
        ax.text(t, ymax, f"{row['desc']}", rotation=90, va="top", ha="right", fontsize=8, alpha=0.9)


def main():
    prices = fetch_game("nfl-sf-nyg-2025-11-02")  # already 1-min samples from API

    fig, ax = plt.subplots(figsize=(20, 4.8))
    prices.plot(ax=ax)

    ax.set_title("Prices")
    ax.set_ylabel("Price (%)")
    ax.set_xlabel("Time (UTC)")

    # ticks every 5 min
    ax.xaxis.set_major_locator(MinuteLocator(interval=1))
    ax.xaxis.set_major_formatter(DateFormatter("%H:%M"))
    for lbl in ax.get_xticklabels():
        lbl.set_rotation(90)

    # axis lines
    ax.set_axisbelow(True)                       # put grid behind the line
    ax.grid(axis="x", which="major", linestyle="--", linewidth=0.6, alpha=0.6)
    ax.grid(axis="x", which="minor", linestyle=":", linewidth=0.4, alpha=0.4)
    ax.grid(axis="y", which="major", linestyle="--", linewidth=0.6, alpha=0.6)

    annotate_scoring_points(ax, load_plays("NYG", "SF"))

    plt.tight_layout()
    plt.show()