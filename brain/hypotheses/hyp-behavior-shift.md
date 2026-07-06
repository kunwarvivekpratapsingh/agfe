---
id: hyp-behavior-shift
kind: hypothesis
tags: [profile, amount, mcc, cnp]
tables: [authorization, ref_card_account]
fraud_types: [CARD_NOT_PRESENT, LOST_STOLEN]
status: proven
source_problem: seed
reused_by: [token-ato-realtime, friendly-fraud-dispute]
---

# Fraud spend deviates from the card's own amount / category / hour profile

**Why:** the fraudster doesn't know the victim's habits. Amounts, merchant
categories, and hours-of-day drift from the card's historical distribution.

**Sub-hypothesis decomposition that worked:**
- SH1: amount z-score vs the card's trailing 30d distribution is elevated
- SH2: txn in an MCC the card rarely/never uses (category surprise)
- SH3: txn hour outside the card's active hours (esp. 00:00–05:00 local)
- SH4: CNP txn on a card that is historically CP-only (channel shift)

**Feature families:** [[feat-amount-zscore]], [[feat-novelty-flags]]

**Gotcha:** needs ≥ ~10 historical txns for a stable profile; emit a
`history_depth` feature alongside so the model can discount thin profiles.
New cards fall back to population/product-level priors.
