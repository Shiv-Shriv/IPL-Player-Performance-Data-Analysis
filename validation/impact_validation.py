import numpy as np
import pandas as pd
from scipy import stats

from core.impact_score import (
    alltime_impact,
    recent_impact,
    alltime_rho,
    recent_rho,
    get_impact_leaderboard,
    get_disciplinary_leaderboard
)



def validate_impact(data, title, rho):

    full = data[data["score_status"] == "Full"]

    partial = data[data["score_status"] == "Partial"]

    insufficient = data[
        data["score_status"] == "Insufficient Data"
    ]

    # 1. Population integrity
    assert data.index.is_unique, "Duplicate players"

    assert len(full) + len(partial) + len(insufficient) == len(data), \
        "Invalid score statuses"

    # 2. Missing score handling
    assert full["impact_score"].notna().all(), \
        "Missing full scores"

    assert partial["impact_score"].notna().all(), \
        "Missing partial scores"

    assert insufficient["impact_score"].isna().all(), \
        "Unexpected insufficient-data scores"

    # 3. Score bounds
    valid_scores = data["impact_score"].dropna()

    assert valid_scores.between(0, 100).all(), \
        "Scores outside valid range"

    # 4. Specialist scoring
    batters = full[full["role"] == "Batter"]
    bowlers = full[full["role"] == "Bowler"]

    assert np.allclose(
        batters["impact_z_score"],
        batters["batting_z_score"]
    ), "Incorrect specialist batting scores"

    assert np.allclose(
        bowlers["impact_z_score"],
        bowlers["bowling_z_score"]
    ), "Incorrect specialist bowling scores"

    # 5. Partial eligibility
    assert (
        partial["batting_eligible"] ^
        partial["bowling_eligible"]
    ).all(), "Incorrect partial eligibility"

    if pd.isna(rho):
        rho = 0.0

    denominator = np.sqrt(0.52 + 0.48 * rho)

    batting_ar = full[
        full["role"] == "Batting All-Rounder"
    ]

    bowling_ar = full[
        full["role"] == "Bowling All-Rounder"
    ]

    expected_batting_ar = (
        0.6 * batting_ar["batting_z_score"] +
        0.4 * batting_ar["bowling_z_score"]
    ) / denominator

    expected_bowling_ar = (
        0.4 * bowling_ar["batting_z_score"] +
        0.6 * bowling_ar["bowling_z_score"]
    ) / denominator

    assert np.allclose(
        batting_ar["impact_z_score"],
        expected_batting_ar
    ), "Incorrect batting all-rounder scores"

    assert np.allclose(
        bowling_ar["impact_z_score"],
        expected_bowling_ar
    ), "Incorrect bowling all-rounder scores"



    expected_partial = partial["batting_z_score"].fillna(
        partial["bowling_z_score"]
    )

    assert np.allclose(
        partial["impact_z_score"],
        expected_partial
    ), "Incorrect partial scores"



    expected_impact = (
        100 * stats.norm.cdf(data["impact_z_score"])
    )

    assert np.allclose(
        data["impact_score"],
        expected_impact,
        equal_nan=True
    ), "Incorrect CDF transformation"


    print(f"\n{title}")
    print("All validation checks passed.")
    print("Total players:", len(data))
    print("Full scores:", len(full))
    print("Partial scores:", len(partial))
    print("Insufficient data:", len(insufficient))
    print("Minimum valid score:", valid_scores.min())
    print("Maximum valid score:", valid_scores.max())





def validate_leaderboards(period, data):

    overall = get_impact_leaderboard(period)

    assert (overall["score_status"] == "Full").all()

    assert len(overall) == (
        data["score_status"] == "Full"
    ).sum()

    assert overall["impact_score"].is_monotonic_decreasing

    for discipline in ["batting", "bowling"]:

        leaderboard = get_disciplinary_leaderboard(
            discipline, period
        )

        score_column = f"{discipline}_impact_score"

        assert leaderboard[score_column].notna().all()

        assert len(leaderboard) == (
            data[score_column].notna().sum()
        )

        assert leaderboard[score_column].is_monotonic_decreasing

    print(f"{period}: All leaderboard checks passed.")



if __name__ == "__main__":

    validate_impact(
        alltime_impact,
        "ALL-TIME VALIDATION",
        alltime_rho
    )

    validate_impact(
        recent_impact,
        "RECENT VALIDATION",
        recent_rho
    )

    validate_leaderboards("alltime", alltime_impact)
    validate_leaderboards("recent", recent_impact)