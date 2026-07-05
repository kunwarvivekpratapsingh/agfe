-- H1: provisioning attack-path features (card level, point-in-time safe:
-- every provisioning row joined has provisioning_ts strictly before txn_ts)
SELECT
  a.auth_id,
  a.token_id IS NOT NULL AS has_token,
  (SELECT count(*) FROM provisioning p
    WHERE p.pan_token = a.pan_token
      AND p.event_type = 'RE_PROVISION'
      AND p.provisioning_ts < a.txn_ts
      AND p.provisioning_ts > a.txn_ts - INTERVAL 30 DAYS)   AS card_reprov_cnt_30d,
  (SELECT count(*) FROM provisioning p
    WHERE p.pan_token = a.pan_token
      AND p.id_verification_method = 'NONE'
      AND p.provisioning_ts < a.txn_ts
      AND p.provisioning_ts > a.txn_ts - INTERVAL 30 DAYS)   AS card_idv_none_prov_cnt_30d,
  (SELECT max(p.provisioning_risk_score) FROM provisioning p
    WHERE p.pan_token = a.pan_token
      AND p.provisioning_ts < a.txn_ts
      AND p.provisioning_ts > a.txn_ts - INTERVAL 90 DAYS)   AS card_max_prov_risk_90d,
  (SELECT min(date_diff('hour', p.provisioning_ts, a.txn_ts)) FROM provisioning p
    WHERE p.pan_token = a.pan_token
      AND p.provisioning_ts < a.txn_ts)                      AS hours_since_last_prov
FROM "authorization" a
