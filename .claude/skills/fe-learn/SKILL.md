---
name: fe-learn
description: Compound a finished (or partially finished) workspace back into the brain — new hypothesis patterns, feature families, table insights, problem archetype, reuse counters — and git-commit. Stage 5 of /fe, also usable standalone after a scientist iterates.
argument-hint: <workspace slug>
---

# /fe-learn — compounding layer

Goal: make the NEXT problem cheaper. Distill what this workspace learned into
the brain, so recall finds it. This is what turns the pipeline from a tool into
a compounding system.

## Procedure

1. Read the workspace (`00`–`03` docs + `recall.md`).
2. **Harvest candidates:**
   - NEW/ADAPTED hypotheses → `brain/hypotheses/` — status `proven` only if
     fe-validate measured SUPPORTED; otherwise `candidate` (knowledge-based)
   - NEW feature families → `brain/features/` — same rule: `proven` requires a
     measured validation; unmeasured specs are `candidate`
     (a family = the pattern, not one instance; parameterize entity/window)
   - the **column shortlist that survived the problem** → `brain/column-packs/
     pack-<problem-type>.md`: table.column list with roles and the
     ambiguity-resolutions made (e.g. "use txn_amt, NOT cardhldr_bill_amt, for
     spend features"). This is the entry that makes 1000-column tables cheap
     for the next scientist.
   - REJECTED hypotheses/dead ends → record inside the problem file's
     "what didn't work" section — this is anti-waste knowledge
   - data quirks discovered while running SQL → `brain/table-insights/`
   - the problem itself → `brain/problems/<slug>.md`: archetype, target rule,
     temporal design chosen, final hypothesis tree (one line each), features
     shipped, what didn't work, scientist feedback if any
3. **Dedup check:** before writing an entry, re-scan `brain/INDEX.md` — if an
   entry already covers ≥80% of it, UPDATE that entry (add nuance, new gotcha)
   instead of creating a near-duplicate. The brain's value is density, not bulk.
4. **Update reuse counters:** every brain entry the workspace REUSED/ADAPTED
   gets this workspace's slug appended to `reused_by:` in its frontmatter, and
   its `reused: N` bumped in INDEX.md. High-reuse entries are the platform's
   crown jewels; entries never reused after many problems are pruning candidates.
5. **Update `brain/INDEX.md`** — one line per new entry, under the right section.
6. **Merge & commit:** if on a `ws/<slug>` branch, merge to main first
   (resolve INDEX.md conflicts by regenerating it). Then
   `git add brain workspaces/<slug> && git commit` with message
   `brain: learn from <slug> (+X hypotheses, +Y features, +Z insights)`.

## Entry format (all brain entries)

```markdown
---
id: <kind-prefix>-<kebab-name>      # hyp- / feat- / ti- / prob-
kind: hypothesis | feature-family | table-insight | problem
tags: [ ... ]                        # match the vocabulary already in INDEX.md
tables: [ ... ]
fraud_types: [ ... ]                 # where applicable
status: proven | candidate | rejected
source_problem: <slug>
reused_by: []
---
# <one-line claim in plain language>
<body: why it works, decomposition/SQL that worked, gotchas>
<link related entries with [[id]]>
```

## Rules
- Generalize before saving: strip problem-specific constants into parameters.
- Never save an unvalidated feature as `proven` — use `candidate`.
- Rejected knowledge is saved with status `rejected` and WHY — the whole point
  is that nobody pays for that discovery twice.
