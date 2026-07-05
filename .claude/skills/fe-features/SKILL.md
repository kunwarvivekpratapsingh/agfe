---
name: fe-features
description: Build the Feature Space — concrete feature specs with executable, validated SQL for every supported sub-hypothesis, with provenance and leakage guarantees. Stage 4 of /fe, also usable standalone.
argument-hint: <workspace slug>
---

# /fe-features — Feature Space

Goal: convert every SUPPORTED (and promising WEAK) sub-hypothesis into concrete,
named, leakage-safe features with SQL that has actually been executed against
`data/tables/*.parquet`.

## Inputs to load first
`02_hypotheses.md`, `recall.md`, relevant `brain/features/*.md` (they contain
tested SQL templates — start from them, don't retype from memory),
`knowledge/schemas/*.md` for exact column names.

## Naming convention
`{entity}_{measure}_{window}` — e.g. `card_txn_cnt_1h`, `merch_decline_ratio_24h`,
`token_age_days`. Entities: `card` (pan_token), `acct`, `merch`, `token`, `mcc`.
Flags read as booleans: `first_time_merchant`, `speed_infeasible_flag`.

## Procedure

1. For each sub-hypothesis, spec its features (typically 1-4). Reuse brain SQL
   templates wherever recall matched; adapt windows/entities as the hypothesis
   requires; write NEW SQL only for recall gaps.
2. Write ONE duckdb SQL file per feature GROUP (one group per main hypothesis is
   a good default) in `workspaces/<slug>/features/`. Each file must:
   - anchor on `authorization` (auth_id spine),
   - use window functions with the current row excluded, or joins constrained
     by timestamps, so it is point-in-time-safe by construction,
   - run standalone via `python tools/run_feature_sql.py <file>` (which
     registers all parquet tables as views and executes the file).
3. **Execute every file.** Fix until it runs. Then sanity-check output:
   row count == authorization rows (or documented subset), null rates sensible,
   and a label-contrast (mean for fraud vs legit via fraud join) showing the
   expected direction. Record the numbers.
4. Compile the feature dictionary.

## Output — `workspaces/<slug>/03_features.md`

```markdown
# Feature Space: <title>

## Summary
N features | reused: a, adapted: b, new: c | all SQL executed ✅

## Feature dictionary
| feature | sub-hyp | entity | window | source tables | provenance | leakage guarantee | fraud/legit contrast |

## Per-feature notes
### card_txn_cnt_1h   [REUSED feat-velocity-windows]
- Definition: ...
- SQL: features/h1_velocity.sql
- Validation: 1,296,675 rows, 0% null, fraud mean 3.2 vs legit 0.4 ✅
- Notes/gotchas: ...
```

## Rules
- No feature ships unexecuted. "Should work" is not a state.
- Every feature names its leakage guarantee explicitly (which timestamp bound
  protects it, citing ti-label-maturity for anything touching the fraud table).
- Features from REJECTED sub-hypotheses: don't build them; note the skip.
- Prefer few strong, explainable features over long tails of variants —
  scientists must be able to defend each one to model-risk review.
