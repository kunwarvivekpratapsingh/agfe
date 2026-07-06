# Recall report — friendly-fraud-dispute

## Headline: the brain is mostly OUT OF FRAME for this problem
Every hypothesis in the brain assumes the **cardholder is a victim and the
transaction is anomalous** (compromise detection). Friendly fraud inverts both:
the cardholder is the abuser and **the transaction is genuinely legitimate and
normal**. So the brain's core patterns do not transfer as-is — this is a
recall GAP, and that finding is itself valuable (prevents forcing the wrong frame).

## Directly applicable (use as-is)
- **ti-label-maturity**: disputes/chargebacks arrive even LATER than fraud
  reports (30–120d). The maturation-gap discipline applies, with a bigger gap.
- **ti-declines-absent-downstream**: reminds us the population here is APPROVED +
  SETTLED transactions (a dispute can only exist on money that moved) — the
  opposite selection from real-time fraud.

## Applicable with heavy adaptation
- **hyp-behavior-shift** (profile deviation): INVERTED. For friendly fraud the
  disputed transaction typically MATCHES the cardholder's profile (it was really
  them). "Consistency with profile" becomes signal, not "deviation". Reuse the
  machinery (per-card profile), flip the expected direction.
- **feat-velocity-windows / feat-novelty-flags**: reusable as ENTITY features but
  re-anchored — the entity of interest is the **cardholder/account's dispute
  history**, not transaction velocity. New measure (dispute counts), old shape.

## NOT applicable (explicitly out of frame)
- hyp-token-ato, hyp-geo-impossible, hyp-card-testing, hyp-velocity-burst,
  feat-card-prov-risk, feat-token-age, pack-token-ato — all compromise-detection.
  A friendly-fraud transaction has none of these signatures by definition.

## Related past problems
- prob-token-ato-realtime: opposite temporal class (REAL_TIME vs OFFLINE here)
  and opposite actor model. Useful only as a contrast, not a template.

## Known gotchas that constrain this problem
- ti-label-maturity: bigger gap needed (chargeback lifecycle is long).

## Coverage gaps (genuinely new ground — most of this problem)
1. **No first-party / friendly-fraud LABEL exists in the data.** The `fraud`
   table is 100% third-party fraud (CNP/counterfeit/lost-stolen/token-ATO). A
   `report_source = CARDHOLDER_DISPUTE` row is a VICTIM who noticed — not an
   abuser. Verified in recon (see 01_understanding §data gap).
2. **No dispute/chargeback outcome table.** Catalog has chargeback COLUMNS on
   clearing (`chgbk_reason_cd`, `chgbk_stat_cd`, `representment_ind`) but all
   `prod_only`, and none encode WHO WON the dispute or first-party-vs-third-party.
3. The brain has zero friendly-fraud hypotheses or column-pack. Everything built
   here is NEW and (until the dispute table lands) `candidate`.
