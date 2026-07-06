---
name: fe-features
description: Build the Feature Space — concrete feature specs for every sub-hypothesis, each with window class, leakage guarantee, and BOTH SQL and PySpark forms. Generation and suggestion ONLY — execution/validation belongs to /fe-validate. Stage 4 of /fe, also usable standalone.
argument-hint: <workspace slug>
---

# /fe-features — Feature Space (generation only)

Goal: convert every promising sub-hypothesis into concrete, named, leakage-safe
feature SPECS a scientist can take straight into their environment. This skill
designs and writes queries; it never executes them — that separation lets the
pipeline run with zero data access (the normal production mode).

## Inputs to load first
`02_hypotheses.md`, `01_understanding.md` (temporal design is binding),
`recall.md`, relevant `brain/features/*.md` (tested templates — start from
them), `knowledge/temporal_framework.md` §5 for the point-in-time patterns.

## Naming convention
`{entity}_{measure}_{window}` — `card_txn_cnt_1h`, `card_amt_z_30d`,
`merch_decline_ratio_24h`, `hours_since_last_prov`. Ratio features:
`{entity}_{measure}_{short}_vs_{long}`. Flags read as booleans.

## Procedure

1. For each sub-hypothesis with verdict EXPECTED_* or SUPPORTED, spec 1-4
   features from the generation grid (framework §4): the licensed entity ×
   measure, 2-3 windows spanning one burst and one baseline, plus the
   short÷long ratio when a burst window exists. Profile features get a
   `history_depth` companion.
2. **Column check:** every column in every query must appear in the catalog
   (`tools/catalog.py show table.column`) or a brain entry. Demo-available
   columns get the SQL form against `data/tables/`; prod-only columns get the
   PySpark form only, flagged `prod_only`.
3. Write per main hypothesis:
   - `features/<hN>_<name>.sql` — duckdb form (demo-runnable; anchor on the
     `"authorization"` spine — keep the quotes, reserved word)
   - `features/<hN>_<name>_spark.py` — PySpark form using production column
     names from the catalog, following framework §5 patterns exactly
4. Every feature documents its **leakage guarantee**: which timestamp bound
   protects it, per the temporal design. Fraud-history features window on
   report_ts. Framework §6 red-flags are rejection criteria.
5. Compile the feature dictionary. All statuses start at `DRAFT` —
   /fe-validate upgrades to VALIDATED with measured numbers, or FAILED.

## Output — `workspaces/<slug>/03_features.md`

```markdown
# Feature Space: <title>

## Summary
N features | reused: a, adapted: b, new: c | status: DRAFT (awaiting /fe-validate)

## Feature dictionary
| feature | sub-hyp | entity | window class | windows | source columns (catalog) | provenance | leakage guarantee | status |

## Per-feature notes
### card_amt_sum_24h   [ADAPTED feat-velocity-windows] [temporal: burst]
- Definition: ...
- Expected direction: <higher/lower for target, and why>
- SQL: features/h3_velocity.sql | PySpark: features/h3_velocity_spark.py
- Leakage guarantee: window upper bound −1s excludes current row + same-second peers
- Status: DRAFT
```

## Rules
- Generation-only: do not execute anything here, do not fabricate lift/AUC
  numbers. Expected direction is a reasoned claim with a source, not a number.
- No feature ships against a column the catalog doesn't contain.
- Every feature's window class must be licensed by the temporal design.
- Prefer few strong, explainable features over long tails of variants —
  scientists must defend each one to model-risk review.
- If the scientist asked for a specific horizon ("short-term exposure",
  "long-run behavior change"), that instruction overrides default window picks
  — and gets recorded in the dictionary's window-class column.
