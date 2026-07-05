# Hypothesis Space: real-time token/wallet ATO scoring

All evidence checks run 2026-07-06 against `data/tables/*.parquet`
(approved auths, labels via fraud join on auth_id).

## Tree overview
```
H1 Provisioning attack path [ADAPTED hyp-token-ato] — STRONGLY SUPPORTED
  H1.1 recent RE_PROVISION on card          — SUPPORTED (35x)
  H1.2 weak-IDV provisioning on card        — SUPPORTED (31x)
  H1.3 young token age at spend             — REJECTED (no separation)
H2 Victim-profile deviation [REUSED hyp-behavior-shift] — SUPPORTED
  H2.1 amount far above card's norm         — SUPPORTED (7.8x raw amount)
  H2.2 night-hours spend                    — SUPPORTED (3.6x)
  H2.3 first-time merchant for the card     — to quantify in feature stage
H3 Monetization burst [ADAPTED hyp-velocity-burst] — WEAK
  H3.1 raw txn count 24h                    — WEAK (1.09x)
  H3.2 amount-weighted velocity 24h         — build & test in feature stage
```

## H1: Provisioning attack path   [ADAPTED hyp-token-ato]
**Story:** the fraudster provisions the victim's card onto their device shortly
before monetizing; the provisioning event itself (its recency, verification
strength, risk score) marks the card as compromised — for ALL its subsequent
auths, token-riding or not. (Adaptation vs brain: signal moved from token level
to CARD level — see H1.3 rejection.)
**Grounded in:** provisioning.{event_type, id_verification_method,
provisioning_ts, provisioning_risk_score} × authorization.txn_ts
**Fraud types:** TOKEN_ACCOUNT_TAKEOVER primarily.

### H1.1 Cards with a RE_PROVISION event in the prior 30d have elevated fraud rate
- Evidence: fraud rate 10.54% with vs 0.297% without → **35x lift** (n=18,778 flagged)
- Verdict: **SUPPORTED**
- Feature direction: `card_reprov_cnt_30d`, recency-weighted variants.

### H1.2 Provisioning with id_verification_method = NONE in prior 30d elevates risk
- Evidence: 10.37% vs 0.339% → **31x lift** (n=13,931)
- Verdict: **SUPPORTED**
- Feature direction: `card_idv_none_prov_cnt_30d`, `card_max_prov_risk_90d`.

### H1.3 Token-riding auths on YOUNG tokens are riskier
- Evidence: avg token age at spend — fraud 355d vs legit 378d. No separation.
- Verdict: **REJECTED (evidence)** — in this data the auth's token_id references
  the cardholder's original wallet token; the ATO fingerprint lives on the CARD
  (the extra provisioning event), not on the token the auth rides.
- Consequence: do NOT build token-age features; record insight for the brain.

## H2: Victim-profile deviation   [REUSED hyp-behavior-shift]
**Story:** the fraudster doesn't know the victim's habits — amounts, hours,
merchants drift from the card's history.

### H2.1 Amount far above the card's own norm
- Evidence: avg amount fraud $529.8 vs legit $67.7 (**7.8x**); z-score form to
  be validated per-card in feature stage.
- Verdict: **SUPPORTED**

### H2.2 Fraud concentrates in night hours (22:00–04:00)
- Evidence: 84.6% of fraud at night vs 23.2% of legit (**3.6x**)
- Verdict: **SUPPORTED**

### H2.3 First-time merchant for the card
- Evidence: deferred to feature-stage contrast (cheap there).
- Verdict: **PENDING → build (brain-proven family feat-novelty-flags)**

## H3: Monetization burst   [ADAPTED hyp-velocity-burst]
### H3.1 Raw txn count in prior 24h
- Evidence: fraud 4.23 vs legit 3.88 (**1.09x**)
- Verdict: **WEAK** — raw counts barely separate in this data.
### H3.2 Amount-weighted velocity (sum 24h)
- Rationale: H2.1 says fraud is HIGH-VALUE; bursts of value, not count.
- Verdict: **PENDING → build & contrast in feature stage**

## Ranking
1. **H1** — dominant signal (30x+), cheap joins, real-time friendly.
2. **H2** — strong, generalizes to all fraud types, needs per-card windows.
3. **H3** — keep only if amount-weighted form shows lift; drop raw-count features.
