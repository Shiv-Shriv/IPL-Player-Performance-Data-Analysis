import streamlit as st
import pandas as pd

from processing.player_search import contains_player_substring

from core.impact_score import (
    get_player_impact,
    get_impact_leaderboard,
    get_disciplinary_leaderboard,
    at_bat_thres,
    at_bowl_thres,
    rt_bat_thres,
    rt_bowl_thres
)

st.set_page_config(
    page_title="Player Impact Score",
    layout="wide"
)

st.title("Player Impact Score")

st.caption(
    "A statistically grounded assessment of historical "
    "IPL player performance across batting and bowling."
)


profile_tab, leaderboard_tab = st.tabs([
    "Player Impact Analysis",
    "Impact Leaderboards"
])


def display_disciplinary_score(label, score):

    if pd.isna(score):
        st.metric(label, "N/A")
        st.caption("Insufficient participation")

    else:
        st.metric(label, f"{score:.2f}")
        st.progress(float(score / 100))



def display_impact(data, period):

    st.subheader(period)

    if data is None:
        st.info("No player data available for this period.")
        return

    st.write("**Playing Role:**", data["role"])
    if data["provisional_role"]:
        st.caption(
            "Provisional role classification — "
            "fewer than 10 observed matches."
        )

    score = data["impact_score"]

    if pd.isna(score):
        st.metric("Impact Score", "N/A")
        st.caption("Insufficient data to calculate impact.")

    else:
        st.metric("Impact Score", f"{score:.2f} / 100")
        st.progress(float(score / 100))

    status = data["score_status"]

    if status == "Partial":
        st.caption(
            "⚠️ Partial score — based on one eligible discipline."
        )

    st.divider()

    st.markdown("#### Disciplinary Breakdown")

    bat_col, bowl_col = st.columns(2)

    with bat_col:
        display_disciplinary_score(
            "Batting Impact",
            data["batting_impact_score"]
        )

    with bowl_col:
        display_disciplinary_score(
            "Bowling Impact",
            data["bowling_impact_score"]
        )
    with st.expander("Participation and eligibility"):

        st.write("Score status:", status) 

        st.write("Observed matches:", int(data["total_matches"]))

        st.write("Balls faced:", int(data["balls_faced"]))

        st.write("Balls bowled:", int(data["balls_bowled"]))

        if period == "All-Time":
            min_bf, min_bb = at_bat_thres, at_bowl_thres
        else:
            min_bf, min_bb = rt_bat_thres, rt_bowl_thres

        st.caption(
            f"Minimum batting eligibility: {min_bf} balls faced"
        )

        st.caption(
            f"Minimum bowling eligibility: {min_bb} balls bowled"
        )


with profile_tab:

    query = st.text_input(
        "Search for a player",
        placeholder="Enter player name"
    )

    if query.strip():

        suggestions = contains_player_substring(query.strip())

        if suggestions:

            selected_player = st.selectbox(
                "Select player",
                sorted(suggestions)
            )

            player_impact = get_player_impact(selected_player)

            st.divider()

            st.header(selected_player)

            alltime_col, recent_col = st.columns(2, gap="medium")

            with alltime_col:
                with st.container(border=True):
                    display_impact(
                        player_impact["alltime"], "All-Time"
                    )

            with recent_col:
                with st.container(border=True):
                    display_impact(
                        player_impact["recent"], "Recent"
                    )

                st.caption(
                    "Impact Scores are relative historical performance "
                    "indices, not exact percentiles or predictions. "
                    "All-time and recent scores use independent "
                    "reference populations."
            )
        else:
            st.warning("No matching players found.")




with leaderboard_tab:

    st.header("Impact Leaderboards")

    period_col, type_col, role_col, limit_col = st.columns(
        [1, 1, 1.3, 0.8]
    )

    with period_col:
        period = st.selectbox(
            "Evaluation Period",
            ["All-Time", "Recent"]
        )

    with type_col:
        leaderboard_type = st.selectbox(
            "Leaderboard Type",
            ["Overall", "Batting", "Bowling"]
        )

    with limit_col:
        limit = st.selectbox(
            "Number of Players",
            [10, 25, 50, 100, "All"]
        )

    period_key = "alltime" if period == "All-Time" else "recent"

    limit_value = None if limit == "All" else limit

    if leaderboard_type == "Overall":
        with role_col:
            role = st.selectbox(
                "Filter by Playing Role",
                [
                    "All Roles",
                    "Batter",
                    "Bowler",
                    "Batting All-Rounder",
                    "Bowling All-Rounder"
                ]
            )

        role_value = None if role == "All Roles" else role

        leaderboard = get_impact_leaderboard(
            period=period_key,
            role=role_value,
            limit=limit_value
        )

        score_column = "impact_score"

    else:

        discipline = leaderboard_type.lower()

        leaderboard = get_disciplinary_leaderboard(
            discipline=discipline,
            period=period_key,
            limit=limit_value
        )

        score_column = f"{discipline}_impact_score"

    display_data = leaderboard[
        ["rank", "role", score_column]
    ].copy()

    display_data.index.name = "player"

    display_data = display_data.reset_index()

    display_data = display_data[
        ["rank", "player", "role", score_column]
    ]

    display_data = display_data.rename(columns={
        "rank": "Rank",
        "player": "Player",
        "role": "Playing Role",
        score_column: "Impact Score"
    })

    if leaderboard_type == "Overall":
        st.caption(
            "Only players with a full overall Impact Score "
            "are included in these rankings."
        )

    else:
        st.caption(
            f"Includes all players eligible for {discipline} "
            "impact, regardless of playing role."
        )



    if display_data.empty:

        st.info("No eligible players found for this selection.")

    else:

        st.dataframe(
            display_data,
            hide_index=True,
            width="stretch",
            height=min(38 + len(display_data) * 38, 800),
            row_height=38,
            column_config={
                "Rank": st.column_config.NumberColumn(
                    "Rank",
                    width=55,
                    format="%d"
                ),
                "Player": st.column_config.TextColumn(
                    "Player"
                ),
                "Playing Role": st.column_config.TextColumn(
                    "Playing Role"
                ),
                "Impact Score": st.column_config.NumberColumn(
                    "Impact Score",
                    width=120,
                    format="%.2f"
                )
            }
        )

        st.caption(f"Displaying {len(display_data)} players.")