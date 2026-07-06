---
id: feat-novelty-flags
kind: feature-family
tags: [novelty, cross-entity]
tables: [authorization]
entities: [pan_token]
status: proven
source_problem: seed
reused_by: [token-ato-realtime, friendly-fraud-dispute]
---

# Novelty flags: first-time card × {merchant, mcc, state, channel}

"Has this card ever done this before?" — cheap, robust, strong.

**Members:** `first_time_merchant`, `first_time_mcc`, `first_time_state`
(needs ref_merchant join for state), `first_cnp_txn`, plus soft forms
`merchant_txn_share_90d` (share of card's txns at this merchant).

**SQL template:**
```sql
SELECT auth_id,
  ROW_NUMBER() OVER (PARTITION BY pan_token, merchant_id ORDER BY txn_ts) = 1
    AS first_time_merchant,
  ROW_NUMBER() OVER (PARTITION BY pan_token, mcc ORDER BY txn_ts) = 1
    AS first_time_mcc
FROM authorization
```

**Gotchas:**
- Everything is "first time" at history start — pair with card tenure /
  history-depth so the model can tell new-card from new-behavior.
- Soft share features beat hard flags once history is deep.
