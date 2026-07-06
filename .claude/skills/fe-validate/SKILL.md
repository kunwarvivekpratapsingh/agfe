---
name: fe-validate
description: Execute and measure a workspace's check queries and feature SQL against available data — upgrade hypothesis verdicts (EXPECTED→SUPPORTED/REJECTED) and feature statuses (DRAFT→VALIDATED/FAILED) with measured lift and AUC. The execution half of the pipeline, separated from generation so /fe-features can run with zero data access.
argument-hint: <workspace slug>
---

# /fe-validate — measurement stage

Goal: replace knowledge-based priors with measured numbers wherever data
exists. Generation (/fe-features) never runs anything; this skill runs
everything it can and updates the workspace docs in place.

## Preconditions
- `data/tables/*.parquet` exists (demo) — rebuild via `python data/build_tables.py`.
- Only SQL forms are runnable here. PySpark forms are validated in the
  scientist's environment; record them as `NOT_RUN_HERE (pyspark)`.

## Procedure

1. **Hypothesis checks:** for each sub-hypothesis in `02_hypotheses.md` with an
   SQL check query, run it (duckdb; remember `"authorization"` quoting).
   Upgrade the verdict in place:
   - `SUPPORTED` (clear separation) / `WEAK` (marginal) / `REJECTED` (none) —
     keep the measured numbers next to the verdict.
   - REJECTED evidence stays in the doc — dead ends are knowledge for fe-learn.
2. **Feature validation:** for each `features/*.sql`:
   `python tools/run_feature_sql.py <file> --contrast`
   Check: row count matches the spine (or documented subset), null rates
   sensible, contrast direction matches the spec's expected direction. Record
   lift AND AUC per feature.
3. **Update `03_features.md`:** statuses DRAFT → `VALIDATED (lift X, AUC Y)` or
   `FAILED (reason)`. A feature whose measured direction contradicts its
   expected direction is FAILED even if the SQL ran — wrong sign means wrong
   understanding, flag it loudly.
4. **Drop-list:** features with AUC < 0.52 and no hypothesis-critical role get
   `VALIDATED_WEAK` and a recommendation to drop.
5. Summarize: verdict changes, validated/failed/weak counts, anything that
   contradicts the brain (those go to fe-learn as entry updates).

## Statistical notes
- Lift (fraud-mean / legit-mean) is intuitive but outlier-dominated; AUC is the
  decision number. Report both.
- Contrasts here use full labeled data — fine for feature triage, but remind
  the scientist that final feature selection should re-check on a time-based
  holdout (this note is auto-included in the summary).

## Production note
In the scientist's environment this stage = running the generated PySpark on
the MLP layer against a governed sample, then feeding the same numbers back
into these docs. The doc format is the interface; the executor is swappable.
