"""
AIO Project - Step 2a: Download game results and compute season records
========================================================================
You do NOT need to run this. Its output, AIO_team_records.csv, is already provided.
It is included so the win-percentage data can be reproduced from scratch.

Source: sportsdataverse (open-source ESPN game data)
    Football:   FBS/FCS game results, seasons 2004-2024
    Basketball: men's Division I game results, seasons 2005-2025

Output: AIO_team_records.csv  (one row per ESPN team, sport, and season)

Install (only if you want to rerun it):
    /usr/local/bin/python3 -m pip install sportsdataverse pandas
"""

import os

import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
FOOTBALL_SEASONS = range(2004, 2025)    # 2004 season = FY2005 ... 2024 season = FY2025
BASKETBALL_SEASONS = range(2005, 2026)  # 2005 season (2004-05) = FY2005 ... 2025 = FY2025


def stack_home_away(games, cols):
    """Turn one row per game into one row per team per game."""
    # The source lists some games twice (mostly 2004, 2012, and postponed 2020 games).
    # Same season + same home team + same away team + same score = the same game.
    key = [cols["season"], cols["h_id"], cols["a_id"], cols["h_pts"], cols["a_pts"]]
    n_before = len(games)
    games = games.drop_duplicates(subset=key)
    print(f"  Removed {n_before - len(games)} duplicate games")
    home = games[[cols["season"], cols["h_id"], cols["h_name"], cols["h_pts"], cols["a_pts"]]].copy()
    home.columns = ["season", "espn_id", "espn_name", "pts_for", "pts_against"]
    away = games[[cols["season"], cols["a_id"], cols["a_name"], cols["a_pts"], cols["h_pts"]]].copy()
    away.columns = home.columns
    if "h_div" in cols:
        home["division"] = games[cols["h_div"]].values
        away["division"] = games[cols["a_div"]].values
    return pd.concat([home, away], ignore_index=True)


def summarize(team_games, sport):
    team_games = team_games.dropna(subset=["pts_for", "pts_against"])
    team_games["win"] = (team_games["pts_for"] > team_games["pts_against"]).astype(int)
    agg = {"wins": ("win", "sum"), "games": ("win", "size"), "espn_name": ("espn_name", "last")}
    if "division" in team_games.columns:
        agg["division"] = ("division", lambda s: s.mode().iloc[0] if s.notna().any() else None)
    rec = team_games.groupby(["espn_id", "season"]).agg(**agg).reset_index()
    rec["losses"] = rec["games"] - rec["wins"]
    rec["win_pct"] = rec["wins"] / rec["games"]
    rec["sport"] = sport
    return rec


def football_records():
    import sportsdataverse.cfb as cfb
    games = pd.concat(
        [cfb.load_cfb_schedule(seasons=[y], return_as_pandas=True) for y in FOOTBALL_SEASONS],
        ignore_index=True,
    )
    games = games[games["season_type"].isin(["regular", "postseason"]) & (games["completed"] == True)]
    cols = dict(season="season", h_id="home_id", h_name="home_team", h_pts="home_points",
                a_id="away_id", a_name="away_team", a_pts="away_points",
                h_div="home_division", a_div="away_division")
    rec = summarize(stack_home_away(games, cols), "football")
    rec["fy"] = rec["season"] + 1          # 2024 football season falls in FY2025
    return rec


def basketball_records():
    import sportsdataverse.mbb as mbb
    frames = []
    for y in BASKETBALL_SEASONS:
        g = mbb.load_mbb_schedule(seasons=[y], return_as_pandas=True)
        g["season"] = y
        frames.append(g)
    games = pd.concat(frames, ignore_index=True)
    games = games[games["season_type"].isin([2, 3]) & (games["status_type_completed"] == True)]
    cols = dict(season="season", h_id="home_id", h_name="home_location", h_pts="home_score",
                a_id="away_id", a_name="away_location", a_pts="away_score")
    rec = summarize(stack_home_away(games, cols), "basketball")
    rec["fy"] = rec["season"]              # 2024-25 basketball season falls in FY2025
    return rec


def main():
    rec = pd.concat([football_records(), basketball_records()], ignore_index=True)
    rec = rec[["sport", "espn_id", "espn_name", "season", "fy", "division",
               "wins", "losses", "games", "win_pct"]]
    rec.to_csv(os.path.join(HERE, "AIO_team_records.csv"), index=False)
    print(f"Saved AIO_team_records.csv: {len(rec):,} team-seasons")


if __name__ == "__main__":
    main()
