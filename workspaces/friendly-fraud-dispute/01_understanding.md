# Understanding Space: friendly fraud / chargeback abuse

## What we understood
You want to identify **first-party (friendly) fraud**: a cardholder makes a
genuine purchase, then files a chargeback claiming "unauthorized" or "not
received" to keep both goods and money. Unlike the platform's prior work, the
account holder is the abuser and the underlying authorization is legitimate — it
will look completely normal to any compromise-detection model. The signal lives
almost entirely in **dispute behavior and post-transaction context**, not in the
auth itself.

Two distinct modeling goals hide inside the statement — we must pick, because
they have different targets, populations, and consumers:
- **G1 — Dispute-legitimacy triage:** given a chargeback has been filed, is it
  first-party abuse or a genuine third-party-fraud / service failure? (issuer
  and merchant both want this to fight illegitimate disputes.)
- **G2 — Pre-dispute propensity:** at/after purchase, how likely is this
  cardholder–transaction to result in an abusive chargeback later? (merchant
  wants this to gate fulfilment, require stronger auth, or deny.)

We recommend **G1 as the primary target** (cleaner label once a dispute table
exists, directly actionable in representment) with G2 as a secondary,
harder-labelled extension.

## ⚠️ Data gap — the honest blocker (verified against demo data)
- The `fraud` table is **100% third-party fraud** — every row is genuine
  compromise (CNP, counterfeit, lost/stolen, token-ATO). Confirmed: all
  fraud_types are victim-fraud categories.
- `report_source = CARDHOLDER_DISPUTE` (3,495 rows) = **the victim noticed and
  disputed**. It is NOT a friendly-fraud flag. Using it as one would train a
  model to detect "cardholder is alert", the opposite of the goal.
- `clearing.settlement_status = CHARGEBACK_PENDING` (18,768 rows) marks that a
  dispute exists, but carries no reason, no first/third-party class, no outcome.
- **Conclusion:** friendly fraud is currently UNLABELLED. The pipeline can design
  the full understanding/hypothesis/feature tree, but validation and a shippable
  model require one new core table. This is a genuine finding, not a pipeline
  failure — surfaced instead of hallucinating features against absent columns.

### Proposed new core table: `dispute` (hand to data engineering)
| column | meaning | why needed |
|---|---|---|
| dispute_id (PK) | chargeback case id | grain |
| auth_txn_id / clr_txn_id | disputed transaction | join to spine |
| pan_tokn_id, acct_id | cardholder | entity aggregation |
| dispute_open_ts | when filed | temporal anchor; maturity |
| dispute_reason_cd | Visa reason code (10.4 fraud-CNP, 13.1 not-received, 13.3 not-as-described…) | reason-family features |
| first_third_party_cd | **THE LABEL**: first_party / third_party / undetermined | target for G1 |
| representment_ind, representment_outcome_cd | merchant contested? who won? | outcome-window label |
| dispute_amount, resolution_ts, resolution_cd | economics + maturity | label + cost weighting |

Until this lands, G1 has no target. G2 can be *proxied weakly* (see hypotheses)
but not properly trained.

## Prediction target & decision point
- **G1 unit:** one dispute (row of the proposed `dispute` table).
- **G1 target:** `first_third_party_cd = first_party` (optionally AND merchant
  representment won).
- **Decision moment:** when a dispute arrives / during representment window —
  hours-to-days later. NOT the auth flow.

## Temporal design (see knowledge/temporal_framework.md)
- **Decision-time class: OFFLINE** (G1) — scoring happens well after the
  transaction, when the dispute is filed. This is the framework's OFFLINE class:
  **future windows relative to the transaction are LEGAL features** (e.g. "did
  the cardholder keep using the merchant/subscription AFTER the disputed date?"
  — powerful friendly-fraud tell, illegal in real-time, legal here).
  - G2 (propensity) would be LABEL_DESIGN: target is "abusive chargeback within
    120d", features stay past-only relative to purchase.
- **As-of rule (G1):** as-of = `dispute_open_ts`. Legal data: everything with
  timestamp < dispute_open_ts, INCLUDING the disputed txn's own clearing,
  subsequent transactions on the account, and post-purchase merchant activity.
- **Past windows needed:** long / lifetime (cardholder dispute history, tenure) —
  friendly fraud is a *repeat-behaviour* signal; and recency (time since last
  dispute). Burst/short windows matter far less than in compromise detection.
- **Future windows (legal, OFFLINE):** post-transaction usage window
  (t_txn, dispute_open_ts] — continued use of a "never received / unauthorized"
  merchant is the strongest behavioural contradiction.
- **Label maturity:** chargeback lifecycle is long — reason varies, but leave a
  **≥120-day** maturation gap before the label snapshot (bigger than the 45d
  fraud gap; ti-label-maturity applies, amplified).

## Scope
| dimension | in scope | out of scope | why |
|---|---|---|---|
| population | APPROVED + SETTLED txns that were disputed (G1) | declines, never-settled | a chargeback needs money that moved |
| dispute reasons | fraud-type (10.x) + service-type (13.x) | authorization/processing errors (12.x) | those are true errors, not abuse |
| actor | account/cardholder behaviour | merchant fraud (collusion) | different problem |

## Tables & column shortlist (catalog-verified)
| table | role | key columns (catalog) | availability |
|---|---|---|---|
| dispute (PROPOSED) | label + reason + outcome | first_third_party_cd, dispute_reason_cd, representment_outcome_cd | **does not exist yet** |
| clearing_settlement | dispute existence + economics | chgbk_reason_cd, chgbk_stat_cd, representment_ind, settl_stat_cd(demo), settled_amount(demo) | mostly prod_only |
| authorization | the (legitimate) purchase + context | txn_amt, mrch_id, mcc, recur_pymt_ind, mit_cit_ind, card_fund_src_cd, pos_cardhldr_prsnt_cd | mixed |
| ref_card_account | tenure, demographics | card_open_dt(demo), card_prod_cd | demo+prod |
| fraud | NEGATIVE control only | report_source, fraud_type | demo |

Ambiguities resolved: "amount" → `txn_amt` for the purchase, `dispute_amount`
(proposed) for the claim; they can differ (partial disputes) — that delta is a
feature.

## From the brain (recall highlights)
1. Brain is mostly out of frame (compromise detection) — documented in recall.md.
2. hyp-behavior-shift machinery reused with INVERTED direction (consistency =
   suspicious for friendly fraud).
3. ti-label-maturity amplified to 120d.

## Assumptions
- A1: a `dispute` table with a first/third-party label is obtainable. If not,
  only weak proxy modeling (G2) is possible — state this to stakeholders up front.
- A2: friendly fraud is a repeat/account-level behaviour (justifies lifetime
  windows). If mostly one-shot, account-history features weaken.
- A3: "goods not received" disputes on digital/subscription MCCs are the highest-
  yield starting segment.

## Open questions for you
- Q1: **G1 (dispute triage) or G2 (pre-dispute propensity)** as target?
  **Default: G1.**
- Q2: Can data engineering provide the proposed `dispute` table (esp.
  `first_third_party_cd`)? **Default: assume yes; proceed to design, flag
  validation as blocked until it lands.**
- Q3: Include "accidental" friendly fraud (forgotten subscriptions) as positive
  or exclude? **Default: separate reason-code segment, model but report
  separately — intent differs, features differ.**
