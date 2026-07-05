---
id: ti-label-maturity
kind: table-insight
tags: [fraud, labels]
tables: [fraud]
status: proven
source_problem: seed
reused_by: [token-ato-realtime]
---

# Fraud labels mature 2–45 days after the transaction

`fraud.report_ts − authorization.txn_ts` ranges 2–45 days. Consequences:

1. **Training cutoff:** leave ≥45 days between the last training transaction and
   the label snapshot date, or recent "legit" rows are silently mislabeled.
2. **Fraud-history features** ("card had prior confirmed fraud") must be windowed
   on `report_ts`, not the fraud txn's `txn_ts` — at scoring time you only know
   about fraud that has already been REPORTED.
3. Evaluation on the freshest month understates recall for the same reason.
