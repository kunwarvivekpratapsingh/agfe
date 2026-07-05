# BRAIN INDEX

The compounding memory of the feature-engineering platform. Every pipeline stage
reads this file FIRST, opens the entries whose tags match the problem, and marks
what it reused. `/fe-learn` appends new entries and updates this index — one line
per entry, format:

`- [id](path) — one-line hook | tags: t1,t2 | status | reused: N`

## problems (solved problem statements)
<!-- problems -->
- [prob-token-ato-realtime](problems/prob-token-ato-realtime.md) — real-time ATO scoring; card-level provisioning signal wins, token age is a dead end | tags: token,provisioning,ato,real-time | proven | reused: 0

## hypotheses (reusable hypothesis patterns)
<!-- hypotheses -->
- [hyp-velocity-burst](hypotheses/hyp-velocity-burst.md) — compromised cards show txn bursts vs own baseline; value-weighted beats raw count | tags: velocity,cnp,counterfeit,card-testing | proven | reused: 1
- [hyp-geo-impossible](hypotheses/hyp-geo-impossible.md) — fraud txns violate physical travel feasibility or home-range norms | tags: geo,counterfeit,lost-stolen | proven | reused: 0
- [hyp-token-ato](hypotheses/hyp-token-ato.md) — wallet ATO: weakly-verified re-provisioning followed by spend; signal is CARD-level | tags: token,provisioning,ato | proven | reused: 1
- [hyp-behavior-shift](hypotheses/hyp-behavior-shift.md) — fraud spend deviates from the card's own amount/category/hour profile | tags: profile,amount,mcc,cnp | proven | reused: 1
- [hyp-card-testing](hypotheses/hyp-card-testing.md) — small probe auths (or $1 holds) precede the real hit | tags: pre-auth,card-testing,cnp | proven | reused: 0

## features (proven feature families)
<!-- features -->
- [feat-velocity-windows](features/feat-velocity-windows.md) — count/sum per entity over 1h/24h/7d/30d windows | tags: velocity,card,merchant | proven | reused: 1
- [feat-amount-zscore](features/feat-amount-zscore.md) — amount standardized against the card's own trailing distribution (54x lift on ATO) | tags: amount,profile | proven | reused: 1
- [feat-geo-distance](features/feat-geo-distance.md) — haversine home→merchant + implied speed since previous txn | tags: geo | proven | reused: 0
- [feat-token-age](features/feat-token-age.md) — provisioning-quality features; token-age member rejected, see ti-token-age-no-lift | tags: token,provisioning | proven | reused: 1
- [feat-novelty-flags](features/feat-novelty-flags.md) — first-time card×merchant / card×mcc / card×state indicators | tags: novelty,cross-entity | proven | reused: 1
- [feat-decline-pressure](features/feat-decline-pressure.md) — trailing decline counts/ratios on card and merchant | tags: velocity,declines | proven | reused: 0
- [feat-card-prov-risk](features/feat-card-prov-risk.md) — card-level provisioning attack-path block (26x lift) | tags: token,provisioning,ato,card-level | proven | reused: 0

## table-insights (data quirks learned the hard way)
<!-- table-insights -->
- [ti-label-maturity](table-insights/ti-label-maturity.md) — fraud reported 2–45d late; leave 45d maturation gap | tags: fraud,labels | proven | reused: 1
- [ti-fuel-holds](table-insights/ti-fuel-holds.md) — MCC 5541 pre-auth holds are flat $1/$75/$100, not spend estimates | tags: pre-auth,fuel | proven | reused: 0
- [ti-declines-absent-downstream](table-insights/ti-declines-absent-downstream.md) — declined auths never reach clearing or fraud tables | tags: authorization,clearing | proven | reused: 0
- [ti-token-age-no-lift](table-insights/ti-token-age-no-lift.md) — DEAD END: token age at spend carries no signal; use card-level provisioning risk | tags: token,provisioning,dead-end | rejected | reused: 0
- [ti-authorization-reserved](table-insights/ti-authorization-reserved.md) — quote "authorization" in SQL, it's a reserved keyword | tags: tooling,sql | proven | reused: 0
