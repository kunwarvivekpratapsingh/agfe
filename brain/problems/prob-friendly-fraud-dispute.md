---
id: prob-friendly-fraud-dispute
kind: problem
tags: [friendly-fraud, chargeback, dispute, first-party, offline, label-design]
tables: [dispute, authorization, clearing_settlement, ref_card_account]
fraud_types: [FIRST_PARTY_MISUSE]
status: candidate
source_problem: friendly-fraud-dispute
reused_by: []
---

# Friendly fraud / chargeback abuse — first-party dispute triage

**Archetype:** OFFLINE dispute-triage (first- vs third-party) — the inverse of
compromise detection. Workspace: `workspaces/friendly-fraud-dispute/`.

**Status: DESIGN COMPLETE, VALIDATION BLOCKED** on a missing label
([[ti-no-firstparty-label]]). This is a correct outcome — the pipeline produced a
full, defensible design and surfaced the exact data dependency instead of
faking results.

**Target (G1):** dispute.first_third_party_cd = first_party. Unit = one dispute.
Decision moment = dispute filing / representment window.

**Temporal design:** OFFLINE, as-of = dispute_open_ts, ≥120d label maturity.
Unlocked **future-of-transaction windows** ([[ti-offline-unlocks-future-windows]])
— the standout being "continued use of the disputed merchant after the disputed
date".

**Hypothesis tree (all candidate — no label):**
- H1 serial-disputer history — EXPECTED_STRONG
- H2 behavioural contradiction (future window) — EXPECTED_STRONG
- H3 profile-consistency INVERSION (reuse [[hyp-behavior-shift]] flipped) — EXPECTED_MODERATE
- H4 reason–authentication mismatch — EXPECTED_STRONG
- H5 merchant/segment susceptibility — EXPECTED_MODERATE

**Features:** 14 specced (03_features.md). H3 SQL machinery executed clean on
demo (disputes proxied by CHARGEBACK_PENDING). New family saved as [[pack-friendly-fraud]].

**What we learned (compounding value even without a model):**
- The frame inversion: consistency = suspicious here ([[hyp-friendly-fraud-signals]]).
- OFFLINE unlocks future windows ([[ti-offline-unlocks-future-windows]]).
- The label gap + proposed `dispute` schema ([[ti-no-firstparty-label]]).

**What didn't work / traps avoided:**
- Using report_source=CARDHLDR_DISPUTE as a friendly-fraud label (it flags
  alert victims, not abusers).
- H3 SQL v1 self-join fan-out (34M rows) — caught by /fe-validate, fixed to dual-window.

**Next action to unblock:** land the `dispute` table (6-month backfill), rerun
/fe-validate to upgrade candidates to proven with lift/AUC.
