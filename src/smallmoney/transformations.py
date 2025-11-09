"""CREATE OR REPLACE TABLE kalshi_prices AS
WITH cleaned AS (
  SELECT
    ticker,
    date_trunc('second', CAST(created_time AS TIMESTAMP)) AS ts_sec,
    /* Normalize a "yes" price from available fields */
    CASE
      WHEN yes_price IS NOT NULL THEN yes_price / 100.0
      WHEN price IS NOT NULL THEN price
      WHEN yes_price_dollars IS NOT NULL
        THEN CAST(REPLACE(yes_price_dollars, '$', '') AS DOUBLE)
      ELSE NULL
    END AS yes_px,
    CAST(count AS BIGINT) AS qty,
    lower(taker_side) AS taker_side
  FROM kalshi_trades
),
agg AS (
  SELECT
    ticker,
    ts_sec,
    /* volume-weighted avg yes price (per second) */
    SUM(yes_px * qty) / NULLIF(SUM(qty), 0) AS avg_yes_price,
    SUM(qty)                               AS total_count,
    SUM(CASE WHEN taker_side = 'yes' THEN qty ELSE 0 END) AS total_taker_yes,
    SUM(CASE WHEN taker_side = 'no'  THEN qty ELSE 0 END) AS total_taker_no
  FROM cleaned
  GROUP BY ticker, ts_sec
)
SELECT * FROM agg
ORDER BY ticker, ts_sec;
"""


"""-- Build kalshi_nfl_prices from kalshi_prices, robust team parsing
CREATE OR REPLACE TABLE kalshi_nfl_prices AS
WITH nfl AS (
  SELECT
    kp.*,
    /* Parse: KXNFLGAME-<DDMONYY><TEAMS>-<HOME>  (e.g., ...-SFLV-LV) */
    regexp_extract(kp.ticker,
      '^KXNFLGAME-([0-9]{2}[A-Z]{3}[0-9]{2})([A-Z0-9]{2,6})-([A-Z0-9]{2,5})$', 2) AS teams_concat,
    regexp_extract(kp.ticker,
      '^KXNFLGAME-([0-9]{2}[A-Z]{3}[0-9]{2})([A-Z0-9]{2,6})-([A-Z0-9]{2,5})$', 3) AS ticker_team
  FROM kalshi_prices kp
  WHERE kp.ticker LIKE 'KXNFLGAME-%'
    AND regexp_matches(kp.ticker,
      '^KXNFLGAME-[0-9]{2}[A-Z]{3}[0-9]{2}[A-Z0-9]{2,6}-[A-Z0-9]{2,5}$')
),
parsed AS (
  SELECT
    *,
    CASE
      /* If teams_concat ends with ticker_team → away is the prefix */
      WHEN right(teams_concat, length(ticker_team)) = ticker_team
        THEN left(teams_concat, length(teams_concat) - length(ticker_team))
      /* If teams_concat starts with ticker_team → away is the suffix */
      WHEN left(teams_concat, length(ticker_team)) = ticker_team
        THEN right(teams_concat, length(teams_concat) - length(ticker_team))
      /* Fallback: remove first occurrence */
      ELSE regexp_replace(teams_concat, ticker_team, '')
    END AS other_team
  FROM nfl
)
SELECT
  ticker,
  other_team,
  ticker_team,
  ts_sec,
  avg_yes_price,
  total_count,
  total_taker_yes,
  total_taker_no
FROM parsed
ORDER BY ticker, ts_sec;
"""


"""
UPDATE kalshi_nfl_prices SET ticker_team='JAX' WHERE ticker_team='JAC';
UPDATE kalshi_nfl_prices SET other_team='JAX' WHERE other_team='JAC';
"""

