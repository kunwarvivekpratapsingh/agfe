---
name: fe-hypothesize
description: Build the Hypothesis Space — main hypotheses deduced from the Understanding Space, each decomposed into testable sub-hypotheses with temporal class and expected evidence. Stage 3 of /fe, also usable standalone. Generation-only; measurement belongs to /fe-validate.
argument-hint: <workspace slug>
---

# /fe-hypothesize — Hypothesis Space

Goal: turn the confirmed Understanding Space into a tree:
**main hypotheses → sub-hypotheses → (next stage: features)**. Each
sub-hypothesis is a single observable claim, named to columns that exist
(catalog-verified), tagged with its temporal class, and paired with a
ready-to-run check query — whether or not data is available right now.

## Inputs to load first
`01_understanding.md` (temporal design is binding), `recall.md`,
`knowledge/business_mapping.md`, `knowledge/temporal_framework.md`.

## Procedure

1. **Draft main hypotheses (H1..Hn, aim 3-6).** A main hypothesis is a causal
   story about WHY the target behavior differs from normal. Sources, in
   priority order:
   a. brain hypotheses from recall (REUSED/ADAPTED)
   b. the fraud-type playbook in business_mapping.md
   c. genuinely new reasoning for the recall gaps (NEW)
2. **Decompose into sub-hypotheses (H1.1, H1.2…, 2-5 each).** Requirements per
   sub-hypothesis:
   - one OBSERVABLE claim naming table.column signals (catalog-verified only)
   - a **temporal class** from the framework (burst / short / medium / long /
     recency / ratio / future-outcome) — and it must be licensed by the
     Understanding Space's temporal design. A claim needing an illegal window
     (e.g. future data in REAL_TIME) gets re-expressed or moved to label design.
   - an **expected-evidence statement**: what a check should show if true
3. **Attach a check query** to every sub-hypothesis: a short SQL (demo tables)
   or PySpark (prod columns) snippet computing the signal contrast. Do NOT run
   it here — /fe-validate owns execution. Verdict field starts as:
   - `EXPECTED_STRONG` / `EXPECTED_MODERATE` — knowledge-based prior, with the
     source (brain entry, playbook, reasoning)
   - after /fe-validate runs, these upgrade to `SUPPORTED` / `WEAK` /
     `REJECTED` with measured numbers
4. **Rank** main hypotheses by (prior strength × expected feature value × data
   availability — prod_only columns lower the rank until confirmed to exist in
   the scientist's extract).

## Output — `workspaces/<slug>/02_hypotheses.md`

```markdown
# Hypothesis Space: <title>

## Tree overview
H1 <name> [provenance] — prior summary
  H1.1 <claim> [temporal: burst-ratio] — EXPECTED_STRONG (brain: hyp-xxx)
  ...

## H1: <name>   [REUSED hyp-xxx | ADAPTED hyp-xxx | NEW]
**Story:** <why this behavior should exist>
**Grounded in:** <tables/columns> | **Fraud types:** <which>

### H1.1 <claim>
- Observable: <exact table.column signal>
- Temporal class: <from framework> — licensed by: <understanding section ref>
- Expected evidence: <what a check should show if true>
- Verdict: EXPECTED_STRONG | EXPECTED_MODERATE   (→ upgraded by /fe-validate)
- Check query: ```sql/python ...```
- Feature direction: <what features this licenses, for the next stage>
```

## Rules
- Every sub-hypothesis MUST carry a temporal class and a check query — no
  unexaminable claims.
- If you can't decompose a hypothesis into observables, it's not a hypothesis,
  it's a slogan — rewrite it.
- Columns must come from the catalog or brain entries. No remembered columns.
- Knowledge-based verdicts must cite their source; "seems likely" is not a
  source.
