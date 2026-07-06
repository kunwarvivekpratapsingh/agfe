---
id: feat-amount-zscore
kind: feature-family
tags: [amount, profile]
tables: [authorization]
entities: [pan_token]
status: proven
source_problem: seed
reused_by: [token-ato-realtime, friendly-fraud-dispute]
---

# Amount z-score vs the card's own trailing distribution

`card_amt_z_30d = (amount − mean_30d) / (std_30d + ε)` computed over the card's
trailing txns EXCLUDING the current one. Companions: `card_amt_pctl_30d`,
`amt_over_max_30d = amount / max_30d`.

**SQL template:**
```sql
SELECT auth_id,
  (amount - AVG(amount) OVER w) / (STDDEV(amount) OVER w + 0.01) AS card_amt_z_30d,
  amount / NULLIF(MAX(amount) OVER w, 0)                        AS amt_over_max_30d
FROM authorization
WINDOW w AS (PARTITION BY pan_token ORDER BY txn_ts
             RANGE BETWEEN INTERVAL 30 DAYS PRECEDING AND INTERVAL 1 SECOND PRECEDING)
```

**Gotchas:**
- The `1 SECOND PRECEDING` upper bound excludes the current row — critical.
- Thin history → unstable std. Emit `card_txn_cnt_30d` alongside; models learn to
  discount. Amounts are heavy-tailed: log-transform before z-scoring helps.
