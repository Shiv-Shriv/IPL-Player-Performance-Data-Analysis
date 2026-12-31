import pandas as pd
from core.impact_score import (
    deliveries,
    recent_deliveries,
    alltime_batting,
    alltime_bowling,
    recent_batting,
    recent_bowling
)

from core.impact_score import (
    alltime_player_scores,
    recent_player_scores
)

def calculate_player_matches(data):

    batting_matches = data[
        ["batsman", "matchId"]
    ].rename(columns={"batsman": "player"})

    non_striker_matches = data[
        ["non_striker", "matchId"]
    ].rename(columns={"non_striker": "player"})

    bowling_matches = data[
        ["bowler", "matchId"]
    ].rename(columns={"bowler": "player"})

    player_matches = pd.concat([
        batting_matches,
        non_striker_matches,
        bowling_matches
    ])

    player_matches = player_matches.drop_duplicates()

    return player_matches.groupby("player")["matchId"].nunique()


def analyze_player_roles(batting_data, bowling_data, player_matches):

    role_data = pd.DataFrame({
        "balls_faced": batting_data["balls_faced"],
        "balls_bowled": bowling_data["balls_bowled"],
        "batting_matches": batting_data["innings_played"],
        "bowling_matches": bowling_data["matches_played"],
        "total_matches": player_matches
    }).fillna(0)

    role_data["bf_per_match"] = (
        role_data["balls_faced"] / role_data["total_matches"]
    )

    role_data["bb_per_match"] = (
        role_data["balls_bowled"] / role_data["total_matches"]
    )

    role_data["batting_appearance_percent"] = (
        role_data["batting_matches"] / role_data["total_matches"]
    ) * 100

    role_data["bowling_appearance_percent"] = (
        role_data["bowling_matches"] / role_data["total_matches"]
    ) * 100

    return role_data


def test_role_classification(data, min_bf=5, min_bb=5,
                             min_bat_app=50, min_bowl_app=50):

    classified_data = data.copy()

    meaningful_batting = (
        (data["bf_per_match"] >= min_bf) &
        (data["batting_appearance_percent"] >= min_bat_app)
    )

    meaningful_bowling = (
        (data["bb_per_match"] >= min_bb) &
        (data["bowling_appearance_percent"] >= min_bowl_app)
    )

    classified_data["role"] = "Unclassified"

    classified_data.loc[
        meaningful_batting, "role"
    ] = "Batter"

    classified_data.loc[
        meaningful_bowling, "role"
    ] = "Bowler"

    classified_data.loc[
        meaningful_batting & meaningful_bowling, "role"
    ] = "All-Rounder"

    return classified_data

def analyze_role_eligibility(role_data, score_data, title):

    classified = test_role_classification(role_data)

    combined = classified.join(
        score_data,
        how="left"
    )

    combined["batting_eligible"] = (
        combined["batting_score"].notna()
    )

    combined["bowling_eligible"] = (
        combined["bowling_score"].notna()
    )

    print("\n", title)

    print(pd.crosstab(
        combined["role"],
        [
            combined["batting_eligible"],
            combined["bowling_eligible"]
        ]
    ))

    return combined



alltime_matches = calculate_player_matches(deliveries)
recent_matches = calculate_player_matches(recent_deliveries)


alltime_roles = analyze_player_roles(
    alltime_batting,
    alltime_bowling,
    alltime_matches
)

recent_roles = analyze_player_roles(
    recent_batting,
    recent_bowling,
    recent_matches
)

players = [
    # Specialist batters
    "V Kohli",
    "RG Sharma",
    "AB de Villiers",
    "MS Dhoni",
    "SK Raina",

    # Specialist bowlers
    "A Mishra",
    "JJ Bumrah",
    "YS Chahal",
    "R Ashwin",
    "B Kumar",

    # Conventional all-rounders
    "AD Russell",
    "SP Narine",
    "RA Jadeja",
    "HH Pandya",
    "GJ Maxwell",
    "SR Watson",
    "KA Pollard",
    "AR Patel",
    "Shakib Al Hasan",
    "SM Curran",
    "MP Stoinis",

    # Borderline cases
    "AK Markram",
    "DJ Hooda",
    "VR Iyer",
    "Washington Sundar",
    "R Tewatia",
    "KH Pandya"
]


def analyze_role_sensitivity(data, title):

    baseline = test_role_classification(data)

    experiments = [
        ("Baseline", 5, 5, 50, 50),
        ("BF = 4", 4, 5, 50, 50),
        ("BF = 6", 6, 5, 50, 50),
        ("BB = 4", 5, 4, 50, 50),
        ("BB = 6", 5, 6, 50, 50),
        ("Appearance = 40%", 5, 5, 40, 40),
        ("Appearance = 60%", 5, 5, 60, 60)
    ]

    results = []

    for name, bf, bb, bat_app, bowl_app in experiments:

        classified = test_role_classification(
            data, bf, bb, bat_app, bowl_app
        )

        counts = classified["role"].value_counts()

        changed = (
            classified["role"] != baseline["role"]
        ).sum()

        results.append({
            "experiment": name,
            "batters": counts.get("Batter", 0),
            "bowlers": counts.get("Bowler", 0),
            "all_rounders": counts.get("All-Rounder", 0),
            "unclassified": counts.get("Unclassified", 0),
            "roles_changed": changed
        })

    print("\n", title)
    print(pd.DataFrame(results).to_string(index=False))

def analyze_allrounder_scores(data, title):

    allrounders = data[
        (data["role"] == "All-Rounder") &
        (data["batting_eligible"]) &
        (data["bowling_eligible"])
    ]

    scores = allrounders[
        ["batting_z_score", "bowling_z_score"]
    ]

    print("\n", title)

    print("Eligible all-rounders:", len(scores))

    print("\nDescriptive Statistics:")
    print(scores.describe())

    print("\nPopulation Standard Deviation:")
    print(scores.std(ddof=0))

    print("\nPearson Correlation:")
    print(scores.corr(method="pearson"))

    print("\nSpearman Correlation:")
    print(scores.corr(method="spearman"))

    print("\nIndividual Scores:")
    print(scores.round(3).to_string())



def analyze_role_sample_size(data, title):

    classified = test_role_classification(data)

    all_rounders = classified[
        classified["role"] == "All-Rounder"
    ]

    print("\n", title)
    print("Total all-rounders:", len(all_rounders))

    for minimum in [5, 10, 15, 20]:

        remaining = all_rounders[
            all_rounders["total_matches"] >= minimum
        ]

        print(
            "Minimum matches:", minimum,
            "| Remaining:", len(remaining),
            "| Excluded:", len(all_rounders) - len(remaining)
        )



alltime_role_eligibility = analyze_role_eligibility(
    alltime_roles,
    alltime_player_scores,
    "ALL-TIME"
)

recent_role_eligibility = analyze_role_eligibility(
    recent_roles,
    recent_player_scores,
    "RECENT"
)

analyze_allrounder_scores(
    alltime_role_eligibility,
    "ALL-TIME ALL-ROUNDERS"
)

analyze_allrounder_scores(
    recent_role_eligibility,
    "RECENT ALL-ROUNDERS"
)