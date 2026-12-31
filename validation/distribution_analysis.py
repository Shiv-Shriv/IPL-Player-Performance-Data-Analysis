import matplotlib.pyplot as plt
from scipy import stats

from core.impact_score import (
    scored_alltime_batting,
    scored_alltime_bowling,
    scored_recent_batting,
    scored_recent_bowling
)


def analyze_distribution(data, score_col, title):

    scores = data[score_col].dropna()

    print("\n", title)
    print("Skewness:", scores.skew())
    print("Excess Kurtosis:", scores.kurt())

    fig, axes = plt.subplots(1, 2, figsize=(12, 5))

    axes[0].hist(scores, bins=20, edgecolor="black")
    axes[0].set_title("Score Distribution")
    axes[0].set_xlabel("Score")
    axes[0].set_ylabel("Frequency")

    stats.probplot(scores, dist="norm", plot=axes[1])
    axes[1].set_title("Normal Q-Q Plot")

    fig.suptitle(title)
    plt.tight_layout()
    fig.savefig(
    f"outputs/figures/{title.lower().replace(' ', '_')}.png",
    dpi=300,
    bbox_inches="tight"
    )


analyze_distribution(
    scored_alltime_batting,
    "batting_score",
    "All-Time Batting"
)

analyze_distribution(
    scored_alltime_bowling,
    "bowling_score",
    "All-Time Bowling"
)

analyze_distribution(
    scored_recent_batting,
    "batting_score",
    "Recent Batting"
)

analyze_distribution(
    scored_recent_bowling,
    "bowling_score",
    "Recent Bowling"
)

plt.show()