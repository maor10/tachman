import requests, pandas as pd, matplotlib.pyplot as plt
from dateutil import parser
from datetime import datetime, timedelta, timezone
import json


def fetch_clob(token_id, start_ts, end_ts, fidelity=1):
    url = "https://clob.polymarket.com/prices-history"
    r = requests.get(url, params={
        "market": token_id,
        "startTs": int(start_ts),
        "endTs": int(end_ts),
        "fidelity": fidelity
    })
    r.raise_for_status()

    history = pd.DataFrame(r.json().get("history", []))
    history["time"] = pd.to_datetime(history["t"], unit="s", utc=True)
    history["price_%"] = history["p"]
    return history[["time","price_%"]].set_index("time")


def fetch_game(slug):
    market = requests.get(f"https://gamma-api.polymarket.com/markets/slug/{slug}").json()
    token_ids = json.loads(market["clobTokenIds"])
    outcomes = json.loads(market.get("outcomes"))
    # We only need one- since the other just completes it
    token_id = token_ids[0]
    outcome = outcomes[0]
    # print(slug, outcome)

    kickoff_utc = parser.parse(market['events'][0]['startTime'])
    end_utc = kickoff_utc + timedelta(hours=1, minutes=0)
    start_ts = (kickoff_utc - timedelta(minutes=30)).timestamp()
    end_ts = end_utc.timestamp()
    history = fetch_clob(token_id, start_ts, end_ts, 1)

    return history.rename(columns={"price_%": outcome})


