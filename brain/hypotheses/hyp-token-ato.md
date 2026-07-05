---
id: hyp-token-ato
kind: hypothesis
tags: [token, provisioning, ato]
tables: [provisioning, authorization]
fraud_types: [TOKEN_ACCOUNT_TAKEOVER]
status: proven
source_problem: seed
reused_by: [token-ato-realtime]
---

# Wallet ATO: weakly-verified re-provisioning followed by young-token spend

**Why:** in a wallet account takeover the fraudster provisions the victim's card
onto their own device (often passing weak/no ID verification), then spends fast.
The token is young, born of a RE_PROVISION, and weakly verified.

**Sub-hypothesis decomposition that worked:**
- SH1: token age at spend (txn_ts − provisioning_ts) is small for fraud
- SH2: event_type = RE_PROVISION tokens are riskier than INITIAL_PROVISION
- SH3: id_verification_method = NONE (yellow path) multiplies the risk
- SH4: high provisioning_risk_score propagates to the token's transactions
- SH5: burst of spend concentrated in the token's first N days

**Feature families:** [[feat-token-age]], [[feat-velocity-windows]] (token entity)

**Update (token-ato-realtime, 2026-07):** SH1 (young token age) REJECTED on
evidence — the riding token is the victim's original one. Express SH2–SH4 at
CARD level instead: [[feat-card-prov-risk]] (26x lift). See [[ti-token-age-no-lift]].

**Gotcha:** most auths have NULL token_id — features must default cleanly
(e.g. token_age = NULL → large sentinel or separate has_token flag), or the model
learns "has wallet = risky", which is wrong and unfair.
