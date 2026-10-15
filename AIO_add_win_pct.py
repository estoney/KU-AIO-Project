"""
AIO Project - Step 2b: Add football and basketball win percentages
==================================================================
Input  (same folder as this script):
    AIO_knight_newhouse_clean.csv   <- from AIO_clean_knight_newhouse.py
    AIO_team_records.csv            <- season records for every team (provided)
    AIO_team_crosswalk.csv          <- links each school's IPEDS ID to its ESPN team

Output:
    AIO_panel.csv                   <- clean finances + win percentages, one row per school-year
    AIO_win_pct_log.txt             <- coverage summary

Fiscal-year alignment (Knight-Newhouse years are fiscal years ending June 30):
    Football:   FY2025 = 2024 football season   (fall of the fiscal year)
    Basketball: FY2025 = 2024-25 season          (winter/spring of the fiscal year)

Football win percentage is only filled in for FBS seasons. The football source
only includes FCS games that involve an FBS team before 2021, so FCS records
would be incomplete.

Install (in the terminal):
    /usr/local/bin/python3 -m pip install pandas
"""

import os

import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
# Flag unusually short seasons (mostly COVID-shortened 2020-21 seasons)
MIN_FB_GAMES = 8      # a normal FBS season is 12-15 games
MIN_BB_GAMES = 15     # a normal basketball season is about 30 games

log_lines = []


def log(msg=""):
    print(msg)
    log_lines.append(msg)


def load(name):
    path = os.path.join(HERE, name)
    if not os.path.exists(path):
        raise FileNotFoundError(f"Couldn't find {name} in {HERE}")
    return pd.read_csv(path)


def sport_table(records, sport, prefix):
    t = records[records["sport"] == sport].copy()
    if sport == "football":
        t = t[t["division"] == "fbs"]
    t = t[["espn_id", "fy", "wins", "losses", "games", "win_pct"]]
    return t.rename(columns={c: f"{prefix}_{c}" for c in ["wins", "losses", "games", "win_pct"]})


def main():
    panel = load("AIO_knight_newhouse_clean.csv")
    records = load("AIO_team_records.csv")
    crosswalk = load("AIO_team_crosswalk.csv")[["unitid", "espn_id"]]

    panel = panel.merge(crosswalk, on="unitid", how="left")
    panel = panel.merge(sport_table(records, "football", "fb"), on=["espn_id", "fy"], how="left")
    panel = panel.merge(sport_table(records, "basketball", "bb"), on=["espn_id", "fy"], how="left")

    panel["flag_short_fb_season"] = (panel["fb_games"] < MIN_FB_GAMES).astype(int)
    panel["flag_short_bb_season"] = (panel["bb_games"] < MIN_BB_GAMES).astype(int)

    panel.to_csv(os.path.join(HERE, "AIO_panel.csv"), index=False)

    # --- Coverage report
    fbs = panel["subdivision"] == "Football Bowl Subdivision"
    log(f"Panel: {len(panel):,} school-years, {panel['unitid'].nunique()} schools")
    log(f"\nFootball win % filled: {panel['fb_win_pct'].notna().sum():,} rows "
        f"({panel.loc[fbs, 'fb_win_pct'].notna().mean():.1%} of FBS school-years)")
    log(f"Basketball win % filled: {panel['bb_win_pct'].notna().sum():,} rows "
        f"({panel['bb_win_pct'].notna().mean():.1%} of all school-years)")

    missing_fb = panel[fbs & panel["fb_win_pct"].isna()]
    if len(missing_fb):
        log("\nFBS school-years without an FBS football record:")
        log(missing_fb[["school", "fy"]].to_string(index=False))
        log("  (Expected: seasons with no football - UAB 2015-16, the 2020 season for UConn,\n"
            "   New Mexico State, and Old Dominion - and first FBS-transition years where the\n"
            "   game data still lists the school as FCS.)")

    log("\nShort seasons, flagged not removed:")
    log(f"  Football (< {MIN_FB_GAMES} games):   {panel['flag_short_fb_season'].sum()} rows")
    log(f"  Basketball (< {MIN_BB_GAMES} games): {panel['flag_short_bb_season'].sum()} rows")

    log("\nAverage win % by conference tier (FBS football / all basketball):")
    log(panel.groupby("conf_tier")[["fb_win_pct", "bb_win_pct"]].mean().round(3).to_string())

    with open(os.path.join(HERE, "AIO_win_pct_log.txt"), "w") as f:
        f.write("\n".join(log_lines))
    print("\nSaved: AIO_panel.csv, AIO_win_pct_log.txt")


if __name__ == "__main__":
    main()
