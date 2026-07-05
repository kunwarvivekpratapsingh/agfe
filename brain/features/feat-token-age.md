---
id: feat-token-age
kind: feature-family
tags: [token, provisioning]
tables: [provisioning, authorization]
entities: [token_id]
status: proven
source_problem: seed
reused_by: [token-ato-realtime]
---

# Token age and provisioning-quality features

**Members:**
- `token_age_days` = (txn_ts − provisioning_ts) for the token riding the auth
- `token_is_reprovision` = event_type = 'RE_PROVISION'
- `token_idv_none` = id_verification_method = 'NONE'
- `token_prov_risk_score` = provisioning_risk_score passthrough
- `card_prov_cnt_90d` = provisioning events on the CARD in trailing 90d (any token)

**SQL sketch:**
```sql
SELECT a.auth_id,
  date_diff('day', p.provisioning_ts, a.txn_ts)        AS token_age_days,
  p.event_type = 'RE_PROVISION'                        AS token_is_reprovision,
  p.id_verification_method = 'NONE'                    AS token_idv_none,
  p.provisioning_risk_score                            AS token_prov_risk_score
FROM authorization a LEFT JOIN provisioning p USING (token_id)
```

**Gotchas:**
- NULL token_id dominates — emit `has_token` flag and let the numeric members be
  NULL, don't fake zeros ([[hyp-token-ato]] gotcha).
- `card_prov_cnt_90d` must join on pan_token with provisioning_ts < txn_ts
  (point-in-time), catching ATO re-provisions even when the auth itself is not
  token-riding.
