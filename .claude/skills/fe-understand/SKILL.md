---
name: fe-understand
description: Build the Understanding Space for a problem statement — what we understood, target definition, entities, tables in scope, assumptions, and open questions for the scientist. Stage 2 of /fe, also usable standalone.
argument-hint: <workspace slug or problem statement>
---

# /fe-understand — Understanding Space

Goal: show the scientist, in their language, exactly what the system understood
— BEFORE any hypothesis or feature work. This is the contract for the rest of
the pipeline. A wrong understanding poisons everything downstream.

## Inputs to load first
1. `workspaces/<slug>/00_problem.md` and `recall.md`
2. `knowledge/business_mapping.md`
3. `knowledge/schemas/*.md` for every table the problem touches
4. If scope is ambiguous, profile the real data (duckdb over
   `data/tables/*.parquet`) — e.g. date coverage, fraud-type counts — rather
   than assuming.

## Output — `workspaces/<slug>/01_understanding.md`

```markdown
# Understanding Space: <title>

## What we understood
<2-3 paragraphs restating the problem in precise modeling terms. No jargon the
scientist didn't use without defining it.>

## Prediction target & decision point
- Unit of prediction: <e.g. one authorization at txn_ts>
- Target: <exact label rule, e.g. auth_id ∈ fraud, restricted to fraud_type X>
- Decision moment: <when the score is consumed → what data is available then>
- Label maturity handling: <cutoffs, citing ti-label-maturity if applicable>

## Scope
| dimension | in scope | out of scope | why |
(channels, fraud types, date range, population filters)

## Tables in scope
| table | role in this problem | grain used |

## From the brain (recall highlights)
<the 3-5 recall items that most shape this problem>

## Assumptions we are making
- A1: <assumption + consequence if wrong>

## Open questions for you
- Q1: <question + the default we'll use if unanswered>
```

## Rules
- Every assumption must state what breaks if it's wrong.
- Every open question must carry a default so the pipeline can proceed
  non-interactively.
- End by presenting the "What we understood" section and the open questions to
  the scientist for confirmation (skip the pause only in non-interactive runs).
