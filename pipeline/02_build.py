"""Run the SQL in pipeline/sql with DuckDB and write tidy CSVs to data/processed.

Each .sql file is run in name order. 00_* sets up tables; 0x_* are checks that
are printed and saved; 1x-3x_* are outputs saved as data/processed/<name>.csv.
"""
import os
import sys

import duckdb

from config import PROCESSED, ROOT, SQL_DIR

EXPECTED_TAP_IN = {"202608": 91_420_120, "202609": 87_051_437, "202610": 91_508_572}


def main() -> int:
    os.chdir(ROOT)                      # SQL uses paths relative to the repo root
    PROCESSED.mkdir(parents=True, exist_ok=True)
    con = duckdb.connect()
    failures = []
    for sql_file in sorted(SQL_DIR.glob("*.sql")):
        sql = sql_file.read_text(encoding="utf-8")
        name = sql_file.stem.split("_", 1)[1]
        if sql_file.stem.startswith("00"):
            con.execute(sql)
            print(f"[load] node={con.execute('select count(*) from node').fetchall()[0][0]:,} rows, "
                  f"od={con.execute('select count(*) from od').fetchall()[0][0]:,} rows")
            continue
        df = con.sql(sql).df()
        df.to_csv(PROCESSED / f"{name}.csv", index=False)
        if sql_file.stem.startswith("0"):
            print(f"\n[check] {name}\n{df.to_string(index=False)}")
            if name == "data_checks":
                got = df.groupby("month").tap_in.sum().to_dict()
                for m, exp in EXPECTED_TAP_IN.items():
                    if got.get(m) != exp:
                        failures.append(f"tap-in total {m}: got {got.get(m)}, expected {exp}")
                if not df.od_to_tapin_ratio.between(0.95, 1.0).all():
                    failures.append("OD/tap-in ratio outside 0.95-1.00")
            if name == "data_quality":
                bad = df[(df.n != 0) & ~df.check_name.str.contains("missing|self-trips")]
                failures += [f"{r.check_name}: {r.n}" for r in bad.itertuples()]
        else:
            print(f"[out] {name}.csv  {len(df):,} rows")
    print("\nALL CHECKS PASSED" if not failures else "\nCHECK FAILURES:\n  " + "\n  ".join(failures))
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
