from __future__ import annotations

import os
from collections.abc import Iterable, Iterator, Sequence
from typing import Any

from sqlalchemy import MetaData, Table, create_engine, text
from sqlalchemy.dialects.mysql import insert
from sqlalchemy.engine import Connection, Engine

from app.sakiladb.data_converter import TABLE_SPECS, convert_and_prepare_data

DEFAULT_BATCH_SIZE = 1000


def build_mysql_url() -> str:
    user = os.getenv("DB_USER", "root")
    password = os.getenv("DB_PASSWORD", "")
    host = os.getenv("DB_HOST", "127.0.0.1")
    port = os.getenv("DB_PORT", "3306")
    database = os.getenv("DB_NAME", "sakila")
    return f"mysql+pymysql://{user}:{password}@{host}:{port}/{database}?charset=utf8mb4"


def _chunked(rows: Sequence[dict[str, Any]], batch_size: int) -> Iterator[list[dict[str, Any]]]:
    for start in range(0, len(rows), batch_size):
        yield list(rows[start : start + batch_size])


def _filter_to_table_columns(rows: list[dict[str, Any]], table: Table) -> list[dict[str, Any]]:
    """Keep only keys that exist in the reflected MySQL table so schema tweaks don't crash inserts."""
    valid_cols = {col.name for col in table.columns}
    return [{k: v for k, v in row.items() if k in valid_cols} for row in rows]


def _seed_table(
    conn: Connection,
    table: Table,
    rows: list[dict[str, Any]],
    *,
    mode: str,
    batch_size: int,
) -> int:
    if not rows:
        return 0

    filtered_rows = _filter_to_table_columns(rows, table)
    pk_cols = {col.name for col in table.primary_key.columns}
    total_attempted = 0

    for batch in _chunked(filtered_rows, batch_size):
        stmt = insert(table).values(batch)

        if mode == "ignore":
            stmt = stmt.prefix_with("IGNORE")
        elif mode == "upsert":
            present_cols = set().union(*(row.keys() for row in batch))
            update_cols = {
                col.name: stmt.inserted[col.name]
                for col in table.columns
                if col.name in present_cols and col.name not in pk_cols
            }
            if update_cols:
                stmt = stmt.on_duplicate_key_update(**update_cols)
            else:
                # Composite-PK-only join tables (e.g., film_actors, film_categories)
                stmt = stmt.prefix_with("IGNORE")
        elif mode == "insert":
            pass
        else:
            raise ValueError(f"Unsupported mode: {mode!r}. Use 'upsert', 'ignore', or 'insert'.")

        conn.execute(stmt)
        total_attempted += len(batch)

    return total_attempted


def seed_sakila(
    database_url: str | None = None,
    *,
    mode: str = "upsert",
    batch_size: int = DEFAULT_BATCH_SIZE,
    truncate_first: bool = False,
    tables: Iterable[str] | None = None,
    dry_run: bool = False,
    engine: Engine | None = None,
) -> dict[str, int]:
    prepared = convert_and_prepare_data()
    selected = set(tables) if tables is not None else None
    ordered_specs = [
        (name, cols)
        for name, _, cols in TABLE_SPECS
        if selected is None or name in selected
    ]

    counts: dict[str, int] = {}

    if dry_run:
        for table_name, _ in ordered_specs:
            counts[table_name] = len(prepared.get(table_name, []))
        return counts

    active_engine = engine or create_engine(
        database_url or build_mysql_url(),
        future=True,
        pool_pre_ping=True,
    )

    metadata = MetaData()
    metadata.reflect(bind=active_engine)

    missing_tables = [name for name, _ in ordered_specs if name not in metadata.tables]
    if missing_tables:
        raise RuntimeError(f"Tables missing from MySQL schema: {missing_tables}")

    with active_engine.begin() as conn:
        # Sakila has cross/circular references (e.g., stores <-> staffs, customers -> stores)
        conn.execute(text("SET FOREIGN_KEY_CHECKS = 0"))
        try:
            if truncate_first:
                for table_name, _ in ordered_specs:
                    conn.execute(text(f"TRUNCATE TABLE `{table_name}`"))

            for table_name, _ in ordered_specs:
                rows = prepared.get(table_name, [])
                table = metadata.tables[table_name]
                counts[table_name] = _seed_table(
                    conn,
                    table,
                    rows,
                    mode=mode,
                    batch_size=batch_size,
                )
        finally:
            conn.execute(text("SET FOREIGN_KEY_CHECKS = 1"))

    return counts


if __name__ == "__main__":
    summary = seed_sakila(
        mode=os.getenv("SEED_MODE", "upsert"),
        truncate_first=os.getenv("TRUNCATE_FIRST", "false").lower() == "true",
        dry_run=os.getenv("DRY_RUN", "false").lower() == "true",
    )
    for table_name, row_count in summary.items():
        print(f"{table_name:<18} {row_count}")