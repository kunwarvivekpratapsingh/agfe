-- H3 — Profile-consistency features (friendly fraud), demo/duckdb form.
-- ADAPTED from feat-amount-zscore with INVERTED interpretation: for friendly
-- fraud, LOW |z| (in-profile) argues the cardholder really made the purchase.
-- Point-in-time safe: windows exclude the row itself (upper bound -1s).
--
-- Familiarity uses a SECOND window (same-merchant count / total count) over the
-- authorization spine — NOT a self-join, which fans out to the card-cross-txn
-- product. (v1 self-join produced 34M rows; validation caught it.)
WITH feats AS (
  SELECT
    a.auth_id,
    a.pan_token,
    abs((a.amount - AVG(a.amount) OVER w)
        / (STDDEV(a.amount) OVER w + 0.01))                AS disputed_amt_abs_z_90d,
    COUNT(*) OVER w                                         AS card_history_depth_90d,
    COUNT(*) OVER wm / NULLIF(COUNT(*) OVER w2, 0)::DOUBLE  AS disputed_merch_familiarity_share_180d
  FROM "authorization" a
  WINDOW
    w  AS (PARTITION BY a.pan_token ORDER BY a.txn_ts
           RANGE BETWEEN INTERVAL 90 DAYS PRECEDING AND INTERVAL 1 SECOND PRECEDING),
    w2 AS (PARTITION BY a.pan_token ORDER BY a.txn_ts
           RANGE BETWEEN INTERVAL 180 DAYS PRECEDING AND INTERVAL 1 SECOND PRECEDING),
    wm AS (PARTITION BY a.pan_token, a.merchant_id ORDER BY a.txn_ts
           RANGE BETWEEN INTERVAL 180 DAYS PRECEDING AND INTERVAL 1 SECOND PRECEDING)
)
SELECT c.clearing_id AS dispute_proxy_id, f.*
FROM clearing_settlement c
JOIN feats f ON c.auth_id = f.auth_id
WHERE c.settlement_status = 'CHARGEBACK_PENDING'
