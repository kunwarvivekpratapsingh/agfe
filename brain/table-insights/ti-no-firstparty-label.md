---
id: ti-no-firstparty-label
kind: table-insight
tags: [friendly-fraud, dispute, labels, data-gap]
tables: [fraud, clearing_settlement, dispute]
status: proven
source_problem: friendly-fraud-dispute
reused_by: []
---

# There is no first-party (friendly) fraud label in the current data model

Verified against demo data and confirmed structural in the catalog:
- The `fraud` table is 100% THIRD-PARTY fraud (CNP, counterfeit, lost/stolen,
  token-ATO — all victim categories).
- `fraud.report_source = CARDHOLDER_DISPUTE` means **the victim noticed and
  disputed** — it is NOT a friendly-fraud flag. Training on it detects "alert
  cardholder", the opposite of the goal. This is the trap to avoid.
- `clearing.settlement_status = CHARGEBACK_PENDING` marks that a dispute exists
  but has no reason code, no first/third-party class, no outcome.

**Consequence:** any friendly-fraud / chargeback-abuse problem is BLOCKED on a
new core `dispute` table carrying `first_third_party_cd` (the label),
`dispute_reason_cd`, and `representment_outcome_cd`. Surface this gap in the
Understanding Space instead of hallucinating features against absent columns.
Proposed schema lives in workspaces/friendly-fraud-dispute/01_understanding.md.
