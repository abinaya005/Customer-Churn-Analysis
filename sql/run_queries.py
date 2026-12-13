from __future__ import annotations

import csv
import sqlite3
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
CSV_PATH = BASE_DIR / "data" / "cleaned_customer_churn.csv"
DB_PATH = BASE_DIR / "sql" / "churn.db"
SQL_PATH = BASE_DIR / "sql" / "churn_queries.sql"

INT_COLS = {"tenure", "Churn_Flag"}
REAL_COLS = {"MonthlyCharges", "TotalCharges"}


def load_csv_to_sqlite(csv_path: Path, db_path: Path, table_name: str = "customers") -> int:
    with csv_path.open("r", encoding="utf-8", newline="") as f:
        reader = csv.DictReader(f)
        columns = reader.fieldnames
        if not columns:
            raise ValueError(f"No header found in {csv_path}")

        col_defs = []
        for col in columns:
            if col == "customerID":
                col_defs.append(f'"{col}" TEXT PRIMARY KEY')
            elif col in INT_COLS:
                col_defs.append(f'"{col}" INTEGER')
            elif col in REAL_COLS:
                col_defs.append(f'"{col}" REAL')
            else:
                col_defs.append(f'"{col}" TEXT')

        rows = []
        for row in reader:
            converted = []
            for col in columns:
                val = row[col]
                if col in INT_COLS:
                    converted.append(int(val))
                elif col in REAL_COLS:
                    converted.append(float(val))
                else:
                    converted.append(val)
            rows.append(tuple(converted))

    if db_path.exists():
        db_path.unlink()

    conn = sqlite3.connect(db_path)
    try:
        conn.execute(f'DROP TABLE IF EXISTS "{table_name}"')
        conn.execute(f'CREATE TABLE "{table_name}" ({", ".join(col_defs)})')
        placeholders = ", ".join(["?"] * len(columns))
        quoted_cols = ", ".join(f'"{c}"' for c in columns)
        conn.executemany(
            f'INSERT INTO "{table_name}" ({quoted_cols}) VALUES ({placeholders})',
            rows,
        )
        conn.commit()
        count = conn.execute(f'SELECT COUNT(*) FROM "{table_name}"').fetchone()[0]
        return count
    finally:
        conn.close()


def parse_queries(sql_path: Path) -> list[tuple[str, str]]:
    text = sql_path.read_text(encoding="utf-8")
    blocks = [b.strip() for b in text.split(";") if b.strip()]
    parsed: list[tuple[str, str]] = []
    for block in blocks:
        lines = block.splitlines()
        comments = [line.lstrip("- ").strip() for line in lines if line.strip().startswith("--")]
        title = " ".join(comments) if comments else "Query"
        parsed.append((title, block + ";"))
    return parsed


def format_table(headers: list[str], rows: list[tuple]) -> str:
    str_rows = [[str(v) for v in row] for row in rows]
    widths = [len(h) for h in headers]
    for r in str_rows:
        for i, v in enumerate(r):
            widths[i] = max(widths[i], len(v))

    sep = "+-" + "-+-".join("-" * w for w in widths) + "-+"
    header_line = "| " + " | ".join(h.ljust(widths[i]) for i, h in enumerate(headers)) + " |"
    lines = [sep, header_line, sep]
    for r in str_rows:
        lines.append("| " + " | ".join(r[i].ljust(widths[i]) for i in range(len(headers))) + " |")
    lines.append(sep)
    return "\n".join(lines)


def main() -> None:
    loaded_rows = load_csv_to_sqlite(CSV_PATH, DB_PATH, table_name="customers")
    print(f"Loaded {loaded_rows} rows into {DB_PATH} (table: customers)\n")

    queries = parse_queries(SQL_PATH)
    conn = sqlite3.connect(DB_PATH)
    try:
        for title, sql in queries:
            print(f"=== {title} ===")
            cur = conn.execute(sql)
            headers = [desc[0] for desc in cur.description]
            rows = cur.fetchall()
            print(format_table(headers, rows))
            print()
    finally:
        conn.close()


if __name__ == "__main__":
    main()
