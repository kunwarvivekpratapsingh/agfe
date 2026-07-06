---
id: pack-friendly-fraud
kind: column-pack
tags: [friendly-fraud, chargeback, dispute, first-party, offline]
tables: [dispute, clearing_settlement, authorization, ref_card_account]
fraud_types: [FIRST_PARTY_MISUSE]
status: candidate
source_problem: friendly-fraud-dispute
reused_by: []
---

# Column pack: friendly-fraud / chargeback-abuse problems

Curated shortlist for first-party dispute problems. Marked `candidate` because
the label-bearing `dispute` table is proposed, not yet delivered
([[ti-no-firstparty-label]]).

## Label + dispute context (PROPOSED `dispute` table — does not exist yet)
| column | role |
|---|---|
| dispute.first_third_party_cd | **THE LABEL** (first_party / third_party / undetermined) |
| dispute.dispute_reason_cd | Visa reason code — 10.x fraud family vs 13.x service family |
| dispute.dispute_open_ts | as-of anchor; maturity (≥120d) |
| dispute.representment_outcome_cd | outcome-window label; who won |
| dispute.dispute_amount | vs txn_amt delta (partial disputes) |

## Existing signal columns (catalog)
| column (catalog) | demo | role |
|---|---|---|
| clearing_settlement.chgbk_reason_cd | prod_only | reason family if no dispute tbl |
| clearing_settlement.settl_stat_cd | settlement_status | CHARGEBACK_PENDING proxy |
| authorization.txn_amt | amount | in-profile check (low |z| → first-party) |
| authorization.mrch_id / mcc | merchant_id / mcc | familiarity + segment risk |
| authorization.recur_pymt_ind | prod_only | subscription contradiction (H2.2) |
| authorization.mit_cit_ind | prod_only | merchant- vs cardholder-initiated |
| authorization.cavv_rslt_cd / eci_cd | prod_only | 3DS auth — reason–auth mismatch (H4) |
| authorization.cvv2_rslt_cd | cvv2_result | strong-auth contradiction |
| authorization.pos_cardhldr_prsnt_cd | prod_only | "not received" on card-present |
| ref_card_account.card_open_dt | card_open_date | tenure for dispute-rate normalization |

## Ambiguity resolutions
- **Amount:** `txn_amt` = purchase; `dispute.dispute_amount` = claim; the delta is
  a feature (partial disputes). Do not conflate.
- **"Dispute" ≠ friendly fraud:** CHARGEBACK_PENDING / CARDHLDR_DISPUTE only mark
  that a dispute exists; the first/third-party split is the actual target.
- **Direction inversion:** profile-consistency features ([[feat-amount-zscore]],
  [[feat-novelty-flags]]) read OPPOSITE here — in-profile ⇒ first-party.

**Related:** [[hyp-friendly-fraud-signals]], [[prob-friendly-fraud-dispute]],
[[ti-offline-unlocks-future-windows]]
