# Feature Space: friendly fraud / chargeback abuse (G1 dispute triage)

## Summary
14 features across 5 hypotheses | provenance: NEW 11, ADAPTED 3 (from
hyp-behavior-shift / feat-amount-zscore) | status: **DRAFT / CANDIDATE** — the
first/third-party LABEL does not exist yet, so nothing is VALIDATED. Two SQL
machinery checks ran clean on demo (proxying disputes via CHARGEBACK_PENDING).

## Feature dictionary
| feature | sub-hyp | entity | window class | source columns (catalog) | provenance | leakage guarantee | status |
|---|---|---|---|---|---|---|---|
| acct_prior_dispute_cnt_24m | H1.1 | account | lifetime past | dispute.acct_id, dispute_open_ts | NEW | prior disputes only (open_ts < as-of) | DRAFT (needs dispute tbl) |
| acct_prior_firstparty_dispute_cnt | H1.1 | account | lifetime past | dispute.first_third_party_cd | NEW | resolved priors only | DRAFT |
| acct_dispute_rate_per_yr | H1.2 | account | lifetime | dispute + card_open_dt | NEW | tenure at as-of | DRAFT |
| acct_merch_use_after_txn_cnt | H2.1 | account×merch | **future (OFFLINE)** | authorization.mrch_id, txn_ts | NEW | window (txn_ts, dispute_open_ts] | DRAFT |
| days_to_next_same_merch_txn | H2.1 | account×merch | future (OFFLINE) | authorization.txn_ts | NEW | same | DRAFT |
| subscription_active_after_dispute_flag | H2.2 | account×merch | future (OFFLINE) | recur_pymt_ind | NEW | same | DRAFT |
| disputed_amt_abs_z_90d | H3.1 | card | medium past | txn_amt(demo:amount) | ADAPTED feat-amount-zscore (inverted) | 90d window, −1s excl. | **machinery VALIDATED** (runs; no label) |
| card_history_depth_90d | H3.1 | card | medium past | authorization | ADAPTED | same | machinery VALIDATED |
| disputed_merch_familiarity_share_180d | H3.2 | card×merch | long past | mrch_id | ADAPTED feat-novelty-flags (inverted) | dual-window, −1s excl. | machinery VALIDATED |
| fraud_reason_but_strong_auth_flag | H4.1 | txn | point-in-time | dispute_reason_cd, cavv_rslt_cd, cvv2_rslt_cd | NEW | attrs on disputed auth | DRAFT |
| cavv_authenticated_flag | H4.1 | txn | point-in-time | cavv_rslt_cd, eci_cd | NEW | attrs on disputed auth | DRAFT |
| notreceived_but_cardpresent_flag | H4.2 | txn | point-in-time | dispute_reason_cd, pos_cardhldr_prsnt_cd | NEW | attrs on disputed auth | DRAFT |
| merch_firstparty_dispute_rate_180d | H5.1 | merchant | long past | dispute + mrch_id | NEW | excl. current dispute | DRAFT |
| mcc_dispute_rate_180d | H5.1 | mcc | long past | dispute + mcc | NEW | excl. current dispute | DRAFT |

## Per-feature highlights
### acct_merch_use_after_txn_cnt   [NEW] [temporal: FUTURE — OFFLINE-only]
- The signature friendly-fraud feature and the clearest demonstration of the
  temporal framework paying off: it looks at behaviour AFTER the disputed
  transaction (continued use of a merchant the cardholder claims defrauded
  them). This is **illegal in a real-time model and legal here** solely because
  fe-understand classified the problem OFFLINE and licensed future windows
  (framework §3 case 2).
- Spec: features/h2_behavioural_contradiction_spark.py
- Leakage guarantee: window strictly (disputed_txn_ts, dispute_open_ts];
  everything is still ≤ the decision moment (dispute filing).
- Status: DRAFT — needs the `dispute` table.

### disputed_amt_abs_z_90d   [ADAPTED feat-amount-zscore, INVERTED]
- Same SQL machinery as the ATO worked example, opposite reading: LOW |z| here
  argues first-party (it looked like normal spend for this card).
- Spec: features/h3_profile_consistency.sql — **executed clean, 18,768 rows**
  (disputes proxied by CHARGEBACK_PENDING; direction unmeasurable without label).
- Validation caught a v1 self-join fan-out (34M rows) → fixed to dual-window.

## What's blocked and why
Everything hinges on the proposed `dispute` table with `first_third_party_cd`
(the label) and `dispute_reason_cd`. Design is complete and defensible; measured
lift/AUC awaits data engineering. Recommended first deliverable to unblock:
land `dispute` for a 6-month backfill, then `/fe-validate` upgrades this
workspace with real numbers.

## Note for the scientist
Final selection should re-check on a time-based holdout, and disputes are
heavily class-imbalanced *and* delayed (≥120d maturity) — hold out the trailing
120 days before the label snapshot (ti-label-maturity, amplified).
