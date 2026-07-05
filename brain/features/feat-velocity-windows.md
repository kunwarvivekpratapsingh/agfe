---
id: feat-velocity-windows
kind: feature-family
tags: [velocity, card, merchant]
tables: [authorization]
entities: [pan_token, merchant_id, token_id]
status: proven
source_problem: seed
reused_by: [token-ato-realtime]
---

# Velocity windows: count / sum per entity over 1h, 24h, 7d, 30d

Point-in-time trailing aggregates over the authorization spine. Anchor on any
entity key (card, merchant, token, account).

**Members:** `{entity}_txn_cnt_{w}`, `{entity}_amt_sum_{w}`,
`{entity}_dist_merch_cnt_{w}` (distinct merchants), plus ratio forms
`cnt_1h / (cnt_30d/720h)` for baseline-relative burst.

**SQL template (duckdb, window-function form — leakage-safe by construction):**
```sql
SELECT auth_id,
  COUNT(*) OVER w1h  - 1 AS card_txn_cnt_1h,
  SUM(amount) OVER w24 - amount AS card_amt_sum_24h
FROM authorization
WINDOW
  w1h AS (PARTITION BY pan_token ORDER BY txn_ts
          RANGE BETWEEN INTERVAL 1 HOUR PRECEDING AND CURRENT ROW),
  w24 AS (PARTITION BY pan_token ORDER BY txn_ts
          RANGE BETWEEN INTERVAL 24 HOURS PRECEDING AND CURRENT ROW)
```
Subtract the current row (`-1`, `- amount`) so the event doesn't count itself.

**Gotchas:**
- Include declined auths in count features (attack pressure) but consider a
  separate approved-only sum for spend features.
- Same-timestamp ties: ORDER BY txn_ts, auth_id for determinism.
