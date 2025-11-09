import pandas as pd

from smallmoney.nfl import load_plays
from smallmoney.polymarket_history import fetch_game

ALL_GAMES_2025 = [
    # Week 1
    [
        ("PHI","DAL","2025-09-04"),
        ("LAC","KC","2025-09-05"),
        ("ARI","NO","2025-09-07"),
        ("CAR","JAX","2025-09-07"),
        ("CIN","CLE","2025-09-07"),
        ("HOU","LAR","2025-09-07"),
        ("DET","GB","2025-09-07"),
        ("MIA","IND","2025-09-07"),
        ("PIT","NYJ","2025-09-07"),
        ("TB","ATL","2025-09-07"),
        ("SF","SEA","2025-09-07"),
        ("TEN","DEN","2025-09-07"),
        ("BAL","BUF","2025-09-07"),
        ("MIN","CHI","2025-09-08"),
    ],
    # Week 2
    [
        ("WAS","GB","2025-09-11"),
        ("LAR","TEN","2025-09-14"),
        ("NYG","DAL","2025-09-14"),
        ("SF","NO","2025-09-14"),
        ("BUF","NYJ","2025-09-14"),
        ("NE","MIA","2025-09-14"),
        ("SEA","PIT","2025-09-14"),
        ("CHI","DET","2025-09-14"),
        ("JAX","CIN","2025-09-14"),
        ("CLE","BAL","2025-09-14"),
        ("CAR","ARI","2025-09-14"),
        ("DEN","IND","2025-09-14"),
        ("PHI","KC","2025-09-14"),
        ("ATL","MIN","2025-09-14"),
        ("TB","HOU","2025-09-15"),
        ("LAC","LV","2025-09-15"),
    ],
    # Week 3
    [
        ("MIA","BUF","2025-09-18"),
        ("IND","TEN","2025-09-21"),
        ("CIN","MIN","2025-09-21"),
        ("PIT","NE","2025-09-21"),
        ("LAR","PHI","2025-09-21"),
        ("NYJ","TB","2025-09-21"),
        ("LV","WAS","2025-09-21"),
        ("ATL","CAR","2025-09-21"),
        ("HOU","JAX","2025-09-21"),
        ("GB","CLE","2025-09-21"),
        ("NO","SEA","2025-09-21"),
        ("DEN","LAC","2025-09-21"),
        ("ARI","SF","2025-09-21"),
        ("DAL","CHI","2025-09-21"),
        ("KC","NYG","2025-09-21"),
        ("DET","BAL","2025-09-22"),
    ],
    # Week 4
    [
        ("ARI","SEA","2025-09-25"),
        ("PIT","MIN","2025-09-28"),
        ("ATL","WAS","2025-09-28"),
        ("BUF","NO","2025-09-28"),
        ("DET","CLE","2025-09-28"),
        ("NE","CAR","2025-09-28"),
        ("NYG","LAC","2025-09-28"),
        ("TB","PHI","2025-09-28"),
        ("HOU","TEN","2025-09-28"),
        ("LAR","IND","2025-09-28"),
        ("SF","JAX","2025-09-28"),
        ("KC","BAL","2025-09-28"),
        ("LV","CHI","2025-09-28"),
        ("DAL","GB","2025-09-28"),
        ("MIA","NYJ","2025-09-29"),
        ("DEN","CIN","2025-09-29"),
    ],
    # Week 5
    [
        ("LAR","SF","2025-10-02"),
        ("CLE","MIN","2025-10-05"),
        ("IND","LV","2025-10-05"),
        ("NO","NYG","2025-10-05"),
        ("NYJ","DAL","2025-10-05"),
        ("PHI","DEN","2025-10-05"),
        ("CAR","MIA","2025-10-05"),
        ("BAL","HOU","2025-10-05"),
        ("ARI","TEN","2025-10-05"),
        ("SEA","TB","2025-10-05"),
        ("CIN","DET","2025-10-05"),
        ("LAC","WAS","2025-10-05"),
        ("BUF","NE","2025-10-05"),
        ("JAX","KC","2025-10-06"),
    ],
    # Week 6
    [
        ("NYG","PHI","2025-10-09"),
        ("NYJ","DEN","2025-10-12"),
        ("IND","ARI","2025-10-12"),
        ("MIA","LAC","2025-10-12"),
        ("NO","NE","2025-10-12"),
        ("PIT","CLE","2025-10-12"),
        ("CAR","DAL","2025-10-12"),
        ("JAX","SEA","2025-10-12"),
        ("BAL","LAR","2025-10-12"),
        ("LV","TEN","2025-10-12"),
        ("GB","CIN","2025-10-12"),
        ("TB","SF","2025-10-12"),
        ("KC","DET","2025-10-12"),
        ("ATL","BUF","2025-10-13"),
        ("WAS","CHI","2025-10-13"),
    ],
    # Week 7
    [
        ("CIN","PIT","2025-10-16"),
        ("JAX","LA","2025-10-19"),
        ("MIN","PHI","2025-10-19"),
        ("KC","LV","2025-10-19"),
        ("CLE","MIA","2025-10-19"),
        ("NYJ","CAR","2025-10-19"),
        ("TEN","NE","2025-10-19"),
        ("CHI","NO","2025-10-19"),
        ("LAC","IND","2025-10-19"),
        ("DEN","NYG","2025-10-19"),
        ("DAL","WAS","2025-10-19"),
        ("ARI","GB","2025-10-19"),
        ("SF","ATL","2025-10-19"),
        ("DET","TB","2025-10-20"),
        ("SEA","HOU","2025-10-20"),
    ],
    # Week 8
    [
        ("LAC","MIN","2025-10-23"),
        ("PHI","NYG","2025-10-26"),
        ("ATL","MIA","2025-10-26"),
        ("NE","CLE","2025-10-26"),
        ("CIN","NYJ","2025-10-26"),
        ("CAR","BUF","2025-10-26"),
        ("HOU","SF","2025-10-26"),
        ("BAL","CHI","2025-10-26"),
        ("NO","TB","2025-10-26"),
        ("DEN","DAL","2025-10-26"),
        ("IND","TEN","2025-10-26"),
        ("PIT","GB","2025-10-26"),
        ("KC","WAS","2025-10-27"),
    ],
    # Week 9
    [
        ("BAL","MIA","2025-10-30"),
        ("CHI","CIN","2025-11-02"),
        ("MIN","DET","2025-11-02"),
        ("CAR","GB","2025-11-02"),
        ("SF","NYG","2025-11-02"),
        ("IND","PIT","2025-11-02"),
        ("DEN","HOU","2025-11-02"),
        ("TEN","LAC","2025-11-02"),
        ("ATL","NE","2025-11-02"),
        ("JAX","LV","2025-11-02"),
        ("NO","LA","2025-11-02"),
        ("KC","BUF","2025-11-02"),
        ("SEA","WAS","2025-11-02"),
        ("ARI","DAL","2025-11-03"),
    ],
]


TEAM_NICK_TO_ABBR = {
    "Cardinals": "ARI",
    "Falcons": "ATL",
    "Ravens": "BAL",
    "Bills": "BUF",
    "Panthers": "CAR",
    "Bears": "CHI",
    "Bengals": "CIN",
    "Browns": "CLE",
    "Cowboys": "DAL",
    "Broncos": "DEN",
    "Lions": "DET",
    "Packers": "GB",
    "Texans": "HOU",
    "Colts": "IND",
    "Jaguars": "JAX",
    "Chiefs": "KC",
    "Rams": "LA",      # Los Angeles Rams
    "Chargers": "LAC", # Los Angeles Chargers
    "Raiders": "LV",
    "Dolphins": "MIA",
    "Vikings": "MIN",
    "Patriots": "NE",
    "Saints": "NO",
    "Giants": "NYG",
    "Jets": "NYJ",
    "Eagles": "PHI",
    "Steelers": "PIT",
    "Seahawks": "SEA",
    "49ers": "SF",
    "Buccaneers": "TB",
    "Titans": "TEN",
    "Commanders": "WAS"
}

def price_at_or_after(series, t):
    # Find the first available price at or after timestamp t
    idx = series.index[series.index >= t]
    if len(idx) == 0:
        return None
    return float(series.loc[idx[0]])

def correlate_games():
    hits = 0
    total = 0

    for GAMES in ALL_GAMES_2025:
        for (home, away, date) in GAMES:
            try:
                prices = fetch_game(slug=f'nfl-{home.lower()}-{away.lower()}-{date}')
            except Exception:
                # print("switching")
                home, away = away, home
                try:
                    prices = fetch_game(slug=f'nfl-{home.lower()}-{away.lower()}-{date}')
                except:
                    continue

            price_series = prices.iloc[:, 0]
            try:
                try:
                    plays = load_plays(home, away)
                except:
                    plays = load_plays(away, home)
            except:
                continue

            play = plays.iloc[0]
            postteam = play['posteam']
            # print(postteam)

            tds = plays[plays["touchdown"] == 1].sort_values("utc_time")
            if tds.empty:
                # print(f"{home}-{away} {date}: NO (no touchdowns)")
                continue

            first_score_time = tds.iloc[0]["utc_time"]
            times = [first_score_time + pd.Timedelta(minutes=i) for i in range(4)]
            prices_seq = [price_at_or_after(price_series, t) for t in times]

            p1, p2, p3, p4 = prices_seq
            if p1 is None or p2 is None:
                # print("SKIPPING")
                continue


            outcome_team = TEAM_NICK_TO_ABBR[prices.columns[0]]
            # print(prices.columns[0], p1, p2, "SCORING=",postteam, "OUTCOME=",outcome_team)
            if p2 == p1:
                continue

            if postteam == outcome_team:
                # if p2 > p1:
                #     print("hit")
                hits += 1 if (p2 > p1) else 0
            else:
                # if p2 < p1:
                #     print("hit")
                hits += 1 if (p2 < p1) else 0

            total += 1

        print(hits / total)

