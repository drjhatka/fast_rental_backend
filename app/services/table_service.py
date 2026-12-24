import datetime
from decimal import Decimal

from fastapi import HTTPException
from sqlalchemy import inspect, text
from sqlalchemy.orm import Session

SAMPLE_SIZE = 5
MAX_PAGE_SIZE = 100


# ---------- serialization ----------

def _serialize_value(v):
    if isinstance(v, Decimal):
        return float(v)
    if isinstance(v, (datetime.datetime, datetime.date, datetime.time)):
        return v.isoformat()
    if isinstance(v, datetime.timedelta):
        return str(v)
    if isinstance(v, (bytes, bytearray)):
        return v.hex()
    return v


def _serialize_row(row) -> dict:
    return {k: _serialize_value(v) for k, v in row._mapping.items()}


# ---------- introspection helpers ----------

def _valid_tables(db: Session) -> set[str]:
    return set(inspect(db.get_bind()).get_table_names())


def _validate_table(db: Session, table_name: str) -> None:
    if table_name not in _valid_tables(db):
        raise HTTPException(status_code=404, detail=f"Table '{table_name}' not found")


def _pk_columns(db: Session, table_name: str) -> list[str]:
    try:
        pk = inspect(db.get_bind()).get_pk_constraint(table_name)
        return pk.get("constrained_columns") or []
    except Exception:
        return []


def _order_clause(db: Session, table_name: str) -> str:
    pks = _pk_columns(db, table_name)
    if not pks:
        return ""
    return "ORDER BY " + ", ".join(f"`{c}`" for c in pks)


# ---------- public API ----------

def _table_summary(db: Session, table_name: str) -> dict:
    insp = inspect(db.get_bind())

    columns = insp.get_columns(table_name)
    pks = _pk_columns(db, table_name)

    fks: list[dict] = []
    for fk in insp.get_foreign_keys(table_name):
        for local_col, ref_col in zip(fk["constrained_columns"], fk["referred_columns"]):
            fks.append({
                "column": local_col,
                "references_table": fk["referred_table"],
                "references_column": ref_col,
            })

    row_count = db.execute(
        text(f"SELECT COUNT(*) FROM `{table_name}`")
    ).scalar() or 0

    return {
        "name": table_name,
        "row_count": row_count,
        "columns": [
            {
                "name": c["name"],
                "type": str(c["type"]),
                "nullable": c["nullable"],
                "default": str(c["default"]) if c["default"] is not None else None,
            }
            for c in columns
        ],
        "primary_key": pks,
        "foreign_keys": fks,
    }


def _sample_rows(db: Session, table_name: str, limit: int = SAMPLE_SIZE) -> list[dict]:
    sql = f"SELECT * FROM `{table_name}` {_order_clause(db, table_name)} LIMIT :limit"
    rows = db.execute(text(sql), {"limit": limit}).fetchall()
    return [_serialize_row(r) for r in rows]


def get_all_tables_with_samples(db: Session) -> list[dict]:
    result = []
    for name in sorted(_valid_tables(db)):
        summary = _table_summary(db, name)
        summary["sample_rows"] = _sample_rows(db, name)
        result.append(summary)
    return result


def get_table_page(db: Session, table_name: str, page: int, page_size: int) -> dict:
    _validate_table(db, table_name)

    page_size = min(max(page_size, 1), MAX_PAGE_SIZE)
    offset = (page - 1) * page_size

    total_rows = db.execute(
        text(f"SELECT COUNT(*) FROM `{table_name}`")
    ).scalar() or 0
    total_pages = (total_rows + page_size - 1) // page_size if total_rows else 0

    sql = (
        f"SELECT * FROM `{table_name}` "
        f"{_order_clause(db, table_name)} "
        f"LIMIT :limit OFFSET :offset"
    )
    rows = db.execute(text(sql), {"limit": page_size, "offset": offset}).fetchall()

    return {
        "table": table_name,
        "page": page,
        "page_size": page_size,
        "total_rows": total_rows,
        "total_pages": total_pages,
        "rows": [_serialize_row(r) for r in rows],
    }