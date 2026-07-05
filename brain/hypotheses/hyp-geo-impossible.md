---
id: hyp-geo-impossible
kind: hypothesis
tags: [geo, counterfeit, lost-stolen]
tables: [authorization, ref_card_account, ref_merchant]
fraud_types: [COUNTERFEIT, LOST_STOLEN]
status: proven
source_problem: seed
reused_by: []
---

# Fraud transactions violate physical travel feasibility or home-range norms

**Why:** a cloned card is used where the fraudster is, not where the cardholder is.
Two card-present txns far apart in space but close in time are physically impossible
for one person.

**Sub-hypothesis decomposition that worked:**
- SH1: distance home→merchant exceeds the card's typical radius
- SH2: implied speed between consecutive CP txns (km / hours) is infeasible (>800 km/h)
- SH3: txn in a state/zip the card has never transacted in before

**Feature families:** [[feat-geo-distance]], [[feat-novelty-flags]]

**Gotchas:**
- CNP txns have no meaningful merchant geo — gate geo features on channel = CP,
  or the feature injects noise.
- Merchant geo in ref_merchant is a median of observed txns; fine for CP retail,
  garbage for online merchants.
