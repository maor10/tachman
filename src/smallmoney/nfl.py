from dataclasses import dataclass
from pathlib import Path

import duckdb
import nflreadpy as nfl
import pandas as pd
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo

PBP_DIRECTORY = Path('/tmp/nfl')

def load_pbp(season):
    path = PBP_DIRECTORY / str(season)
    if path.exists():
        return pd.read_pickle(path)

    pbp = nfl.load_pbp(season).to_pandas()
    pbp.to_pickle(path)
    return pbp


def points(r):
    if r.get("touchdown", 0) == 1: return 6
    if r.get("field_goal_result") == "made": return 3
    if r.get("extra_point_result") == "good": return 1
    if r.get("two_point_conv_result") == "success": return 2
    if r.get("safety", 0) == 1: return 2
    raise Exception("OH no")

def load_plays(home_team, away_team, season=2025):
    sched = nfl.load_schedules(season).to_pandas()
    game = sched[
        (sched["season"] == season)
        & (sched["away_team"] == away_team)
        & (sched["home_team"] == home_team)
        ].iloc[0]

    pbp = load_pbp(season)
    pbp_game = pbp[pbp["game_id"] == game["game_id"]].copy()

    keep_cols = [
                 "time_of_day","posteam","defteam","desc",
             "touchdown","field_goal_result","extra_point_result",
             "two_point_conv_result","safety"
         ]
    pbp_game = pbp_game[[c for c in keep_cols if c in pbp_game.columns]]
    pbp_game["utc_time"] = pd.to_datetime(pbp_game["time_of_day"], errors="raise", format='mixed', utc=True)
    return pbp_game


def write_table(con: duckdb.DuckDBPyConnection, name: str, df: pd.DataFrame):
    con.execute(f"DROP TABLE IF EXISTS {name}")
    con.register("_df", df)
    con.execute(f"CREATE TABLE {name} AS SELECT * FROM _df")
    con.unregister("_df")


def to_utc_naive(s):
    s = pd.to_datetime(s, errors="raise", format='mixed', utc=True)
    # now it's tz-aware UTC; drop tz to make it naive (still UTC clock time)
    return s.dt.tz_convert("UTC").dt.tz_localize(None)

def main():
    season = 2025
    schedules = nfl.load_schedules(season).to_pandas().copy()

    for c in ["game_datetime", "gamedate",  "start_time", "kickoff", "game_time", "game_time_eastern"]:
        if c in schedules.columns:
            schedules[c] = pd.to_datetime(schedules[c], errors="coerce", utc=True)

    pbp = load_pbp(season).copy()

    for c in ["time_of_day", "game_date", "game_start_time"]:
        if c in pbp.columns:
            pbp[c] = to_utc_naive(pbp[c])

    con = duckdb.connect("/Users/maorkern/Documents/dev/main.db")
    write_table(con, "schedules", schedules)
    write_table(con, "pbp", pbp)
    con.close()


if __name__ == "__main__":
    main()


