"""Inspect WRDS schemas and run tiny sample queries before any large pull.

Writes ``_output/wrds_schema_report.md`` listing, for every table the
pipeline uses, its columns and a 3-row sample, and flags every column named
in ``wrds_sources.py`` that does not exist. Also lists the TAQ tables
available on two probe dates. Run with ``doit inspect_wrds`` (needs .env).

The pipeline does not depend on this report's content; it exists so that a
human checks the names in ``wrds_sources.py`` once, before pulling.
"""

from __future__ import annotations

from pathlib import Path

import pandas as pd

from settings import config
from wrds_sources import (
    CRSP_DAILY_COLUMNS,
    CRSP_DAILY_TABLE,
    CRSP_DELIST_COLUMNS,
    CRSP_DELIST_TABLE,
    CRSP_MONTHLY_COLUMNS,
    CRSP_MONTHLY_TABLE,
    SCHEMA_CHECKS,
    get_wrds_connection,
)

OUTPUT_DIR = Path(config("OUTPUT_DIR"))
EXPECTED = {
    CRSP_DAILY_TABLE: list(CRSP_DAILY_COLUMNS.values())
    + [
        "sharetype",
        "securitytype",
        "securitysubtype",
        "usincflg",
        "issuertype",
        "conditionaltype",
        "tradingstatusflg",
    ],
    CRSP_MONTHLY_TABLE: list(CRSP_MONTHLY_COLUMNS.values()),
    CRSP_DELIST_TABLE: list(CRSP_DELIST_COLUMNS.values()),
}
TAQ_PROBES = [
    ("taq", "ct_19930104"),
    ("taqm_2015", "ctm_20150102"),
    ("taqm_2025", "ctm_20250102"),
]


def describe(db, table: str) -> tuple[list[str], pd.DataFrame | None, str | None]:
    """Return (columns, 3-row sample, error) for schema.table."""
    schema, name = table.split(".")
    try:
        cols = db.describe_table(schema, name)["name"].str.lower().tolist()
        sample = db.raw_sql(f"SELECT * FROM {table} LIMIT 3")
        return cols, sample, None
    except Exception as exc:  # report, never crash the inspection
        return [], None, f"{type(exc).__name__}: {exc}"


def main() -> None:
    """Build the markdown schema report."""
    db = get_wrds_connection()
    lines = ["# WRDS schema report", ""]
    for table in SCHEMA_CHECKS:
        cols, sample, err = describe(db, table)
        lines.append(f"## {table}")
        if err:
            lines += [f"**NOT AVAILABLE**: {err}", ""]
            continue
        missing = [c for c in EXPECTED.get(table, []) if c.lower() not in cols]
        lines.append(f"Columns ({len(cols)}): {', '.join(cols)}")
        lines.append(f"**Missing expected columns**: {missing if missing else 'none'}")
        lines += ["", "```", sample.head(3).to_string(), "```", ""]
    lines.append("## TAQ probe tables")
    for schema, name in TAQ_PROBES:
        _, sample, err = describe(db, f"{schema}.{name}")
        lines.append(f"- {schema}.{name}: {'OK' if err is None else err}")
        if sample is not None:
            lines += ["```", sample.head(3).to_string(), "```"]
    db.close()
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    (OUTPUT_DIR / "wrds_schema_report.md").write_text("\n".join(lines))
    print("\n".join(lines))


if __name__ == "__main__":
    main()
