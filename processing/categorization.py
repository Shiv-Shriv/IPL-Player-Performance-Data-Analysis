import pandas as pd
import numpy as np



def calc_player_obs_matches(data):

    batting_matches = data[["batsman", "matchId"]].rename(columns={"batsman":"player"})
    bowling_matches = data[["bowler", "matchId"]].rename(columns={"bowler": "player"})
    nonstriker_matches = data[["non_striker", "matchId"]].rename(columns = {"non_striker": "player"})

    total_matches = pd.concat([
        batting_matches, bowling_matches, nonstriker_matches
    ])

    total_matches = total_matches.drop_duplicates()

    return total_matches.groupby("player")["matchId"].nunique()



def calculate_role_workloads(batting_data, bowling_data, player_matches):

    role_data = pd.DataFrame({
        "balls_faced": batting_data["balls_faced"],
        "balls_bowled": bowling_data["balls_bowled"],
        "batting_matches": batting_data["innings_played"],
        "bowling_matches": bowling_data["matches_played"],
        "total_matches": player_matches
    }).fillna(0)

    total_matches = role_data["total_matches"].replace(0, np.nan)

    role_data["bf_per_match"] = (
        role_data["balls_faced"]/total_matches
    )

    role_data["bb_per_match"] = (
        role_data["balls_bowled"]/total_matches
    )

    role_data["batting_appearance_percent"] = (
        role_data["batting_matches"]/total_matches
    ) * 100

    role_data["bowling_appearance_percent"] = (
        role_data["bowling_matches"]/total_matches
    ) * 100

    return role_data




def classify_player_role(data, min_bf=5, min_bb=5, min_bat_app=50, min_bowl_app=50):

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

    classified_data["provisional_role"] = (
    classified_data["total_matches"] < 10)

    return classified_data



def classify_allrounder_subtype(data):
    allr_data = data.copy()
    batters = allr_data[allr_data["role"]=="Batter"]
    bowlers = allr_data[allr_data["role"] == "Bowler"]

    median_bf = batters["bf_per_match"].median()
    median_bb = bowlers["bb_per_match"].median()

    allr_data["relative_batting_workload"] = np.nan
    allr_data["relative_bowling_workload"] = np.nan

    if pd.isna(median_bf) or pd.isna(median_bb) or median_bf <= 0 or median_bb <= 0:
        return allr_data

    mask = allr_data["role"] == "All-Rounder"

    allr_data["relative_batting_workload"] = (
        allr_data["bf_per_match"]/median_bf
    )

    allr_data["relative_bowling_workload"] = (
        allr_data["bb_per_match"]/median_bb
    )

    allr_data.loc[mask & (allr_data["relative_batting_workload"]>=allr_data["relative_bowling_workload"]), "role"] = "Batting All-Rounder"
    
    allr_data.loc[mask & (allr_data["relative_bowling_workload"]>allr_data["relative_batting_workload"]), "role"] = "Bowling All-Rounder"

    return allr_data



def build_player_categories(data, batting_data, bowling_data):

    player_matches = calc_player_obs_matches(data)

    role_data = calculate_role_workloads(
        batting_data, bowling_data, player_matches
    )

    classified_data = classify_player_role(role_data)

    final_categories = classify_allrounder_subtype(classified_data)

    return final_categories