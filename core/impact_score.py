import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from scipy import stats
from processing.data_loader import load_data

from processing.categorization import build_player_categories

matches, deliveries = load_data()

max_year = deliveries["date"].dt.year.max()
recent_years = [max_year, max_year - 1, max_year - 2]

recent_deliveries = deliveries[
    deliveries["date"].dt.year.isin(recent_years)
]

def aggregate_batting_stats(data):
    runs =  data.groupby("batsman")["batsman_runs"].sum()
    legal_bf = data[data["isWide"].isna()]
    balls_faced = legal_bf.groupby("batsman").size()

    dismissal_data = data[(data["player_dismissed"].notna()) &(~data["dismissal_kind"].isin(["retired hurt"]))]

    dismissals = dismissal_data.groupby("player_dismissed").size()

    boundary_data = data[data["batsman_runs"].isin([4, 6])]
    
    boundaries = boundary_data.groupby("batsman").size()

    innings_played = data.groupby("batsman")["matchId"].nunique()

    dot_data = legal_bf[legal_bf["batsman_runs"] == 0]
    dot_balls = dot_data.groupby("batsman").size()
    
    batting_stats = pd.DataFrame({
    "runs": runs,
    "balls_faced": balls_faced,
    "dismissals": dismissals,
    "boundaries": boundaries,
    "innings_played": innings_played,
    "dot_balls": dot_balls
    }).fillna(0)

    batting_stats["average"] = (batting_stats["runs"]/batting_stats["dismissals"].replace(0, np.nan))

    batting_stats["strike_rate"] = (batting_stats["runs"] /batting_stats["balls_faced"].replace(0, np.nan)) * 100

    batting_stats["boundary_percent"] = (batting_stats["boundaries"]/batting_stats["balls_faced"].replace(0, np.nan)) * 100

    batting_stats["ball_boundary_ratio"] = (batting_stats["balls_faced"]/batting_stats["boundaries"].replace(0, np.nan))

    batting_stats["runs_per_innings"] = (batting_stats["runs"]/batting_stats["innings_played"].replace(0, np.nan))

    batting_stats["dot_ball_percent"] = (batting_stats["dot_balls"] /batting_stats["balls_faced"].replace(0, np.nan)) * 100

    return batting_stats


def aggregate_bowling_stats(data):
    legal_bb = data[
        (data["isWide"].isna()) &
        (data["isNoBall"].isna())
    ]

    balls_bowled = legal_bb.groupby("bowler").size()

    valid_wickets = [
    "caught",
    "bowled",
    "lbw",
    "stumped",
    "caught and bowled",
    "hit wicket"
    ]

    wicket_data = data[data["dismissal_kind"].isin(valid_wickets)]

    wickets = wicket_data.groupby("bowler").size()

    bowler_runs = (data["total_runs"]- data["Byes"].fillna(0)- data["LegByes"].fillna(0)- data["Penalty"].fillna(0))

    runs_conceded = bowler_runs.groupby(data["bowler"]).sum()

    matches_played = data.groupby("bowler")["matchId"].nunique()

    dot_data = legal_bb[legal_bb["total_runs"] == 0]

    dot_balls = dot_data.groupby("bowler").size()

    boundary_data = legal_bb[legal_bb["batsman_runs"].isin([4, 6])]

    boundaries_conceded = boundary_data.groupby("bowler").size()

    bowling_stats = pd.DataFrame({
        "balls_bowled": balls_bowled,
        "wickets": wickets,
        "runs_conceded": runs_conceded,
        "matches_played": matches_played,
        "dot_balls": dot_balls,
        "boundaries_conceded": boundaries_conceded
    }).fillna(0)

    bowling_stats["economy"] = (bowling_stats["runs_conceded"]*6 / bowling_stats["balls_bowled"].replace(0, np.nan))
    bowling_stats["bowling_strike_rate"] = (bowling_stats["balls_bowled"]/bowling_stats["wickets"].replace(0, np.nan))
    bowling_stats["wickets_per_match"] = (bowling_stats["wickets"]/bowling_stats["matches_played"].replace(0, np.nan))
    bowling_stats["dot_ball_percent"] = (bowling_stats["dot_balls"]/bowling_stats["balls_bowled"].replace(0, np.nan))*100
    bowling_stats["boundary_conceded_percent"] = (bowling_stats["boundaries_conceded"] /bowling_stats["balls_bowled"].replace(0, np.nan)) * 100

    bowling_stats["bowling_average"] = (bowling_stats["runs_conceded"]/bowling_stats["wickets"].replace(0, np.nan))
    bowling_stats["wicket_rate"] = (
    bowling_stats["wickets"]
    / bowling_stats["balls_bowled"].replace(0, np.nan))

    return bowling_stats

def min_max_normalize(series):
    min_val = series.min()
    max_val = series.max()

    if max_val == min_val:
        return series.where(series.isna(), 0.5)

    normalized = (series - min_val) / (max_val - min_val)

    return normalized

def inverted_min_max_normalize(series):
   return 1 - min_max_normalize(series)

def log_min_max_normalize(series):
    return min_max_normalize(np.log1p(series))


def calculate_batting_benchmarks(data):
    total_runs = data["runs"].sum()
    total_balls = data["balls_faced"].sum()
    total_dismissals = data["dismissals"].sum()
    total_innings = data["innings_played"].sum()
    total_boundaries = data["boundaries"].sum()
    total_dot_balls = data["dot_balls"].sum()

    return {
        "average": total_runs / total_dismissals if total_dismissals > 0 else np.nan,

        "strike_rate": (total_runs / total_balls) * 100 if total_balls > 0 else np.nan,

        "runs_per_innings": total_runs / total_innings if total_innings > 0 else np.nan,

        "boundary_percent": (total_boundaries / total_balls) * 100 if total_balls > 0 else np.nan,

        "dot_ball_percent": (total_dot_balls / total_balls) * 100 if total_balls > 0 else np.nan,

        "runs_per_ball": total_runs / total_balls if total_balls > 0 else np.nan,

        "dismissal_rate": total_dismissals / total_balls if total_balls > 0 else np.nan,
    }



def calculate_bowling_benchmarks(data):
    total_wickets = data["wickets"].sum()
    total_balls = data["balls_bowled"].sum()
    total_runs = data["runs_conceded"].sum()
    total_matches = data["matches_played"].sum()
    total_dot_balls = data["dot_balls"].sum()
    total_boundaries = data["boundaries_conceded"].sum()

    return {
        "economy": (total_runs / total_balls) * 6 if total_balls > 0 else np.nan,

        "wicket_rate": total_wickets / total_balls if total_balls > 0 else np.nan,

        "wickets_per_match": total_wickets / total_matches if total_matches > 0 else np.nan,

        "dot_ball_percent": (total_dot_balls / total_balls) * 100 if total_balls > 0 else np.nan,

        "boundary_conceded_percent": (total_boundaries / total_balls) * 100 if total_balls > 0 else np.nan
    }


def shrink_rate(numerator, denominator, benchmark, k, multiplier=1):
    return (
        (numerator * multiplier + k * benchmark)/(denominator + k)
    )


def shrink_batting_stats(data, benchmarks, k_balls=100, k_innings=3):
    adjusted_data = data.copy()

    adjusted_data["adj_strike_rate"] = shrink_rate(
        data["runs"], data["balls_faced"], benchmarks["strike_rate"], k=k_balls, multiplier=100
    )

    adjusted_data["adj_runs_per_ball"] = shrink_rate(
        data["runs"], data["balls_faced"], benchmarks["runs_per_ball"], k=k_balls
    )

    adjusted_data["adj_dismissal_rate"] = shrink_rate(
        data["dismissals"], data["balls_faced"], benchmarks["dismissal_rate"], k=k_balls
    )

    adjusted_data["adj_average"] = (
        adjusted_data["adj_runs_per_ball"]/adjusted_data["adj_dismissal_rate"].replace(0, np.nan)
    )

    adjusted_data["adj_boundary_percent"] = shrink_rate(
        data["boundaries"], data["balls_faced"], benchmarks["boundary_percent"], k=k_balls, multiplier=100
    )

    adjusted_data["adj_dot_ball_percent"] = shrink_rate(
        data["dot_balls"], data["balls_faced"], benchmarks["dot_ball_percent"], k=k_balls, multiplier=100
    )

    adjusted_data["adj_runs_per_innings"] = shrink_rate(
        data["runs"], data["innings_played"], benchmarks["runs_per_innings"], k=k_innings
    )

    return adjusted_data


def shrink_bowling_stats(data, benchmarks, k_balls=100, k_matches=3):
    adjusted_data = data.copy()

    adjusted_data["adj_economy"] = shrink_rate(
        data["runs_conceded"], data["balls_bowled"], benchmarks["economy"], k_balls, 6
    )
    adjusted_data["adj_wicket_rate"] = shrink_rate(
        data["wickets"], data["balls_bowled"], benchmarks["wicket_rate"], k_balls
    )
    adjusted_data["adj_wickets_per_match"] = shrink_rate(
        data["wickets"], data["matches_played"], benchmarks["wickets_per_match"], k_matches
    )
    adjusted_data["adj_dot_ball_percent"] = shrink_rate(
        data["dot_balls"], data["balls_bowled"], benchmarks["dot_ball_percent"], k_balls, 100
    )
    adjusted_data["adj_boundary_conceded_percent"] = shrink_rate(
        data["boundaries_conceded"], data["balls_bowled"], benchmarks["boundary_conceded_percent"], k_balls, 100
    )

    adjusted_data["adj_bowling_strike_rate"] = (1 / adjusted_data["adj_wicket_rate"].replace(0, np.nan))
    return adjusted_data


def normalize_batting_stats(data, adjusted=False):
    normalized_data = data.copy()
    prefix = "adj_" if adjusted else ""

    normalized_data["norm_runs"] = log_min_max_normalize(data["runs"])
    normalized_data["norm_average"] = min_max_normalize(data[prefix+"average"])
    normalized_data["norm_strike_rate"] = min_max_normalize(data[prefix+"strike_rate"])
    normalized_data["norm_runs_per_innings"] = min_max_normalize(data[prefix+"runs_per_innings"])
    normalized_data["norm_boundary_percent"] = min_max_normalize(data[prefix+"boundary_percent"])
    normalized_data["norm_dot_ball_percent"] = inverted_min_max_normalize(data[prefix+"dot_ball_percent"])

    return normalized_data

def normalize_bowling_stats(data, adjusted=False):
    normalized_data = data.copy()
    prefix = "adj_" if adjusted else ""

    normalized_data["norm_wickets"] = log_min_max_normalize(data["wickets"])
    normalized_data["norm_economy"] = inverted_min_max_normalize(data[prefix+"economy"])
    normalized_data["norm_wicket_rate"] = min_max_normalize(data[prefix+"wicket_rate"])
    normalized_data["norm_wickets_per_match"] = min_max_normalize(data[prefix+"wickets_per_match"])
    normalized_data["norm_dot_ball_percent"] = min_max_normalize(data[prefix+"dot_ball_percent"])
    normalized_data["norm_boundary_conceded_percent"] = inverted_min_max_normalize(data[prefix+"boundary_conceded_percent"])

    return normalized_data


def calculate_batting_score(data):
    scored_data = data.copy()

    scored_data["batting_score"] = 100 * (
        0.35 * data["norm_runs"]
        + 0.25 * data["norm_average"]
        + 0.25 * data["norm_strike_rate"]
        + 0.05 * data["norm_runs_per_innings"]
        + 0.05 * data["norm_boundary_percent"]
        + 0.05 * data["norm_dot_ball_percent"]
    )

    return scored_data


def calculate_bowling_score(data):
    scored_data = data.copy()

    scored_data["bowling_score"] = 100 * (
        0.35 * data["norm_wickets"]
        + 0.25 * data["norm_economy"]
        + 0.25 * data["norm_wicket_rate"]
        + 0.05 * data["norm_wickets_per_match"]
        + 0.075 * data["norm_dot_ball_percent"]
        + 0.025 * data["norm_boundary_conceded_percent"]
    )

    return scored_data


def standardize_score(series):
    score_mean = series.mean()
    score_sd = series.std(ddof=0)

    if score_sd == 0:
        return series.where(series.isna(), 0.0)

    return (series - score_mean)/score_sd



def combine_player_scores(batting_data, bowling_data):

    batting_scores = batting_data[
        ["batting_score", "batting_z_score"]
    ]

    bowling_scores = bowling_data[
        ["bowling_score", "bowling_z_score"]
    ]

    combined_data = batting_scores.join(
        bowling_scores,
        how="outer"
    )

    return combined_data


def merge_categories_and_scores(category_data, score_data):

    combined_data = category_data.join(
        score_data,
        how="left"
    )

    combined_data["batting_eligible"] = (
        combined_data["batting_z_score"].notna()
    )

    combined_data["bowling_eligible"] = (
        combined_data["bowling_z_score"].notna()
    )

    return combined_data



def calculate_allrounder_correlation(data):

    allrounders = data[
        data["role"].isin([
            "Batting All-Rounder",
            "Bowling All-Rounder",
            "All-Rounder"
        ]) &
        data["batting_eligible"] &
        data["bowling_eligible"]
    ]

    correlation = allrounders["batting_z_score"].corr(
        allrounders["bowling_z_score"]
    )

    return correlation




def calculate_combined_impact(data, rho):

    impact_data = data.copy()

    impact_data["impact_z_score"] = np.nan
    impact_data["score_status"] = "Insufficient Data"

    if pd.isna(rho):
        rho = 0.0

    denominator = np.sqrt(0.52 + 0.48 * rho)

    batters = impact_data["role"] == "Batter"
    bowlers = impact_data["role"] == "Bowler"

    batting_ar = impact_data["role"] == "Batting All-Rounder"
    bowling_ar = impact_data["role"] == "Bowling All-Rounder"

    allrounders = batting_ar | bowling_ar

    bat_eligible = impact_data["batting_eligible"]
    bowl_eligible = impact_data["bowling_eligible"]

    both_eligible = bat_eligible & bowl_eligible

    impact_data.loc[
        batters & bat_eligible, "impact_z_score"
    ] = impact_data["batting_z_score"]

    impact_data.loc[
        bowlers & bowl_eligible, "impact_z_score"
    ] = impact_data["bowling_z_score"]

    impact_data.loc[
        (batters & bat_eligible) |
        (bowlers & bowl_eligible),
        "score_status"
    ] = "Full"

    impact_data.loc[
        batting_ar & both_eligible, "impact_z_score"
    ] = (
        0.6 * impact_data["batting_z_score"] +
        0.4 * impact_data["bowling_z_score"]
    ) / denominator

    impact_data.loc[
        bowling_ar & both_eligible, "impact_z_score"
    ] = (
        0.4 * impact_data["batting_z_score"] +
        0.6 * impact_data["bowling_z_score"]
    ) / denominator

    impact_data.loc[
        allrounders & both_eligible, "score_status"
    ] = "Full"


    batting_only = allrounders & bat_eligible & ~bowl_eligible

    bowling_only = allrounders & bowl_eligible & ~bat_eligible

    impact_data.loc[
        batting_only, "impact_z_score"
    ] = impact_data["batting_z_score"]

    impact_data.loc[
        bowling_only, "impact_z_score"
    ] = impact_data["bowling_z_score"]

    impact_data.loc[
        batting_only | bowling_only, "score_status"
    ] = "Partial"

    return impact_data





def transform_impact_score(data):

    impact_data = data.copy()

    impact_data["impact_score"] = (
        100 * stats.norm.cdf(
            impact_data["impact_z_score"]
        )
    )

    impact_data["batting_impact_score"] = (
        100 * stats.norm.cdf(
            impact_data["batting_z_score"]
        )
    )

    impact_data["bowling_impact_score"] = (
        100 * stats.norm.cdf(
            impact_data["bowling_z_score"]
        )
    )

    return impact_data


def get_player_category(player_name, period="alltime"):

    if period == "alltime":
        data = alltime_categories

    elif period == "recent":
        data = recent_categories

    else:
        raise ValueError("Invalid evaluation period")

    if player_name not in data.index:
        return None

    return data.loc[player_name, "role"]



def get_player_impact(player_name):

    result = {}

    for period, data in [
        ("alltime", alltime_impact),
        ("recent", recent_impact)
    ]:

        if player_name not in data.index:
            result[period] = None

        else:
            result[period] = data.loc[player_name].to_dict()

    return result


def get_impact_leaderboard(
    period="alltime",
    role=None,
    limit=None
):

    if period == "alltime":
        data = alltime_impact

    elif period == "recent":
        data = recent_impact

    else:
        raise ValueError("Invalid evaluation period")

    leaderboard = data[
        data["score_status"] == "Full"
    ].copy()

    if role is not None:
        leaderboard = leaderboard[
            leaderboard["role"] == role
        ]

    leaderboard = leaderboard.sort_values(
        "impact_score",
        ascending=False
    )

    leaderboard["rank"] = range(
        1, len(leaderboard) + 1
    )

    if limit is not None:
        leaderboard = leaderboard.head(limit)

    return leaderboard



def get_disciplinary_leaderboard(
    discipline="batting",
    period="alltime",
    limit=None
):

    if period == "alltime":
        data = alltime_impact

    elif period == "recent":
        data = recent_impact

    else:
        raise ValueError("Invalid evaluation period")

    if discipline not in ["batting", "bowling"]:
        raise ValueError("Invalid discipline")

    score_column = f"{discipline}_impact_score"

    leaderboard = data[
        data[score_column].notna()
    ].copy()

    leaderboard = leaderboard.sort_values(
        score_column,
        ascending=False
    )

    leaderboard["rank"] = range(
        1, len(leaderboard) + 1
    )

    if limit is not None:
        leaderboard = leaderboard.head(limit)

    return leaderboard



at_bat_thres = 250
at_bowl_thres = 100

rt_bat_thres = 100
rt_bowl_thres = 60


alltime_batting = aggregate_batting_stats(deliveries)
recent_batting = aggregate_batting_stats(recent_deliveries)
alltime_bowling = aggregate_bowling_stats(deliveries)
recent_bowling = aggregate_bowling_stats(recent_deliveries)



eligible_batters = alltime_batting[alltime_batting["balls_faced"]>=at_bat_thres]
eligible_bowlers = alltime_bowling[alltime_bowling["balls_bowled"]>=at_bowl_thres]
recent_eligible_batters = recent_batting[recent_batting["balls_faced"]>=rt_bat_thres]
recent_eligible_bowlers = recent_bowling[recent_bowling["balls_bowled"]>=rt_bowl_thres]



alltime_batting_benchmarks = calculate_batting_benchmarks(eligible_batters)
recent_batting_benchmarks = calculate_batting_benchmarks(recent_eligible_batters)
alltime_bowling_benchmarks = calculate_bowling_benchmarks(eligible_bowlers)
recent_bowling_benchmarks = calculate_bowling_benchmarks(recent_eligible_bowlers)



normalized_alltime_batting = normalize_batting_stats(eligible_batters)
normalized_recent_batting = normalize_batting_stats(recent_eligible_batters)
normalized_alltime_bowling = normalize_bowling_stats(eligible_bowlers)
normalized_recent_bowling = normalize_bowling_stats(recent_eligible_bowlers)


adjusted_alltime_batting = shrink_batting_stats(eligible_batters,alltime_batting_benchmarks)
adjusted_recent_batting = shrink_batting_stats(recent_eligible_batters,recent_batting_benchmarks)
adjusted_alltime_bowling = shrink_bowling_stats(eligible_bowlers,alltime_bowling_benchmarks)
adjusted_recent_bowling = shrink_bowling_stats(recent_eligible_bowlers,recent_bowling_benchmarks)



normalized_adjusted_alltime_batting = normalize_batting_stats(adjusted_alltime_batting, adjusted=True)
normalized_adjusted_recent_batting = normalize_batting_stats(adjusted_recent_batting, adjusted=True)
normalized_adjusted_alltime_bowling = normalize_bowling_stats(adjusted_alltime_bowling, adjusted=True)
normalized_adjusted_recent_bowling = normalize_bowling_stats(adjusted_recent_bowling, adjusted=True)



scored_alltime_batting = calculate_batting_score(normalized_adjusted_alltime_batting)
scored_recent_batting = calculate_batting_score(normalized_adjusted_recent_batting)
scored_alltime_bowling = calculate_bowling_score(normalized_adjusted_alltime_bowling)
scored_recent_bowling = calculate_bowling_score(normalized_adjusted_recent_bowling)

scored_alltime_batting["batting_z_score"] = standardize_score(scored_alltime_batting["batting_score"])
scored_recent_batting["batting_z_score"] = standardize_score(scored_recent_batting["batting_score"])
scored_alltime_bowling["bowling_z_score"] = standardize_score(scored_alltime_bowling["bowling_score"])
scored_recent_bowling["bowling_z_score"] = standardize_score(scored_recent_bowling["bowling_score"])


alltime_player_scores = combine_player_scores(scored_alltime_batting,scored_alltime_bowling)

recent_player_scores = combine_player_scores(scored_recent_batting,scored_recent_bowling)



alltime_categories = build_player_categories(
    deliveries,
    alltime_batting,
    alltime_bowling
)

recent_categories = build_player_categories(
    recent_deliveries,
    recent_batting,
    recent_bowling
)



alltime_combined = merge_categories_and_scores(
    alltime_categories,
    alltime_player_scores
)

recent_combined = merge_categories_and_scores(
    recent_categories,
    recent_player_scores
)

alltime_rho = calculate_allrounder_correlation(
    alltime_combined
)

recent_rho = calculate_allrounder_correlation(
    recent_combined
)




alltime_impact = calculate_combined_impact(
    alltime_combined, alltime_rho
)

recent_impact = calculate_combined_impact(
    recent_combined, recent_rho
)

alltime_impact = transform_impact_score(alltime_impact)

recent_impact = transform_impact_score(recent_impact)




if __name__ == "__main__":

    print("\nALL-TIME BATTING LEADERBOARD")

    print(
        get_disciplinary_leaderboard(
            "batting", "alltime", limit=10
        )[["rank", "role", "batting_impact_score"]]
    )

    print("\nALL-TIME BOWLING LEADERBOARD")

    print(
        get_disciplinary_leaderboard(
            "bowling", "alltime", limit=10
        )[["rank", "role", "bowling_impact_score"]]
    )

    print("\nLEADERBOARD POPULATIONS")

    for period in ["alltime", "recent"]:

        print(period)

        print("Overall:", len(
            get_impact_leaderboard(period)
        ))

        print("Batting:", len(
            get_disciplinary_leaderboard("batting", period)
        ))

        print("Bowling:", len(
            get_disciplinary_leaderboard("bowling", period)
        ))