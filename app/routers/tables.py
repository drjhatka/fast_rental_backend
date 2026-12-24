from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.database import get_db
from app.schemas.table import PaginatedRows, TableWithSample
from app.services import table_service

router = APIRouter(prefix="/tables", tags=["tables"])


@router.get("", response_model=list[TableWithSample])
def list_tables(db: Session = Depends(get_db)):
    """Every table with metadata + 5 sample rows."""
    return table_service.get_all_tables_with_samples(db)


@router.get("/{table_name}", response_model=PaginatedRows)
def get_table_rows(
    table_name: str,
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    db: Session = Depends(get_db),
):
    """Paginated full contents of a single table."""
    return table_service.get_table_page(db, table_name, page, page_size)