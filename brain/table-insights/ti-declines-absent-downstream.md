---
id: ti-declines-absent-downstream
kind: table-insight
tags: [authorization, clearing]
tables: [authorization, clearing_settlement, fraud]
status: proven
source_problem: seed
reused_by: []
---

# Declined authorizations never reach clearing_settlement or fraud

Declines (~3.6% of auths) exist only in `authorization`. They can't appear in
`fraud` (no money lost ⇒ nothing to report) even when they were fraud ATTEMPTS.

**Consequences:**
1. Attack-pressure features (decline velocity) must be built from authorization.
2. Never inner-join authorization→clearing when building the training spine, or
   all declines vanish and decline-based features become degenerate.
3. The fraud base rate is computed over APPROVED auths only.
