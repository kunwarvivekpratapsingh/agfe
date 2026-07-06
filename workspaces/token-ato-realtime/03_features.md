# Feature Space: real-time token/wallet ATO scoring

> ## ⚠️ Synthetic-signal disclosure — read before citing these numbers
> The demo data simulates several fields FROM the fraud label
> (`data/build_tables.py`). Consequences for the lifts below:
> - **PLANTED (validates the machinery, not the science):** all provisioning
>   features (`card_reprov_cnt_30d` 26x, `card_idv_none_prov_cnt_30d` 25.5x,
>   `hours_since_last_prov`) — the RE_PROVISION-before-fraud pattern was
>   deliberately planted in the data builder.
> - **ORGANIC (real signal from the original Sparkov dataset):** amount-based
>   features (`card_amt_z_30d`, `amt_over_max_30d`, `card_amt_sum_24h`),
>   `night_txn_flag`, `first_time_merchant`, velocity counts.
> - **NEVER use `issuer_risk_score` as a model feature on this demo data** —
>   it is generated from the label (near-label leakage). On real data it's a
>   legitimate feature; here it would produce spectacular, fake performance.

## Summary
11 features shipped | reused: 5, adapted: 4, new: 2 | all SQL executed ✅
(1 candidate dropped on evidence: raw `card_txn_cnt_24h`, lift 1.09x)

Run any file: `python tools/run_feature_sql.py workspaces/token-ato-realtime/features/<f>.sql --contrast`
Validated 2026-07-06 on 1,296,675 auths; contrasts computed on approved auths.

## Feature dictionary
| feature | sub-hyp | entity | window | sources | provenance | leakage guarantee | fraud/legit lift |
|---|---|---|---|---|---|---|---|
| card_reprov_cnt_30d | H1.1 | card | 30d | provisioning | NEW (card-level, closes recall gap) | provisioning_ts < txn_ts | **26.0x** |
| card_idv_none_prov_cnt_30d | H1.2 | card | 30d | provisioning | NEW | provisioning_ts < txn_ts | **25.5x** |
| card_max_prov_risk_90d | H1.2 | card | 90d | provisioning | ADAPTED feat-token-age | provisioning_ts < txn_ts | 1.08x (94.6% null — flag-like) |
| hours_since_last_prov | H1.1 | card | ∞ | provisioning | ADAPTED feat-token-age | provisioning_ts < txn_ts | 0.51x (fraud = recent) |
| has_token | H1 | auth | — | authorization | REUSED feat-token-age gotcha | field on the event | 1.29x |
| card_amt_z_30d | H2.1 | card | 30d | authorization | REUSED feat-amount-zscore | window excludes current row | **54.2x** |
| amt_over_max_30d | H2.1 | card | 30d | authorization | REUSED feat-amount-zscore | window excludes current row | 5.6x |
| night_txn_flag | H2.2 | auth | — | authorization | NEW (this problem) | field on the event | 3.7x |
| first_time_merchant | H2.3 | card×merch | ∞ | authorization | REUSED feat-novelty-flags | ROW_NUMBER over prior txns | 1.4x |
| card_amt_sum_24h | H3.2 | card | 24h | authorization | ADAPTED feat-velocity-windows | window minus current amount | **7.3x** |
| card_history_depth_30d | support | card | 30d | authorization | REUSED feat-amount-zscore gotcha | window excludes current row | 0.69x (discounts thin profiles) |

## Files
- `features/h1_provisioning.sql` — H1 card-level provisioning attack-path block
- `features/h2_h3_profile.sql` — H2 profile-deviation + H3 value-velocity block

## Decisions & notes
- **Dropped:** `card_txn_cnt_24h` (H3.1 raw count velocity) — 1.09x, adds noise.
  Value-weighted `card_amt_sum_24h` (7.3x) carries H3 instead.
- **Not built:** token-age features — H1.3 REJECTED on evidence (see
  02_hypotheses.md); recorded to brain so the next problem skips this dead end.
- `card_max_prov_risk_90d` and `hours_since_last_prov` are NULL when the card has
  no (recent) provisioning — CORRECT per feat-token-age gotcha; models treat
  NULL as "no wallet activity", which is itself informative.
- H2.3 quantified at 1.41x — weak-moderate; kept because it's nearly free and
  brain-proven to help in CNP slices.
- All windows are precomputable trailing aggregates → compatible with the
  real-time budget default (01_understanding Q3).
