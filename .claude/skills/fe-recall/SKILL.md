---
name: fe-recall
description: Query the compounding brain for knowledge relevant to a problem statement — past problems, hypothesis patterns, feature families, table insights. Use standalone or as stage 1 of /fe.
argument-hint: <problem statement or workspace slug>
---

# /fe-recall — mine the brain

Goal: before ANY new thinking, surface what the platform already knows, so the
pipeline reuses proven pieces and only invents what is genuinely new.

## Procedure

1. Read `brain/INDEX.md` in full.
2. Extract signals from the problem statement: fraud types, channels (CP/CNP),
   entities (card, merchant, token…), tables named or implied, business goal.
3. Select candidate entries whose tags/hook match ANY signal. Be generous —
   recall is cheap, missed reuse is expensive.
4. Open each selected entry file and read it. Follow `[[wiki-links]]` one hop
   (a matched hypothesis pulls in its feature families and gotchas).
5. Check `brain/problems/` for similar past problem statements — if one is ≥70%
   similar, say so loudly: large parts of its workspace can be replayed.
6. Check `brain/column-packs/` — a pack matching this problem type is the
   single highest-value recall item: it replaces most catalog searching with a
   curated, already-validated column shortlist for this kind of problem.

## Output — `workspaces/<slug>/recall.md`

```markdown
# Recall report
## Directly applicable   (use as-is)
- <brain-id>: <why it applies here>
## Applicable with adaptation   (use, but change X)
- <brain-id>: <what must change and why>
## Related past problems
- <problem-id or "none">: <overlap assessment>
## Known gotchas that constrain this problem
- <gotcha, source entry>
## Coverage gaps   (what the brain has NOTHING on → genuinely new ground)
- <gap>
```

The gaps section is as important as the matches — it tells the later stages
where invention is required vs where it would be waste.
