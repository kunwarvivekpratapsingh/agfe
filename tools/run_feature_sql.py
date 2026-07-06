"""
Execute a feature SQL file against the parquet tables and report validation stats.

Usage:
    python tools/run_feature_sql.py workspaces/<slug>/features/h1_velocity.sql [--contrast] [--save out.parquet]

- Registers every data/tables/*.parquet as a duckdb view named after the file.
- Runs the (single) SELECT in the file.
- Prints: row count, columns, null rates.
- --contrast: joins fraud on auth_id and prints mean of each numeric feature for
  fraud vs legit plus lift (requires the query to output auth_id).
- --save: writes the feature frame to parquet.
"""

import argparse
import sys
from pathlib import Path

import duckdb

ROOT = Path(__file__).resolve().parents[1]
TABLES = ROOT / "data" / "tables"


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("sql_file")
    ap.add_argument("--contrast", action="store_true")
    ap.add_argument("--save")
    args = ap.parse_args()

    sql = Path(args.sql_file).read_text(encoding="utf-8")
    con = duckdb.connect()
    for p in TABLES.glob("*.parquet"):
        # "authorization" is a reserved SQL keyword -> views must be created and
        # referenced with quoted identifiers
        con.execute(f"CREATE VIEW \"{p.stem}\" AS SELECT * FROM read_parquet('{p.as_posix()}')")

    con.execute(f"CREATE TEMP TABLE _feat AS {sql}")
    n = con.sql("SELECT count(*) FROM _feat").fetchone()[0]
    cols = con.sql("DESCRIBE _feat").df()
    print(f"rows: {n:,}")

    print("\nnull rates:")
    for _, r in cols.iterrows():
        nr = con.sql(f'SELECT avg(CASE WHEN "{r["column_name"]}" IS NULL THEN 1.0 ELSE 0 END) FROM _feat').fetchone()[0]
        print(f'  {r["column_name"]:<32} {r["column_type"]:<12} null {nr:.1%}')

    if args.contrast:
        if "auth_id" not in list(cols["column_name"]):
            sys.exit("--contrast requires the query to output auth_id")
        num = [r["column_name"] for _, r in cols.iterrows()
               if any(t in r["column_type"] for t in ("INT", "DOUBLE", "FLOAT", "DECIMAL", "BOOLEAN"))
               and r["column_name"] != "auth_id"]
        print("\nfraud vs legit contrast (approved auths):")
        print(f"  {'feature':<32} {'fraud_mean':>12} {'legit_mean':>12} {'lift':>7} {'AUC':>6}")
        for c in num:
            row = con.sql(f'''
                SELECT avg(CASE WHEN f.auth_id IS NOT NULL THEN "{c}"::DOUBLE END),
                       avg(CASE WHEN f.auth_id IS NULL     THEN "{c}"::DOUBLE END)
                FROM _feat t
                JOIN "authorization" a USING (auth_id)
                LEFT JOIN fraud f USING (auth_id)
                WHERE a.auth_decision = 'APPROVED'
            ''').fetchone()
            fr, lg = row
            lift = (fr / lg) if (fr is not None and lg not in (None, 0)) else float("nan")
            # AUC via Mann-Whitney U on ranks: P(feature ranks fraud above legit).
            # Average ranks handle ties; NULLs excluded (coverage shown in null rates).
            auc_row = con.sql(f'''
                WITH r AS (
                    SELECT f.auth_id IS NOT NULL AS pos,
                           rank() OVER (ORDER BY t."{c}"::DOUBLE)
                           + (count(*) OVER (PARTITION BY t."{c}"::DOUBLE) - 1) / 2.0 AS rk
                    FROM _feat t
                    JOIN "authorization" a USING (auth_id)
                    LEFT JOIN fraud f USING (auth_id)
                    WHERE a.auth_decision = 'APPROVED' AND t."{c}" IS NOT NULL)
                SELECT (sum(CASE WHEN pos THEN rk END)
                        - sum(pos::INT) * (sum(pos::INT) + 1) / 2.0)
                       / (sum(pos::INT) * (count(*) - sum(pos::INT)))
                FROM r
            ''').fetchone()
            auc = auc_row[0] if auc_row and auc_row[0] is not None else float("nan")
            fr_s = f"{fr:.4g}" if fr is not None else "n/a"
            lg_s = f"{lg:.4g}" if lg is not None else "n/a"
            print(f"  {c:<32} {fr_s:>12} {lg_s:>12} {lift:6.2f}x {auc:6.3f}")

    if args.save:
        con.execute(f"COPY _feat TO '{args.save}' (FORMAT PARQUET)")
        print(f"\nsaved -> {args.save}")


if __name__ == "__main__":
    main()
