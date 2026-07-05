---
id: hyp-card-testing
kind: hypothesis
tags: [pre-auth, card-testing, cnp]
tables: [pre_auth, authorization]
fraud_types: [CARD_NOT_PRESENT]
status: proven
source_problem: seed
reused_by: []
---

# Small probe authorizations (or $1 holds) precede the real hit

**Why:** fraudsters validate stolen credentials with tiny auths / status-check
holds before attempting a large purchase. The probe itself is cheap; the pattern
probe→big-hit is the signature.

**Sub-hypothesis decomposition that worked:**
- SH1: count of sub-$2 auths on the card in trailing 24–72h
- SH2: pre_auth holds that EXPIRED/REVERSED without completed spend
- SH3: amount ratio current_txn / max(prior 24h txn amounts) is extreme
  (tiny probes then a 100x purchase)
- SH4: decline burst immediately before an approved txn

**Feature families:** [[feat-decline-pressure]], [[feat-velocity-windows]]

**Gotcha:** fuel pumps legitimately generate $1 status-check holds
([[ti-fuel-holds]]) — exclude MCC 5541 from probe counts or precision collapses.
