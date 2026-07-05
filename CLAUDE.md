# Agentic Feature Engineering Platform

Feature-engineering copilot for a fraud-detection data science team (Visa-style
payment data). A scientist brings a problem statement; the pipeline produces an
Understanding Space → Hypothesis Space → Feature Space, and compounds everything
learned into a git-versioned brain.

## Layout

| path | what |
|---|---|
| `.claude/skills/fe*` | the pipeline: `/fe` (full run), `/fe-recall`, `/fe-understand`, `/fe-hypothesize`, `/fe-features`, `/fe-learn` |
| `brain/` | compounding memory: INDEX.md + problems/ hypotheses/ features/ table-insights/ |
| `knowledge/` | ground truth about the data: schemas/, business_mapping.md, samples/ |
| `data/tables/*.parquet` | the 8 tables (gitignored; rebuild with `python data/build_tables.py`) |
| `workspaces/<slug>/` | one directory per problem statement (00_problem → 03_features + features/*.sql) |
| `tools/run_feature_sql.py` | executes a feature SQL file against the parquet tables, prints validation + fraud/legit contrast |

## The data (see knowledge/ for detail)

Core: `pre_auth`, `authorization` (spine), `clearing_settlement`, `provisioning`,
`fraud` (labels). Reference: `ref_card_account`, `ref_merchant`, `ref_mcc`.
Labels live ONLY in `fraud`; join on auth_id. ~1.3M auths, 2019-01→2020-06,
fraud base rate ≈0.45% of approved.

## Iron rules (apply to ALL work in this repo)

1. **Brain first.** Read `brain/INDEX.md` before generating hypotheses or
   features. Mark provenance: REUSED / ADAPTED / NEW. Cheap recall beats
   expensive reinvention.
2. **Point-in-time.** A feature for a txn at `txn_ts` may only see data
   timestamped strictly earlier; fraud history is only knowable via `report_ts`.
3. **Validate on real data.** duckdb over `data/tables/` — evidence checks for
   sub-hypotheses, executed SQL for features. Nothing ships unexecuted.
4. **Compound.** Finished work goes back into the brain via `/fe-learn`,
   including rejected hypotheses (dead ends are knowledge). Commit the brain.

## Environment

Windows. Python 3.12 with pandas/numpy/duckdb/pyarrow. Set
`PYTHONIOENCODING=utf-8` when printing duckdb tables (cp1252 console).
