---
id: hyp-velocity-burst
kind: hypothesis
tags: [velocity, cnp, counterfeit, card-testing]
tables: [authorization]
fraud_types: [CARD_NOT_PRESENT, COUNTERFEIT, TOKEN_ACCOUNT_TAKEOVER]
status: proven
source_problem: seed
reused_by: [token-ato-realtime]
---

# Compromised cards show transaction bursts vs their own baseline

**Why:** a fraudster monetizes a stolen credential quickly before it's blocked, so
txn frequency and cumulative spend spike far above the card's trailing norm.

**Sub-hypothesis decomposition that worked:**
- SH1: raw short-window counts on the card (1h/24h) exceed trailing 30d norms
- SH2: cumulative amount in short windows spikes (not just counts)
- SH3: the burst hits *distinct* merchants/MCCs (spray pattern), unlike legit bursts
  (single-merchant, e.g. checkout retries)
- SH4: decline-interleaved bursts (attempt pressure) are worse than clean bursts

**Feature families:** [[feat-velocity-windows]], [[feat-decline-pressure]]

**Gotcha:** normalize by the card's OWN baseline; absolute thresholds punish
naturally heavy spenders. Ratio features (cnt_1h / avg_daily_cnt_30d) beat raw counts.
