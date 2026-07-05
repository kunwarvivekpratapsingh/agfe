---
name: fe-hypothesize
description: Build the Hypothesis Space — main hypotheses deduced from the Understanding Space, each decomposed into testable sub-hypotheses with duckdb evidence checks against the real tables. Stage 3 of /fe, also usable standalone.
argument-hint: <workspace slug>
---

# /fe-hypothesize — Hypothesis Space

Goal: turn the confirmed Understanding Space into a tree:
**main hypotheses → sub-hypotheses → (next stage: features)**, with each
sub-hypothesis checked against the actual data before it earns features.

## Inputs to load first
`01_understanding.md`, `recall.md`, `knowledge/business_mapping.md`.

## Procedure

1. **Draft main hypotheses (H1..Hn, aim 3-6).** A main hypothesis is a causal
   story about WHY the target behavior differs from normal (e.g. "fraudsters
   monetize fast → bursts"). Sources, in priority order:
   a. brain hypotheses from recall (REUSED/ADAPTED)
   b. fraud-type playbook in business_mapping.md
   c. genuinely new reasoning for the recall gaps (NEW)
2. **Decompose each into sub-hypotheses (H1.1, H1.2…).** A sub-hypothesis is a
   single OBSERVABLE claim naming the table(s) and column(s) that would show it.
   Bad: "behavior is anomalous". Good: "fraud txns' amount z-score vs the card's
   trailing 30d distribution is higher than legit txns'".
3. **Evidence-check every sub-hypothesis** with a quick duckdb query over
   `data/tables/*.parquet` (join fraud on auth_id for labels; this is offline
   analysis so using labels here is fine). Compute a simple lift: mean/rate of
   the signal for fraud vs legit. Verdict:
   - `SUPPORTED` (clear separation) / `WEAK` (marginal) / `REJECTED` (none)
   - REJECTED sub-hypotheses keep their evidence in the doc and are reported to
     fe-learn — dead ends are knowledge.
4. **Rank** main hypotheses by (evidence strength × expected feature value ×
   data availability).

## Output — `workspaces/<slug>/02_hypotheses.md`

```markdown
# Hypothesis Space: <title>

## Tree overview
H1 <name> [provenance] — verdict summary
  H1.1 <claim> — SUPPORTED (lift 4.2x)
  H1.2 <claim> — REJECTED (no separation)
...

## H1: <name>   [REUSED hyp-xxx | ADAPTED hyp-xxx | NEW]
**Story:** <why this behavior should exist>
**Grounded in:** <tables/columns> | **Fraud types:** <which>

### H1.1 <claim>
- Observable: <exact table.column signal>
- Evidence: <query summary + numbers, e.g. "fraud mean 6.1 vs legit 1.4">
- Verdict: SUPPORTED / WEAK / REJECTED
- Feature direction: <what features this licenses, for the next stage>
```

## Rules
- Every sub-hypothesis MUST have an evidence check — no unexamined claims.
- Evidence queries must be point-in-time-honest where they mimic features
  (window functions excluding the current row), but simple label-vs-signal
  contrasts are acceptable at this stage.
- 2-5 sub-hypotheses per main hypothesis. If you can't decompose it into
  observables, it's not a hypothesis, it's a slogan — rewrite it.
