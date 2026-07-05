---
id: ti-fuel-holds
kind: table-insight
tags: [pre-auth, fuel]
tables: [pre_auth]
status: proven
source_problem: seed
reused_by: []
---

# Fuel (MCC 5541) pre-auth holds are flat status checks, not spend estimates

Pumps place $1 / $75 / $100 flat holds regardless of the eventual fuel amount.
So `hold_amount / final_amount` is meaningless for MCC 5541, and $1 holds at
fuel pumps are NORMAL — while $1 auths elsewhere are card-testing probes.

**Rule:** exclude MCC 5541 from small-probe/card-testing counts and from
hold-vs-final ratio features ([[hyp-card-testing]]).
