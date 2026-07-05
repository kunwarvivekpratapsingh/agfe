---
id: feat-geo-distance
kind: feature-family
tags: [geo]
tables: [authorization, ref_card_account, ref_merchant]
entities: [pan_token]
status: proven
source_problem: seed
reused_by: []
---

# Geo distance and implied travel speed

**Members:**
- `dist_home_merch_km` — haversine(home_lat/long, merchant_lat/long)
- `dist_vs_card_median_ratio` — vs the card's trailing median distance
- `implied_speed_kmh` — haversine(prev CP txn merchant, this merchant) / hours elapsed

**SQL sketch (haversine in duckdb):**
```sql
2 * 6371 * ASIN(SQRT(
    POW(SIN(RADIANS(m.merchant_lat - c.home_lat)/2), 2)
  + COS(RADIANS(c.home_lat)) * COS(RADIANS(m.merchant_lat))
  * POW(SIN(RADIANS(m.merchant_long - c.home_long)/2), 2)
)) AS dist_home_merch_km
```
`implied_speed_kmh` uses LAG(merchant_lat/long) OVER (PARTITION BY pan_token
ORDER BY txn_ts) restricted to channel='CP'.

**Gotchas:**
- Gate on channel = 'CP'; online merchant geo is meaningless ([[hyp-geo-impossible]]).
- Cap implied speed (divide-by-near-zero when txns are seconds apart); winsorize at
  ~2000 km/h and add a boolean `speed_infeasible_flag` (> 800 km/h).
