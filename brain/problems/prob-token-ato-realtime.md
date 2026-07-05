---
id: prob-token-ato-realtime
kind: problem
tags: [token, provisioning, ato, real-time]
tables: [authorization, provisioning, fraud, ref_card_account]
fraud_types: [TOKEN_ACCOUNT_TAKEOVER]
status: proven
source_problem: token-ato-realtime
reused_by: []
---

# Real-time scoring of authorizations for wallet/token account-takeover

**Archetype:** event-level real-time fraud scoring with an enrollment-event
attack path (provisioning). Workspace: `workspaces/token-ato-realtime/`.

**Target rule:** auth_id ∈ fraud, all auths scored (not just token-riding),
45d label maturation gap.

**Final hypothesis tree (verdicts):**
- H1 provisioning attack path — card_reprov 26x, idv_none 25.5x — SUPPORTED
- H1.3 young-token-age — REJECTED, see [[ti-token-age-no-lift]]
- H2 victim-profile deviation — amt z-score 54x, night 3.7x — SUPPORTED
- H3 monetization burst — raw count 1.09x REJECTED; value-weighted 7.3x SUPPORTED

**Features shipped:** 11 (5 reused, 4 adapted, 2 new) — dictionary in
`workspaces/token-ato-realtime/03_features.md`; new family saved as
[[feat-card-prov-risk]].

**What didn't work (don't rediscover):**
- token age at spend (H1.3) — no separation; ATO marks the CARD, not the token
- raw txn-count velocity — fraud here is high-value, not high-count

**Scientist feedback:** (none yet — worked example)
