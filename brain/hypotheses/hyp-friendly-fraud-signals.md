---
id: hyp-friendly-fraud-signals
kind: hypothesis
tags: [friendly-fraud, chargeback, dispute, first-party, offline]
tables: [dispute, authorization, clearing_settlement, ref_card_account]
fraud_types: [FIRST_PARTY_MISUSE]
status: candidate
source_problem: friendly-fraud-dispute
reused_by: []
---

# Friendly fraud is a dispute-behaviour + repeat-actor signal, not a transaction anomaly

**Why candidate not proven:** the first/third-party label does not exist in the
current data model (see [[ti-no-firstparty-label]]). Priors are strong and
industry-standard; measurement awaits a `dispute` table.

**The frame inversion (the key insight):** every compromise-detection hypothesis
assumes the cardholder is a victim and the txn is anomalous. Friendly fraud
inverts both — the cardholder is the abuser and **the transaction is genuinely
normal**. So profile-DEVIATION signals flip: consistency with the card's own
profile becomes evidence it was really them ([[hyp-behavior-shift]] reused with
inverted sign).

**Sub-hypotheses that decompose it:**
- Serial-disputer history: prior disputes (esp. prior first-party) on the account
  — the strongest prior. Lifetime/long past window.
- Behavioural contradiction: continued use of a merchant/subscription AFTER
  disputing it as unauthorized/not-received. Needs a **future window** — only
  legal because the problem is OFFLINE ([[ti-offline-unlocks-future-windows]]).
- Reason–authentication mismatch: "fraud/unauthorized" reason on a
  3DS-authenticated / CVV-matched / card-present txn.
- Merchant/segment susceptibility: digital goods, subscriptions, obscured
  descriptors drive both intentional and accidental friendly fraud.

**Related:** [[pack-friendly-fraud]], [[prob-friendly-fraud-dispute]],
[[ti-no-firstparty-label]], [[ti-offline-unlocks-future-windows]]
