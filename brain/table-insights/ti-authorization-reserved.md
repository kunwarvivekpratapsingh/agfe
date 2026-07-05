---
id: ti-authorization-reserved
kind: table-insight
tags: [tooling, sql]
tables: [authorization]
status: proven
source_problem: token-ato-realtime
reused_by: []
---

# `authorization` is a reserved SQL keyword — always quote it

duckdb (and ANSI SQL) treat AUTHORIZATION as a keyword. Every query against the
spine table must write `FROM "authorization"` (double quotes).
`tools/run_feature_sql.py` registers views with quoted names for this reason.
Unquoted references fail with `Parser Error: syntax error at or near`.
