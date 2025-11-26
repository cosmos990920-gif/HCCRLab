import os
import sqlite3
import sys
from datetime import datetime


def main() -> int:
    script_dir = os.path.dirname(os.path.abspath(__file__))
    db_path = os.path.join(script_dir, 'db.sqlite3')

    if not os.path.exists(db_path):
        sys.stderr.write(f"ERROR: SQLite database not found at {db_path}\n")
        return 1

    conn = sqlite3.connect(db_path)
    try:
        cursor = conn.cursor()
        cursor.execute(
            """
            SELECT type, name, sql
            FROM sqlite_master
            WHERE sql IS NOT NULL
            ORDER BY type, name
            """
        )
        rows = cursor.fetchall()
    finally:
        conn.close()

    project_root = os.path.abspath(os.path.join(script_dir, '..'))
    out_path = os.path.join(project_root, 'robot_warehouse_schema.sql')

    statements = []
    for entry_type, name, sql in rows:
        sql = sql.strip()
        if not sql.endswith(';'):
            sql = sql + ';'
        statements.append(sql)

    header = (
        "-- Robot Warehouse schema export (SQLite)\n"
        f"-- Generated: {datetime.utcnow().isoformat()}Z\n"
        f"-- Source DB: {db_path}\n\n"
    )

    with open(out_path, 'w', encoding='utf-8') as f:
        f.write(header)
        f.write("\n\n".join(statements))
        f.write("\n")

    print(f"Wrote {out_path} with {len(statements)} statements")
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
