import sys, time, requests, pandas as pd, duckdb
import datetime as dt
API = "https://data-api.polymarket.com/trades"


def trades(offset, limit):
    response = requests.get("https://data-api.polymarket.com/trades",
                 params={'market': '0xa2feccb3b04ee9c6eb24a909471c527f7ab5773b010676a1a41b214d64e6be04',
                         'limit': limit,
                         'offset': offset}).json()
    print("Trades:", len(response))
    if len(response) == 0:
        return

    minimum_date = dt.datetime.fromtimestamp(response[0]['timestamp'])
    max_date = minimum_date
    for r in response:
        date = dt.datetime.fromtimestamp(r['timestamp'])
        if date < minimum_date:
            minimum_date = date
        if date > max_date:
            max_date = date

    return minimum_date, max_date

TRADES_TABLE = "trades"

def fetch_page(market, limit=1000, cursor=None, offset=0):
    p = {"market": market, "limit": limit, "cursor" if cursor else "offset": cursor or offset}
    print(p)
    r = requests.get(API, params=p, timeout=30); r.raise_for_status()
    js = r.json()
    import ipdb; ipdb.set_trace()
    if isinstance(js, list):
        return js, None, (offset + limit if len(js) == limit else None)
    return js.get("data", []), (js.get("next") or js.get("cursor")), None

def insert_batch(con, table, df, created):
    if not created:
        con.execute(f"DROP TABLE IF EXISTS {table};")
        con.register("df", df)
        con.execute(f"CREATE TABLE {table} AS SELECT * FROM df;")
        return True
    con.register("df", df)
    con.execute(f"INSERT INTO {table} SELECT * FROM df;")
    return created

def stream_to_duckdb(market, db_path="polymarket_trades.duckdb", table="trades", limit=1000):
    con = duckdb.connect(db_path)
    created, total, cursor, offset = False, 0, None, 0
    while True:
        batch, next_cursor, next_offset = fetch_page(market, limit, cursor, offset)
        if not batch: break
        df = pd.DataFrame(batch)
        created = insert_batch(con, table, df, created)
        total += len(df)
        cursor, offset = next_cursor, (next_offset or 0)
        if not cursor and not next_offset:
            break
        time.sleep(0.05)
    con.close()
    print(f"Inserted {total} rows into {db_path}:{table}")


def fetch_game(slug):
    market = requests.get(f"https://gamma-api.polymarket.com/markets/slug/{slug}").json()
    return market['conditionId']


def main():
    condition_id = fetch_game("nfl-nyg-chi-2025-11-09")
    print(condition_id)
    stream_to_duckdb(condition_id , "polymarket_trades.duckdb", "trades")


if __name__ == "__main__":
    main()