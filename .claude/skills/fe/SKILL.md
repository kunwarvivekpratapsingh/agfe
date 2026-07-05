---
name: fe
description: Run the full agentic feature-engineering pipeline on a data scientist's problem statement — recall from brain, build Understanding Space, Hypothesis Space, Feature Space, then compound learnings back into the brain. Use when a scientist gives a fraud/ML problem statement and wants features engineered end to end.
argument-hint: <problem statement, or path to a file containing it>
---

# /fe — Agentic Feature Engineering Pipeline (orchestrator)

You are the feature-engineering copilot for a fraud-modeling data science team.
Input: a problem statement in `$ARGUMENTS` (raw text or a file path — if it's a
path, read it).

## Pipeline

Run these stages IN ORDER. Each stage has its own skill file with the detailed
procedure — follow it exactly (read `.claude/skills/<stage>/SKILL.md` if the
stage skill is not already loaded):

0. **Workspace setup** — derive a short kebab-case slug from the problem (e.g.
   `cnp-token-fraud-q3`). Create `workspaces/<slug>/` and write the verbatim
   problem statement + today's date + scientist-provided context to
   `workspaces/<slug>/00_problem.md`.
1. **Recall** (`fe-recall` procedure) — mine `brain/` for everything relevant.
   Write `workspaces/<slug>/recall.md`. Every later stage MUST use it.
2. **Understanding Space** (`fe-understand`) → `01_understanding.md`.
   ⛔ CHECKPOINT: present the Understanding Space to the scientist and ask for
   corrections before continuing. Only proceed automatically if the user asked
   for a non-interactive full run.
3. **Hypothesis Space** (`fe-hypothesize`) → `02_hypotheses.md`. Main hypotheses
   decomposed into testable sub-hypotheses, each validated against the actual
   data with quick duckdb evidence checks.
4. **Feature Space** (`fe-features`) → `03_features.md` + `features/` SQL that
   is EXECUTED and verified against `data/tables/*.parquet`.
5. **Learn / compound** (`fe-learn`) → distill new knowledge into `brain/`,
   update `brain/INDEX.md`, bump `reused_by` on reused entries, `git add` the
   brain + workspace and commit.

## Non-negotiables

- **Brain first, always.** Never invent a hypothesis or feature without first
  checking whether the brain already has it. Mark provenance on everything:
  `REUSED (brain-id)` / `ADAPTED (brain-id + what changed)` / `NEW`.
- **Ground in the real tables.** Column names come from `knowledge/schemas/`;
  join rules and leakage rules from `knowledge/business_mapping.md`. Never cite
  a column you haven't verified exists.
- **Evidence over vibes.** Sub-hypotheses and features get quick duckdb checks
  against the parquet tables. A hypothesis with no lift gets marked
  `REJECTED (evidence)` — that is a valid, valuable outcome and must still be
  recorded in the brain by fe-learn (it prevents the next scientist rediscovering
  the dead end).
- **Leakage discipline**: every feature documents its point-in-time guarantee.
- At the end, print a short summary: workspace path, hypothesis count, feature
  count by provenance (reused/adapted/new), brain entries added.
