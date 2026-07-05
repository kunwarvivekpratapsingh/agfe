-- H2 profile-deviation + H3 value-velocity features (window functions;
-- current row excluded from its own history -> point-in-time safe)
SELECT
  auth_id,
  (amount - AVG(amount) OVER wp) / (STDDEV(amount) OVER wp + 0.01) AS card_amt_z_30d,
  amount / NULLIF(MAX(amount) OVER wp, 0)                          AS amt_over_max_30d,
  (extract(hour FROM txn_ts) >= 22 OR extract(hour FROM txn_ts) < 4)
                                                                   AS night_txn_flag,
  ROW_NUMBER() OVER (PARTITION BY pan_token, merchant_id ORDER BY txn_ts, auth_id) = 1
                                                                   AS first_time_merchant,
  COUNT(*) OVER w24 - 1                                            AS card_txn_cnt_24h,
  SUM(amount) OVER w24 - amount                                    AS card_amt_sum_24h,
  COUNT(*) OVER wp                                                 AS card_history_depth_30d
FROM "authorization"
WINDOW
  wp  AS (PARTITION BY pan_token ORDER BY txn_ts
          RANGE BETWEEN INTERVAL 30 DAYS PRECEDING AND INTERVAL 1 SECOND PRECEDING),
  w24 AS (PARTITION BY pan_token ORDER BY txn_ts
          RANGE BETWEEN INTERVAL 24 HOURS PRECEDING AND CURRENT ROW)
