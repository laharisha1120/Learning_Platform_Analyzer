"""Optional charts."""
from pathlib import Path

import matplotlib
import matplotlib.pyplot as plt


def use_headless_backend():
    matplotlib.use("Agg")


def _finish(fig, path, show):
    fig.tight_layout()
    if path:
        Path(path).parent.mkdir(parents=True, exist_ok=True)
        fig.savefig(path, dpi=130)
    if show:
        plt.show()
    plt.close(fig)


def enrolment_chart(stats_df, path=None, show=False):
    fig, ax = plt.subplots(figsize=(9, 5))
    d = stats_df.iloc[::-1]
    bars = ax.barh(d["title"], d["enrolments"], color="#2a6f97")
    for bar, rate in zip(bars, d["completion_rate"]):
        ax.text(bar.get_width() + 0.2, bar.get_y() + bar.get_height() / 2, f"{rate}% done", va="center", fontsize=8)
    ax.set_title("Course Enrolments (label = completion rate)")
    ax.set_xlabel("Enrolments")
    ax.set_xlim(0, d["enrolments"].max() * 1.25 if len(d) else 1)
    _finish(fig, path, show)


def trend_chart(monthly_df, path=None, show=False):
    fig, ax = plt.subplots(figsize=(8, 4.5))
    ax.plot(monthly_df["month"], monthly_df["enrolments"], marker="o", color="#e07a1f")
    ax.set_title("Monthly Enrolment Trend")
    ax.set_xlabel("Month")
    ax.set_ylabel("Enrolments")
    ax.grid(alpha=0.3)
    _finish(fig, path, show)
