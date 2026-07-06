"""
Column catalog: search the business-terms sheet instead of reading whole schemas.

This is THE tool that makes 1000+-column tables navigable: the agent asks for
columns by concept and receives the ~15 relevant ones with business meaning,
instead of loading the full schema into context.

Usage:
    python tools/catalog.py build                       # (re)build from knowledge/business_terms.csv (or .xlsx)
    python tools/catalog.py search "cvv avs verification" [--table authorization] [-k 15]
    python tools/catalog.py show authorization.txn_amt  # full detail for one column
    python tools/catalog.py group velocity_counters     # list a field group (paged)
    python tools/catalog.py stats                       # column counts per table

Search is sqlite FTS5 (BM25). Deterministic, no external services. If the team
later wants semantic matching, add an embedding column - the interface here
doesn't change.
"""

import argparse
import csv
import sqlite3
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SHEET_CSV = ROOT / "knowledge" / "business_terms.csv"
SHEET_XLSX = ROOT / "knowledge" / "business_terms.xlsx"
DB = ROOT / "knowledge" / "catalog.db"

FIELDS = ["table", "column_name", "dtype", "field_group", "pii",
          "availability", "demo_column", "description", "search_terms"]


def load_sheet():
    if SHEET_XLSX.exists():
        try:
            import pandas as pd
            df = pd.read_excel(SHEET_XLSX).fillna("")
            return df.to_dict("records")
        except ImportError:
            pass
    with open(SHEET_CSV, encoding="utf-8") as f:
        return list(csv.DictReader(f))


def build():
    rows = load_sheet()
    DB.unlink(missing_ok=True)
    con = sqlite3.connect(DB)
    con.execute(f"CREATE TABLE cols ({', '.join(f'[{c}] TEXT' for c in FIELDS)})")
    con.executemany(
        f"INSERT INTO cols VALUES ({','.join('?' * len(FIELDS))})",
        [[str(r.get(c, "")) for c in FIELDS] for r in rows],
    )
    con.execute("""CREATE VIRTUAL TABLE cols_fts USING fts5(
        column_name, description, search_terms, field_group,
        content='cols', content_rowid='rowid')""")
    con.execute("""INSERT INTO cols_fts(rowid, column_name, description, search_terms, field_group)
                   SELECT rowid, column_name, description, search_terms, field_group FROM cols""")
    con.commit()
    n = con.execute("SELECT count(*) FROM cols").fetchone()[0]
    print(f"catalog built: {n} columns -> {DB.name}")


def _fts_query(q: str) -> str:
    # tokenize and OR the terms; quote each to disarm FTS operators
    terms = [t for t in "".join(ch if ch.isalnum() else " " for ch in q).split() if t]
    return " OR ".join(f'"{t}"' for t in terms) or '""'


def search(q: str, table: str | None, k: int):
    con = sqlite3.connect(DB)
    sql = """SELECT c.[table], c.column_name, c.dtype, c.field_group, c.availability,
                    c.pii, c.demo_column, c.description, bm25(cols_fts) AS rank
             FROM cols_fts JOIN cols c ON c.rowid = cols_fts.rowid
             WHERE cols_fts MATCH ?"""
    args = [_fts_query(q)]
    if table:
        sql += " AND c.[table] = ?"
        args.append(table)
    sql += " ORDER BY rank LIMIT ?"
    args.append(k)
    hits = con.execute(sql, args).fetchall()
    if not hits:
        print("no matches - try broader terms or `group <field_group>`")
        return
    for t, col, dt, grp, avail, pii, demo, desc, _ in hits:
        loc = f"demo:{demo}" if avail == "demo" else "prod_only"
        pii_s = " PII" if pii == "Y" else ""
        print(f"{t}.{col}  [{dt}|{grp}|{loc}{pii_s}]")
        print(f"    {desc[:160]}")


def show(ref: str):
    t, _, col = ref.partition(".")
    con = sqlite3.connect(DB)
    row = con.execute(
        f"SELECT {', '.join('[' + c + ']' for c in FIELDS)} FROM cols WHERE [table]=? AND column_name=?",
        (t, col)).fetchone()
    if not row:
        sys.exit(f"not found: {ref}")
    for name, val in zip(FIELDS, row):
        if val:
            print(f"{name:12s} {val}")


def group(name: str, k: int):
    con = sqlite3.connect(DB)
    rows = con.execute(
        "SELECT [table], column_name, description FROM cols WHERE field_group=? LIMIT ?",
        (name, k)).fetchall()
    total = con.execute("SELECT count(*) FROM cols WHERE field_group=?", (name,)).fetchone()[0]
    for t, col, desc in rows:
        print(f"{t}.{col}  - {desc[:110]}")
    if total > k:
        print(f"... {total - k} more (use -k)")


def stats():
    con = sqlite3.connect(DB)
    print("columns per table:")
    for t, n in con.execute("SELECT [table], count(*) FROM cols GROUP BY 1 ORDER BY 2 DESC"):
        print(f"  {t:22s} {n:5d}")
    print("\nfield groups:")
    for g, n in con.execute("SELECT field_group, count(*) FROM cols GROUP BY 1 ORDER BY 2 DESC"):
        print(f"  {g:22s} {n:5d}")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("build")
    s = sub.add_parser("search"); s.add_argument("query"); s.add_argument("--table"); s.add_argument("-k", type=int, default=15)
    sh = sub.add_parser("show"); sh.add_argument("ref")
    g = sub.add_parser("group"); g.add_argument("name"); g.add_argument("-k", type=int, default=30)
    sub.add_parser("stats")
    a = ap.parse_args()
    if a.cmd != "build" and not DB.exists():
        build()
    {"build": build,
     "search": lambda: search(a.query, a.table, a.k),
     "show": lambda: show(a.ref),
     "group": lambda: group(a.name, a.k),
     "stats": stats}[a.cmd]() if a.cmd != "build" else build()
