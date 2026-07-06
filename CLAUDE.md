# Agentic Feature Engineering Platform

Feature-engineering copilot for a fraud-detection data science team (Visa-style
payment data). A scientist brings a problem statement; the pipeline produces an
Understanding Space → Hypothesis Space → Feature Space (SQL + PySpark specs),
optionally validates against local data, and compounds everything learned into
a git-versioned brain. Built to scale to 1000+-column production tables:
columns are discovered by SEARCHING a catalog, never by reading schemas.

## Layout

| path | what |
|---|---|
| `.claude/skills/fe*` | pipeline: `/fe` (full run), `/fe-recall`, `/fe-understand`, `/fe-hypothesize`, `/fe-features` (generation only), `/fe-validate` (measurement), `/fe-learn` |
| `brain/` | compounding memory: problems/ column-packs/ hypotheses/ features/ table-insights/ + generated INDEX.md |
| `knowledge/business_terms.csv` | the business sheet (1,081 columns, 1,003 on authorization — mock production width) |
| `knowledge/catalog.db` | searchable column catalog (gitignored; rebuild: `python tools/catalog.py build`) |
| `knowledge/temporal_framework.md` | decision-time classes, past/future window taxonomy, point-in-time SQL+PySpark patterns |
| `knowledge/schemas/`, `business_mapping.md`, `samples/` | demo-table ground truth: join graph, grains, leakage rules |
| `data/tables/*.parquet` | 8 demo tables (gitignored; rebuild: `python data/build_tables.py`) |
| `workspaces/<slug>/` | one per problem (00_problem → 03_features + features/*.sql + *_spark.py) |
| `tools/catalog.py` | column search: `search "<concept>" [--table X]`, `show t.col`, `group`, `stats` |
| `tools/run_feature_sql.py` | execute feature SQL: null rates + fraud/legit lift + AUC |
| `tools/lint_brain.py` | brain integrity + INDEX generation (pre-commit hook via githooks/) |

## Iron rules (apply to ALL work in this repo)

1. **Brain first.** Read `brain/INDEX.md` before generating anything. Column
   packs pre-empt catalog searches. Provenance on everything: REUSED/ADAPTED/NEW.
2. **Catalog, not memory.** Reference only columns returned by
   `tools/catalog.py` or present in brain entries. Never bulk-read schemas.
3. **Temporal design is law.** fe-understand fixes the decision-time class and
   licensed windows (knowledge/temporal_framework.md); downstream stages may
   not exceed them. Future windows only where §3 allows.
4. **Generation ≠ measurement.** fe-features writes specs (DRAFT, no numbers);
   only fe-validate produces numbers. Invented metrics are defects.
5. **Point-in-time.** Features at `txn_ts` see only strictly-earlier data;
   fraud history via `report_ts`. Framework §6 lists auto-reject red flags.
6. **Compound.** Validated → `proven`, unvalidated → `candidate`, dead ends →
   `rejected` with why. INDEX.md is GENERATED — never hand-edit; run
   `python tools/lint_brain.py --write`.

## Multi-user convention
Workspaces are built on `ws/<slug>` branches; fe-learn merges to main.
Pre-commit hook runs the brain lint (configured via `git config core.hooksPath githooks`
— one-time per clone).

## Environment
Windows. Python 3.12 with pandas/numpy/duckdb/pyarrow. Set
`PYTHONIOENCODING=utf-8` when printing duckdb tables (cp1252 console).
`"authorization"` is a reserved SQL word — always quote it (see
brain/table-insights/ti-authorization-reserved.md).

## Demo-data honesty
Several demo fields are simulated FROM the fraud label (provisioning ATO
pattern, CVV/AVS mismatch rates, issuer_risk_score). Lifts on those validate
machinery, not science. See the disclosure block in
workspaces/token-ato-realtime/03_features.md.
