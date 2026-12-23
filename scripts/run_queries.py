"""
Day 2: Execute & Verify 10 Analytical SQL Queries
Bluestock Fintech - Mutual Fund Analytics Capstone
"""

from pathlib import Path
import sqlite3
import pandas as pd


BASE_DIR = Path(__file__).resolve().parent.parent
DB_PATH = BASE_DIR / "db" / "bluestock_mf.db"
QUERIES_PATH = BASE_DIR / "sql" / "queries.sql"
OUTPUT_REPORT = BASE_DIR / "reports" / "day2_sql_query_results.txt"


def split_sql_statements(sql_text: str) -> list[tuple[str, str]]:
    """Split queries.sql into (title, sql) pairs using '-- Q<n>:' header comments."""
    blocks = []
    current_title = None
    current_lines: list[str] = []

    for line in sql_text.splitlines():
        if line.strip().startswith("-- Q"):
            if current_title and current_lines:
                blocks.append((current_title, "\n".join(current_lines).strip()))
            current_title = line.strip().lstrip("- ").strip()
            current_lines = []
        elif not line.strip().startswith("-- =") and not line.strip().startswith("-- Bluestock") and not line.strip().startswith("-- 10 Analytical"):
            current_lines.append(line)

    if current_title and current_lines:
        blocks.append((current_title, "\n".join(current_lines).strip()))

    return [(t, q) for t, q in blocks if q]


def main() -> None:
    sql_text = QUERIES_PATH.read_text(encoding="utf-8")
    queries = split_sql_statements(sql_text)
    report_parts: list[str] = []

    with sqlite3.connect(DB_PATH) as conn:
        for title, sql in queries:
            df = pd.read_sql_query(sql, conn)
            header = f"\n{'=' * 80}\n{title} (rows: {len(df)})\n{'=' * 80}"
            preview = df.head(10).to_string(index=False)
            print(header)
            print(preview)
            report_parts.append(header)
            report_parts.append(df.to_string(index=False))

    OUTPUT_REPORT.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT_REPORT.write_text("\n".join(report_parts), encoding="utf-8")
    print(f"\nExecuted {len(queries)} queries. Full output saved to: {OUTPUT_REPORT}")


if __name__ == "__main__":
    main()
