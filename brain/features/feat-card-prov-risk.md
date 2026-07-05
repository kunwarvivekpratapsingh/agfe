---
id: feat-card-prov-risk
kind: feature-family
tags: [token, provisioning, ato, card-level]
tables: [provisioning, authorization]
entities: [pan_token]
status: proven
source_problem: token-ato-realtime
reused_by: []
---

# Card-level provisioning attack-path features

Provisioning risk expressed at CARD level so it scores EVERY auth on a
possibly-compromised card — including the non-token-riding ones. Complements
[[feat-token-age]] (whose token-age member failed here, [[ti-token-age-no-lift]]).

**Members (validated lifts from token-ato-realtime):**
- `card_reprov_cnt_{w}` — RE_PROVISION events in trailing window (26x @ 30d)
- `card_idv_none_prov_cnt_{w}` — weak-IDV provisioning events (25.5x @ 30d)
- `card_max_prov_risk_{w}` — max provisioning_risk_score (flag-like, 94% null)
- `hours_since_last_prov` — recency; fraud ≈ 0.5x of legit (closer to prov event)

**SQL template (correlated subquery form — point-in-time by construction):**
```sql
(SELECT count(*) FROM provisioning p
  WHERE p.pan_token = a.pan_token
    AND p.event_type = 'RE_PROVISION'
    AND p.provisioning_ts < a.txn_ts
    AND p.provisioning_ts > a.txn_ts - INTERVAL 30 DAYS) AS card_reprov_cnt_30d
```

**Gotchas:**
- NULLs on never-provisioned cards are informative — do not zero-fill the
  score/recency members; DO zero-fill the count members.
- In prod, verify issuer-push provisioning events are present in the feed or
  recall silently drops (assumption A1 of the source problem).
