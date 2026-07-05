# Understanding Space: real-time token/wallet ATO scoring

## What we understood
You want per-authorization risk scores for account-takeover fraud, with emphasis
on the wallet-provisioning attack path: a fraudster adds the victim's card to
their own device (often passing weak or no ID verification), then monetizes.
The score must be computable at authorization time, so every feature is
restricted to data available strictly before `txn_ts`.

We understand "especially cards recently provisioned" to mean provisioning
signals should be first-class features — but the model scores ALL authorizations,
not only token-riding ones, because a compromised card's fraudulent spend may
ride the token while the victim's own card-present spend continues in parallel.

## Prediction target & decision point
- Unit of prediction: one authorization at `txn_ts` (spine: `authorization`).
- Target: `auth_id ∈ fraud`. Primary fraud_type `TOKEN_ACCOUNT_TAKEOVER`;
  secondary all types (features should generalize, evaluation sliced by type).
- Decision moment: real-time auth → usable inputs: authorization fields, prior
  auths, provisioning events with `provisioning_ts < txn_ts`, pre-auth holds,
  clearings with `clearing_ts < txn_ts`, fraud reports with `report_ts < txn_ts`.
- Label maturity: ≥45-day gap before label snapshot (ti-label-maturity).

## Scope
| dimension | in scope | out of scope | why |
|---|---|---|---|
| channel | CP + CNP | — | ATO monetizes through both |
| decisions | APPROVED + DECLINED for features | DECLINED as label rows | no loss ⇒ no fraud label (ti-declines-absent-downstream) |
| dates | 2019-01 → 2020-06 | last 45d as labeled eval | maturity gap |
| population | all cards | — | non-provisioned cards are the control |

## Tables in scope
| table | role | grain used |
|---|---|---|
| authorization | spine + behavioral history | event |
| provisioning | THE attack-path signal | card-level + token-level joins |
| fraud | labels (+ prior-fraud features via report_ts) | auth_id |
| ref_card_account | tenure, demographics, home geo | card |
| pre_auth, clearing_settlement | not primary for ATO; revisit if evidence demands | — |

## From the brain (recall highlights)
1. hyp-token-ato gives the starting decomposition (re-provision, weak IDV, young token).
2. feat-token-age warns: NULL token_id dominates — separate `has_token` flag.
3. Gap: card-level provisioning risk for non-token auths is new ground here.

## Assumptions we are making
- A1: provisioning covers ALL wallet adds (if issuer-push events are missing in
  prod, re-provision features silently lose recall).
- A2: one card per account (true in this extract); at Visa scale account-level
  aggregates would differ from card-level.
- A3: TOKEN_ACCOUNT_TAKEOVER labels are reliable enough to slice evaluation by
  fraud_type; if mislabeled as CNP, type-sliced metrics blur but features stand.

## Open questions for you
- Q1: score at auth-request time only, or also re-score at clearing?
  **Default: auth-request time only.**
- Q2: is device_id stable across provisioning events in prod (device
  fingerprinting)? **Default: treat as opaque id, no cross-event linking.**
- Q3: latency budget for feature computation? **Default: assume trailing-window
  aggregates are precomputable in the feature store.**
