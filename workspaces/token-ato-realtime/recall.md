# Recall report — token-ato-realtime

## Directly applicable (use as-is)
- **hyp-token-ato**: the exact fraud mode in the problem statement — weakly-verified
  re-provisioning followed by spend. Its 5 sub-hypotheses are the starting tree.
- **feat-token-age**: token/provisioning feature family incl. the card-level
  `card_prov_cnt_90d` member and the NULL-token gotcha.
- **ti-label-maturity**: 45-day label maturation gap applies to any training window.

## Applicable with adaptation
- **hyp-behavior-shift**: ATO spend should also deviate from the victim's profile —
  adapt amount/hour sub-hypotheses as secondary hypotheses.
- **feat-velocity-windows**: re-anchor on card; token-level velocity impossible for
  non-token auths.
- **feat-amount-zscore**, **feat-novelty-flags**: standard profile features, reuse.
- **feat-decline-pressure**: ATO bursts may interleave declines — test before building.

## Related past problems
- none (first problem in this brain).

## Known gotchas that constrain this problem
- Most auths have NULL token_id — emit `has_token`, don't fake zeros (feat-token-age).
- Fraud history features must window on `report_ts` (ti-label-maturity).
- Declines exist only in authorization (ti-declines-absent-downstream).

## Coverage gaps (genuinely new ground)
- No brain knowledge on CARD-LEVEL provisioning risk when the auth itself is not
  token-riding (the "fraudster provisions, victim card still swipes normally" case).
- No prior evidence on whether token age at spend separates fraud in OUR data.
