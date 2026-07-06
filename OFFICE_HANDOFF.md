# OFFICE HANDOFF — Agentic Feature Engineering Platform

**Read this first, in full.** You (office Claude Code) are inheriting a working
platform that was built and validated on a public demo dataset. Your job in the
office is to point it at the REAL Visa knowledge (schemas, samples, business
sheet) and run it for data scientists. This document explains what exists, why
each piece exists, what to change for production, and how to run it. Nothing here
is aspirational — every tool described has been executed and committed.

---

## 0. TL;DR of what this is

A data scientist brings a **problem statement** (e.g. "build features for
real-time token account-takeover", "friendly fraud detection"). The platform
produces, as version-controlled markdown + SQL/PySpark:

1. **Understanding Space** — what was understood: target, decision-time class,
   which time windows are legal, column shortlist, assumptions, open questions.
2. **Hypothesis Space** — main hypotheses → sub-hypotheses, each with a temporal
   class and a ready-to-run check query.
3. **Feature Space** — named, leakage-safe feature *specs* in both SQL (demo) and
   PySpark (production). Generation only — no execution required.
4. **Validation** (separate, optional) — runs the checks/SQL where data exists,
   attaches measured lift + AUC.
5. **Compounding brain** — everything learned (patterns, dead ends, and which of
   the 1000+ columns matter per problem type) is distilled into a git-versioned
   memory that every future problem recalls first, so the platform gets cheaper
   and smarter with each problem.

The agent (you) IS the runtime. Git is the database. There is no server.

---

## 1. Mental model — the five layers

```
  problem statement
        │
        ▼
  ┌─────────────────────────────────────────────────────────────┐
  │ PIPELINE  (.claude/skills/)  — 7 skills you invoke           │
  │   /fe → recall → understand → hypothesize → features         │
  │        → (validate) → learn                                  │
  └─────────────────────────────────────────────────────────────┘
        │ reads                              │ writes
        ▼                                    ▼
  ┌──────────────────────┐         ┌───────────────────────────┐
  │ KNOWLEDGE            │         │ BRAIN (git-versioned)      │
  │ knowledge/          │         │ brain/                     │
  │  business_terms.csv  │◄────┐   │  INDEX.md (generated)      │
  │   → catalog.db (FTS) │     │   │  problems/ hypotheses/     │
  │  temporal_framework  │     │   │  features/ column-packs/   │
  │  schemas/ samples/   │     │   │  table-insights/           │
  │  business_mapping    │     │   └───────────────────────────┘
  └──────────────────────┘     │              │
        │                      └── recall ────┘
        ▼
  ┌──────────────────────┐
  │ DATA (optional)      │  demo parquet; in office = your real tables
  │ data/tables/*.parquet│  via the execution adapter (see §6)
  └──────────────────────┘
        │
        ▼
  ┌──────────────────────┐
  │ TOOLS (tools/)       │  catalog.py · run_feature_sql.py · lint_brain.py
  └──────────────────────┘
```

The design rule that drives everything: **the agent must never need to READ a
1000-column schema, never TRUST itself to do brain bookkeeping, and never ASSUME
the executor.** Hence: catalog search instead of schema reading, a linter that
generates the brain index, and a generation/validation split.

---

## 2. Directory map (what every path is for)

| path | purpose | change in office? |
|---|---|---|
| `.claude/skills/fe/` | orchestrator — runs the whole pipeline | no |
| `.claude/skills/fe-recall/` | mine the brain before thinking | no |
| `.claude/skills/fe-understand/` | Understanding Space + temporal design + catalog column discovery | no |
| `.claude/skills/fe-hypothesize/` | Hypothesis Space with check queries | no |
| `.claude/skills/fe-features/` | Feature Space — SQL + PySpark specs, generation only | no |
| `.claude/skills/fe-validate/` | execute + measure (lift/AUC) where data exists | no (logic); the executor it calls is swappable |
| `.claude/skills/fe-learn/` | compound results back into the brain, commit | no |
| `knowledge/business_terms.csv` | **the business sheet** — column → meaning. THE thing you replace with the real one | **YES — replace** |
| `knowledge/catalog.db` | searchable index built from the sheet (gitignored) | rebuild after replacing sheet |
| `knowledge/temporal_framework.md` | decision-time classes + window taxonomy + point-in-time SQL/PySpark patterns | keep; extend if you have more temporal classes |
| `knowledge/schemas/*.md` | per-table human docs (demo tables) | replace/add with real table docs (optional; catalog is primary) |
| `knowledge/business_mapping.md` | join graph, grains, leakage rules | update join keys to real tables |
| `knowledge/samples/*.csv` | few-row samples per table | replace with real (de-identified) samples |
| `brain/` | the compounding memory (see §4) | keep — it carries the accumulated knowledge |
| `data/tables/*.parquet` | demo data only (gitignored) | not used in office; real data via adapter |
| `data/build_tables.py` | builds the demo dataset from a public Kaggle/HF source | ignore in office |
| `tools/catalog.py` | column search over the business sheet | no |
| `tools/run_feature_sql.py` | execute a feature SQL file, report nulls + lift + AUC (duckdb) | this is the demo executor; production executor is PySpark on your MLP (see §6) |
| `tools/lint_brain.py` | brain integrity + INDEX generation | no |
| `githooks/pre-commit` | runs the linter before every commit | re-enable once (see §3) |
| `workspaces/<slug>/` | one folder per problem; the scientist's deliverable | generated per problem |
| `CLAUDE.md` | the rules you must follow in this repo | READ IT |
| `docs/` | any extra design notes | — |

---

## 3. First-run checklist (office, one time)

```bash
# 1. Python deps (3.10+; 3.12 tested)
pip install pandas numpy duckdb pyarrow openpyxl

# 2. Re-enable the brain pre-commit hook (git config isn't cloned)
git config core.hooksPath githooks

# 3. Replace the business sheet with the REAL one, then build the catalog
#    (accepts knowledge/business_terms.csv OR knowledge/business_terms.xlsx;
#     xlsx wins if present. See §5 for the required columns.)
python tools/catalog.py build
python tools/catalog.py stats          # sanity: your real column counts

# 4. Verify the brain is intact
python tools/lint_brain.py             # expect: "brain ok: N entries..."

# 5. (Optional) update knowledge/business_mapping.md join keys + samples to
#    match the real tables.
```

You do NOT need `data/tables/*.parquet` in the office — that is demo-only.
Feature specs are generated without executing; validation happens on your MLP
layer (§6).

---

## 4. The brain — how the compounding memory works

Files in `brain/*/` each carry YAML frontmatter (`id, kind, tags, status,
source_problem, reused_by`). Kinds:

- **problems/** — solved (or designed) problem archetypes.
- **hypotheses/** — reusable causal patterns + the decomposition that worked.
- **features/** — feature families with tested SQL/PySpark templates.
- **column-packs/** — *which of the 1000+ columns matter for a problem type*,
  with ambiguity resolutions. This is the highest-value asset for wide tables:
  the first scientist to work a problem type curates the pack; the next recalls
  it instead of re-searching the catalog.
- **table-insights/** — data quirks and dead ends (`status: rejected`), so no one
  pays for the same discovery twice.

**Rules you must obey (also in CLAUDE.md):**
- `brain/INDEX.md` is **GENERATED**. Never hand-edit it. After any brain change:
  `python tools/lint_brain.py --write`.
- Validated knowledge is `status: proven`; knowledge-based-but-unmeasured is
  `candidate`; dead ends are `rejected`.
- When a stage reuses an entry, append the workspace slug to that entry's
  `reused_by:` and regenerate the index. Reuse counters reveal what's
  load-bearing.
- Cross-link entries with `[[id]]`. The linter verifies every link resolves.

Current brain contents (24 entries) already include two worked problems —
`prob-token-ato-realtime` (fully validated) and `prob-friendly-fraud-dispute`
(designed; blocked on a missing label) — plus their hypotheses, feature
families, column packs, and insights. Use them as templates.

---

## 5. Onboarding the REAL knowledge (the main office task)

### 5a. The business sheet → catalog
`tools/catalog.py` reads `knowledge/business_terms.csv` (or `.xlsx`). Required
columns (map your real sheet's columns to these headers):

| header | meaning | required |
|---|---|---|
| `table` | table name | yes |
| `column_name` | physical column name | yes |
| `dtype` | data type | recommended |
| `field_group` | logical grouping (amounts, verification, risk_scores…) | recommended (enables `group` browsing) |
| `description` | business meaning — **this is what search matches on** | yes |
| `search_terms` | extra synonyms to boost recall | optional but valuable |
| `pii` | Y/N — so features can avoid/curate PII | recommended |
| `availability` | `demo` or `prod_only` (or your own tiers) | optional |
| `demo_column` | mapping to a demo column if any | optional |

If your real sheet has different headers, either rename columns to the above, or
tell me and I'll adjust the small loader in `tools/catalog.py` (`load_sheet()` /
`FIELDS`). Then `python tools/catalog.py build`.

**How the agent uses it (the anti-context-overflow rule):** never read the whole
schema. Search by concept:
```bash
python tools/catalog.py search "cvv avs verification result" --table authorization -k 15
python tools/catalog.py show authorization.txn_amt
python tools/catalog.py group risk_scores
```
Only columns returned by the catalog (or present in a brain entry) may be used in
hypotheses/features. A "remembered" column that isn't in the catalog does not
exist.

### 5b. Join graph + leakage rules
Update `knowledge/business_mapping.md` so the join keys, grains, and
point-in-time rules match the real tables. The temporal framework
(`knowledge/temporal_framework.md`) is table-agnostic and can stay as-is.

### 5c. Samples
Drop a few de-identified rows per table into `knowledge/samples/`. The
Understanding stage reads these to ground itself in real values.

---

## 6. Execution / validation in the office (PySpark on your MLP)

The pipeline **generates** features without running them, so it works with zero
data access. When you want measured lift/AUC:

- **Demo executor (exists):** `tools/run_feature_sql.py` runs duckdb SQL against
  local parquet and prints null rates + fraud/legit lift + AUC. Useful for
  local experiments only.
- **Production executor (you wire this):** `fe-features` already emits PySpark
  forms (see `workspaces/*/features/*_spark.py` for the pattern — production
  column names, `Window.rangeBetween` point-in-time frames). In the office,
  `fe-validate` should submit these to your MLP layer against a governed sample
  and feed the returned numbers back into `03_features.md`. The doc format is the
  interface; the executor is swappable. If you want, I can write a thin
  `tools/mlp_adapter.py` stub with the exact functions to fill in
  (submit_query / fetch_sample / fetch_stats) — the pipeline calls that instead
  of duckdb.

**Non-negotiable leakage rules** (enforced by review, documented in the temporal
framework §6): real-time features use only data strictly before the event;
fraud/label history uses the report/resolution timestamp, not the event time;
leave the label-maturity gap (fraud ~45d; disputes ~120d).

---

## 7. How to run a problem (the actual workflow)

In a Claude Code session inside this repo, the scientist (or you on their behalf)
does:

```
/fe <the problem statement, or a path to a file containing it>
```

That orchestrates all stages. Or run stages individually:
`/fe-recall`, `/fe-understand`, `/fe-hypothesize`, `/fe-features`,
`/fe-validate`, `/fe-learn`.

What happens:
1. A `ws/<slug>` git branch + `workspaces/<slug>/` folder is created.
2. `recall.md` — what the brain already knows (and gaps).
3. `01_understanding.md` — ⛔ **pauses for the scientist to confirm** the
   temporal class and any ambiguous column choices.
4. `02_hypotheses.md` — hypotheses with check queries.
5. `03_features.md` + `features/*.sql` + `features/*_spark.py` — the deliverable.
6. `/fe-validate` (if data) — attaches lift/AUC.
7. `/fe-learn` — writes new brain entries, bumps reuse counters, regenerates
   INDEX, merges the branch, commits.

Two complete examples already in the repo to imitate:
- `workspaces/token-ato-realtime/` — REAL_TIME, fully validated (amount z-score
  AUC 0.86, etc.).
- `workspaces/friendly-fraud-dispute/` — OFFLINE, shows the system correctly
  surfacing a missing-label data gap and proposing the `dispute` table instead
  of faking a model.

---

## 8. Important honesty notes (don't get surprised)

- **Demo data is partly synthetic.** `data/build_tables.py` fabricates some
  fields from the fraud label (provisioning ATO pattern, CVV/AVS mismatch rates,
  `issuer_risk_score`). Lifts on those validate the machinery, not real signal —
  see the disclosure block in `workspaces/token-ato-realtime/03_features.md`.
  None of this matters in the office: you use real data.
- **`issuer_risk_score` is label-contaminated in demo only.** On real data it's a
  legitimate feature.
- **Windows console:** set `PYTHONIOENCODING=utf-8` when a tool prints duckdb
  tables (cp1252 issue). `"authorization"` is a reserved SQL word — always quote
  it (already handled in the tools; noted in `brain/table-insights/`).
- The demo `pointe77/credit-card-transaction` source and the 1000-column
  `business_terms.csv` are a MOCK of Visa's shape — realistic structure, not real
  values.

---

## 9. First things to do in the office (recommended order)

1. Run the §3 checklist; confirm `catalog.py stats` shows your real columns and
   `lint_brain.py` says the brain is ok.
2. Skim `CLAUDE.md`, `knowledge/temporal_framework.md`, and the two example
   workspaces — that's the whole method in ~20 minutes.
3. Update `business_mapping.md` join keys and drop in real samples.
4. Pick a live scientist problem and run `/fe`. At the Understanding checkpoint,
   have the scientist confirm the temporal class + column choices.
5. Wire `fe-validate` to the MLP layer (ask me for the `mlp_adapter.py` stub if
   useful), or validate manually and paste numbers back.
6. Always finish with `/fe-learn` so the brain compounds.

Everything is committed and reproducible. If any tool errors on the real sheet,
the most likely cause is a header-name mismatch in the business sheet — see §5a.
