---
id: feat-decline-pressure
kind: feature-family
tags: [velocity, declines]
tables: [authorization]
entities: [pan_token, merchant_id]
status: proven
source_problem: seed
reused_by: []
---

# Decline pressure: trailing decline counts and ratios

Fraud attempts leave a decline trail before/around the approved hit.

**Members:**
- `card_decline_cnt_24h`, `card_decline_ratio_24h` (declines / attempts)
- `card_suspected_fraud_decl_cnt_7d` (response_code = 59_SUSPECTED_FRAUD)
- `merch_decline_ratio_24h` — merchant under card-testing attack

**SQL template:**
```sql
SELECT auth_id,
  SUM(CASE WHEN auth_decision='DECLINED' THEN 1 ELSE 0 END) OVER w24
    - CASE WHEN auth_decision='DECLINED' THEN 1 ELSE 0 END AS card_decline_cnt_24h
FROM authorization
WINDOW w24 AS (PARTITION BY pan_token ORDER BY txn_ts
               RANGE BETWEEN INTERVAL 24 HOURS PRECEDING AND CURRENT ROW)
```

**Gotchas:**
- Declines include benign insufficient-funds; the 59-code member isolates
  risk-declines. Keep both — they separate broke-customer from attacked-card.
- Declined rows exist ONLY in authorization ([[ti-declines-absent-downstream]]).
