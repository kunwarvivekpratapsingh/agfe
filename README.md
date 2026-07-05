# Agentic Feature Engineering Platform

A Claude-Code-native system that takes a data scientist's **problem statement**
and produces, on real payment-style data:

1. **Understanding Space** — what the system understood: target, decision point,
   scope, tables, assumptions, open questions (with defaults).
2. **Hypothesis Space** — main hypotheses → testable sub-hypotheses, each
   **evidence-checked with duckdb against the actual tables** (lift numbers, not vibes).
3. **Feature Space** — named, leakage-safe features with **executed** SQL and
   fraud/legit contrasts.
4. **Compounding brain** — everything learned (including dead ends) is distilled
   into a git-versioned memory that every future problem recalls first.

Built entirely with Claude Skills + file tools. No services, no framework — the
agent IS the pipeline; git is the brain's storage layer.

## Quick start

```
# 1. Rebuild the data (one-time; raw csv + parquet are gitignored)
python data/build_tables.py           # needs data/raw/credit_card_transaction_train.csv

# 2. In Claude Code, from this directory:
/fe We are seeing a spike in card-present counterfeit fraud at fuel stations.
    Build features for a real-time model.
```

The pipeline creates `workspaces/<slug>/` with `00_problem.md` →
`01_understanding.md` (⛔ pauses for your confirmation) → `02_hypotheses.md` →
`03_features.md` + executable `features/*.sql`, then commits new knowledge to
`brain/`.

Individual stages: `/fe-recall`, `/fe-understand`, `/fe-hypothesize`,
`/fe-features`, `/fe-learn`.

## The data

Sparkov simulated card transactions (1.29M rows, Apache-2.0, via
[Hugging Face](https://huggingface.co/datasets/pointe77/credit-card-transaction)),
reshaped into a Visa-style relational model:

| core table | rows | grain |
|---|---|---|
| pre_auth | 180K | pre-authorization hold |
| authorization | 1.30M | auth attempt (spine) |
| clearing_settlement | 1.25M | cleared transaction |
| provisioning | 709 | wallet token provisioning event |
| fraud | 5.6K | confirmed fraud report (labels) |

Plus `ref_card_account`, `ref_merchant`, `ref_mcc`. Fields the public dataset
lacks (auth decisions, AVS/CVV, token provisioning, clearing lag, report lag)
are seeded-deterministic simulations — including a planted wallet-ATO pattern
(RE_PROVISION with weak ID verification shortly before fraud).

Schemas: `knowledge/schemas/` · join graph + leakage rules: `knowledge/business_mapping.md`.

## The compounding brain (`brain/`)

- `INDEX.md` — one line per entry; every stage reads it first.
- `hypotheses/` `features/` `table-insights/` `problems/` — one markdown file
  per piece of knowledge, YAML frontmatter (tags, status, `reused_by`),
  `[[wiki-links]]` between entries.
- `/fe-learn` writes new entries, **updates rather than duplicates**, bumps
  reuse counters, records rejected ideas (status `rejected`) so dead ends are
  never paid for twice, and commits.

A worked example is included: `workspaces/token-ato-realtime/` — where the brain
correctly predicted the provisioning attack path (26x lift), the amount z-score
family delivered 54x, and "token age at spend" was rejected on evidence and
recorded as a dead end.

## Repo map

```
.claude/skills/fe*          the pipeline (6 skills)
brain/                      compounding memory (git-versioned)
knowledge/                  schemas, business mapping, table samples
data/build_tables.py        raw csv -> 8 parquet tables
tools/run_feature_sql.py    execute feature SQL + null rates + fraud/legit lift
workspaces/                 one folder per problem statement
```
