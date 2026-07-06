---
id: pack-token-ato
kind: column-pack
tags: [token, provisioning, ato, real-time]
tables: [authorization, provisioning, fraud, ref_card_account]
fraud_types: [TOKEN_ACCOUNT_TAKEOVER]
status: proven
source_problem: token-ato-realtime
reused_by: []
---

# Column pack: wallet/token account-takeover problems

The curated shortlist for ATO-type problems — replaces most catalog searching.
Production names (catalog) with demo-parquet mappings where available.

## Spine & keys
| column (catalog) | demo | role |
|---|---|---|
| authorization.auth_txn_id | auth_id | event PK |
| authorization.txn_ts | txn_ts | event time — all windows anchor here |
| authorization.pan_tokn_id | pan_token | card entity key |
| authorization.ntwk_tokn_id | token_id | token-riding indicator (mostly NULL) |

## Signal columns
| column | demo | why it matters |
|---|---|---|
| provisioning.prov_evnt_typ_cd | event_type | RE_PROVISION = the ATO fingerprint (card-level) |
| provisioning.idv_mthd_cd | id_verification_method | NONE (yellow path) multiplies risk |
| provisioning.prov_ts | provisioning_ts | recency features; point-in-time bound |
| provisioning.prov_risk_score | provisioning_risk_score | flag-like (mostly null on clean cards) |
| provisioning.dev_bind_ind | — (prod_only) | unbound devices are riskier; check availability |
| authorization.txn_amt | amount | PRIMARY spend amount — NOT cardhldr_bill_amt |
| authorization.pos_entry_md_cd | pos_entry_mode | token entry modes |
| authorization.tokn_assur_lvl_cd | — (prod_only) | ID&V strength at auth time |
| fraud.fraud_rpt_ts | report_ts | fraud-history features window on THIS, never txn_ts |

## Ambiguity resolutions (decided in token-ato-realtime)
- **Amount:** use `txn_amt` for spend features. `cardhldr_bill_amt` /
  `settl_amt` / `usd_conv_amt` are conversions — only for cross-currency
  normalization, never mixed with txn_amt in one window.
- **Risk scores:** `tokn_prov_risk_score` is provisioning-time (usable
  real-time). `ato_propensity_score` refreshes WEEKLY — check staleness before
  using in REAL_TIME. `issr_batch_score` is nightly — NOT auth-time available.
- **Token-level vs card-level:** provisioning risk expresses at CARD level
  ([[ti-token-age-no-lift]]); don't build off the riding token's own age.

**Related:** [[feat-card-prov-risk]], [[hyp-token-ato]], [[prob-token-ato-realtime]]
