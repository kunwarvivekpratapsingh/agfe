---
name: fe-understand
description: Build the Understanding Space for a problem statement — what we understood, target definition, temporal design, entities, columns discovered via the catalog, assumptions, and open questions for the scientist. Stage 2 of /fe, also usable standalone.
argument-hint: <workspace slug or problem statement>
---

# /fe-understand — Understanding Space

Goal: show the scientist, in their language, exactly what the system understood
— BEFORE any hypothesis or feature work. This is the contract for the rest of
the pipeline. A wrong understanding poisons everything downstream.

## Inputs to load first
1. `workspaces/<slug>/00_problem.md` and `recall.md`
2. `knowledge/business_mapping.md` (join graph, grains, leakage rules)
3. `knowledge/temporal_framework.md` (decision-time classes, window taxonomy)
4. Table samples in `knowledge/samples/*.csv` for the tables in scope (read a
   few rows — real values beat imagined ones)

## Column discovery protocol — NEVER read full schemas

Production tables have 1000+ columns; whole-schema reading is forbidden.
Instead:

1. Extract the concepts the problem touches (e.g. "CVV", "wallet token",
   "cross-border", "chargeback").
2. For each concept: `python tools/catalog.py search "<concept terms>" [--table X]`
3. Collect the returned columns into a **column shortlist** with their business
   meanings. Check recall.md first — a matching brain column-pack pre-empts
   most searches.
4. Ambiguity rule: when search returns near-duplicates (four amount fields,
   twelve risk scores), pick using the catalog description (e.g. "PRIMARY
   amount for spend features"), note the alternatives, and put the choice in
   front of the scientist as an open question with your default.
5. You may only reference columns that appeared in a catalog result or an
   existing brain entry. A column you "remember" but cannot find in the catalog
   does not exist.

## Output — `workspaces/<slug>/01_understanding.md`

```markdown
# Understanding Space: <title>

## What we understood
<2-3 paragraphs restating the problem in precise modeling terms>

## Prediction target & decision point
- Unit of prediction: <e.g. one authorization at txn_ts>
- Target: <exact label rule + outcome window, e.g. "auth in fraud with
  fraud_rpt_ts within 45d">
- Decision moment: <when the score is consumed>

## Temporal design   (see knowledge/temporal_framework.md)
- Decision-time class: REAL_TIME | NEAR_TIME | OFFLINE | LABEL_DESIGN — <why,
  citing the problem statement's words>
- Data horizon rule: <exact as-of rule, e.g. "strictly < txn_ts">
- Past windows this problem needs: <burst / short / medium / long / recency —
  with reasoning>
- Future windows: <legal here? for label only? for OFFLINE features? cite the
  framework section>
- Label maturity handling: <cutoffs>

## Scope
| dimension | in scope | out of scope | why |

## Tables & column shortlist
| table | role | key columns (from catalog) | ambiguities noted |

## From the brain (recall highlights)
<3-5 items that most shape this problem, incl. any column-pack used>

## Assumptions we are making
- A1: <assumption + consequence if wrong>

## Open questions for you
- Q1: <question + the default we'll use if unanswered>
  (always include: temporal-class confirmation if inferred, and any
  ambiguous-column choices)
```

## Rules
- Every assumption states what breaks if it's wrong.
- Every open question carries a default so the pipeline can proceed
  non-interactively.
- The temporal design section is MANDATORY — no downstream stage may choose a
  window class that isn't licensed here.
- End by presenting "What we understood" + temporal design + open questions to
  the scientist for confirmation (skip the pause only in non-interactive runs).
