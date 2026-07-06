# Hypothesis Space: friendly fraud / chargeback abuse (target G1 — dispute triage)

Verdicts are knowledge-based priors (EXPECTED_*) — the first/third-party LABEL
does not exist in demo data, so none can be upgraded to SUPPORTED here. Where a
check could run on demo data it validated MACHINERY only (disputes are randomly
assigned in the demo builder, so no real separation exists — this is expected).

## Tree overview
```
H1 Serial-disputer history        [NEW]           — EXPECTED_STRONG (domain)   temporal: lifetime/long past
H2 Behavioural contradiction      [NEW]           — EXPECTED_STRONG (domain)   temporal: FUTURE (legal OFFLINE)
H3 Profile-consistency inversion  [ADAPTED hyp-behavior-shift] — EXPECTED_MODERATE  temporal: medium past + auth attrs
H4 Reason–authentication mismatch [NEW]           — EXPECTED_STRONG (domain)   temporal: attrs on disputed auth
H5 Merchant/segment susceptibility[NEW]           — EXPECTED_MODERATE          temporal: long merchant history
```

## H1: Serial-disputer history   [NEW]
**Story:** friendly fraud is a repeat behaviour. An account that has disputed
before — especially with prior disputes ruled first-party — is far more likely
to be abusing again. The single strongest friendly-fraud prior in industry.
**Grounded in:** dispute(proposed).acct_id history, ref_card_account tenure.
**Temporal:** lifetime + long past windows, as-of dispute_open_ts. Licensed by
Understanding OFFLINE design.

### H1.1 prior dispute count on the account (trailing 24m) is elevated for first-party
- Observable: count of prior `dispute` rows for acct where dispute_open_ts < current
- Temporal: lifetime past — licensed
- Expected: strong monotonic lift; first-party abusers cluster in the tail
- Verdict: EXPECTED_STRONG (industry prior; label absent)
- Check (needs dispute table): count prior disputes per account, contrast by first_third_party_cd
- Machinery check (demo, proxy CHARGEBACK_PENDING): disputes ARE computable per
  card and repeat across cards — aggregation confirmed runnable.
- Feature direction: `acct_prior_dispute_cnt_24m`, `acct_prior_firstparty_dispute_cnt`

### H1.2 prior-dispute-to-tenure ratio (dispute intensity) beats raw count
- Observable: prior disputes / account age in years
- Verdict: EXPECTED_MODERATE — normalizes heavy but legit-tenure users
- Feature direction: `acct_dispute_rate_per_yr`

## H2: Behavioural contradiction (the standout — uses FUTURE windows)
**Story:** the dispute claim is contradicted by the cardholder's own subsequent
behaviour: they dispute a subscription as "cancelled/not received" but keep using
it; they claim "unauthorized" then buy from the same merchant again. Because
scoring is OFFLINE (at dispute time), the post-transaction window is fully legal.
**Grounded in:** authorization after txn, same merchant/token; framework §3 case 2.
**Temporal:** FUTURE window (t_txn, dispute_open_ts] — legal in OFFLINE, illegal
in real-time.

### H2.1 continued use of the disputed merchant AFTER the disputed date
- Observable: count of auths on same mrch_id/acct in (disputed_txn_ts, dispute_open_ts]
- Temporal: future-relative-to-txn, past-relative-to-decision — licensed (OFFLINE)
- Expected: STRONG for "not received / unauthorized" reasons — using a merchant
  you claim defrauded you is self-contradiction
- Verdict: EXPECTED_STRONG
- Feature direction: `acct_merch_use_after_txn_cnt`, `days_to_next_same_merch_txn`

### H2.2 subscription still active / renewed after a "cancelled" dispute
- Observable: recur_pymt_ind auths on same merchant after dispute claim
- Verdict: EXPECTED_STRONG for MCC subscription segment
- Feature direction: `subscription_active_after_dispute_flag`

## H3: Profile-consistency inversion   [ADAPTED hyp-behavior-shift]
**Story:** reuse the profile machinery, FLIP the sign. In compromise detection,
deviation from profile = fraud. In friendly fraud, the disputed txn MATCHING the
cardholder's normal amount/MCC/geo/device argues it was genuinely them → first-party.
**Grounded in:** authorization vs card trailing profile. Adapts hyp-behavior-shift.
**Temporal:** medium past window (30–90d) + point-in-time auth attributes.

### H3.1 disputed txn amount is IN-profile (low |z|) → first-party
- Observable: |amount z-score vs card 90d| is LOW for first-party disputes
- Verdict: EXPECTED_MODERATE (inverted direction vs brain)
- Machinery check (demo): amount z-score computes over the 90d card window — runs.
- Feature direction: `disputed_amt_z_90d` (expect low |z| → first-party)

### H3.2 disputed txn on a merchant/MCC the card uses regularly → first-party
- Observable: NOT first_time_merchant; high merchant share in history
- Verdict: EXPECTED_MODERATE
- Feature direction: `disputed_merch_familiarity_share_180d`

## H4: Reason–authentication mismatch   [NEW]
**Story:** a "fraud / unauthorized" reason code (Visa 10.x) is contradicted by
strong cardholder-authentication on the disputed auth: 3DS-authenticated,
CVV-matched, device-bound token, cardholder-present. Strong authentication +
"I didn't do it" = likely first-party.
**Grounded in:** dispute.dispute_reason_cd × authorization auth-attributes.
**Temporal:** attributes ON the disputed auth (point-in-time at original txn).

### H4.1 fraud-reason dispute on a 3DS-authenticated / CVV-matched txn
- Observable: dispute_reason_cd in fraud-family AND (cavv_rslt_cd ok OR cvv2 match
  OR token device-bound)
- Verdict: EXPECTED_STRONG — the liability-shift contradiction issuers already use
- Feature direction: `fraud_reason_but_strong_auth_flag`, `cavv_authenticated_flag`

### H4.2 "not received" reason on a card-present / in-store pickup txn
- Observable: reason 13.1 AND pos_cardhldr_prsnt_cd = present
- Verdict: EXPECTED_MODERATE
- Feature direction: `notreceived_but_cardpresent_flag`

## H5: Merchant/segment susceptibility   [NEW]
**Story:** digital goods (5964/5968), subscriptions, and obscured billing
descriptors drive both intentional and ACCIDENTAL friendly fraud (forgotten
subs, unrecognized descriptors). Segment is a strong base-rate prior.
**Grounded in:** merchant historical dispute rate, MCC, descriptor clarity.
**Temporal:** long merchant-history window (point-in-time).

### H5.1 merchant trailing first-party-dispute rate (180d)
- Observable: merchant's prior first-party disputes / settled txns
- Verdict: EXPECTED_MODERATE (leakage-guard: exclude the current dispute; report_ts-style bound)
- Machinery check (demo): MCC/merchant dispute rate computes (flat ~1.5% because
  demo disputes are random — confirms machinery, no real signal).
- Feature direction: `merch_firstparty_dispute_rate_180d`, `mcc_dispute_rate_180d`

## Ranking
1. **H1** (serial history) and **H2** (behavioural contradiction) — the two
   highest-yield, and H2 is only reachable because the temporal design correctly
   classified this OFFLINE and unlocked future windows.
2. **H4** (reason–auth mismatch) — cheap, strong, needs only reason code + auth attrs.
3. **H3, H5** — supporting priors.

## Honest status
No hypothesis is validated: **the label does not exist in current data.** All
are `candidate`. Validation is BLOCKED pending the proposed `dispute` table
(Understanding §data gap). This is the correct pipeline outcome — design is
complete and defensible; measurement waits on data engineering.
