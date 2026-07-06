---
id: ti-offline-unlocks-future-windows
kind: table-insight
tags: [temporal, offline, future-windows, friendly-fraud]
tables: [authorization, dispute]
status: proven
source_problem: friendly-fraud-dispute
reused_by: []
---

# OFFLINE problems unlock post-transaction (future) windows — use them

When scoring happens well after the transaction (dispute triage, investigation,
recovery, AML lookback), the decision moment is the as-of date, NOT the txn time.
Everything before the as-of date is legal — including behaviour that occurred
AFTER the transaction being judged.

For friendly fraud this is decisive: "did the cardholder keep using the merchant
they claim never delivered, between the purchase and the dispute filing?" is a
future-of-transaction / past-of-decision window. Illegal in a real-time auth
model, fully legal here (knowledge/temporal_framework.md §3 case 2).

**Rule:** classify the decision-time class FIRST. If OFFLINE, deliberately search
for behavioural-contradiction features in the (event_ts, as_of_ts] window — they
are often the strongest signal and are invisible to real-time-trained intuition.
Bound them at the as-of date and document the minimum event→decision lag.
