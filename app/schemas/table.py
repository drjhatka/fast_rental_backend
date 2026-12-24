from pydantic import BaseModel


class ColumnInfo(BaseModel):
    name: str
    type: str
    nullable: bool
    default: str | None = None


class ForeignKeyInfo(BaseModel):
    column: str
    references_table: str
    references_column: str


class TableSummary(BaseModel):
    name: str
    row_count: int
    columns: list[ColumnInfo]
    primary_key: list[str]
    foreign_keys: list[ForeignKeyInfo]


class TableWithSample(TableSummary):
    sample_rows: list[dict]


class PaginatedRows(BaseModel):
    table: str
    page: int
    page_size: int
    total_rows: int
    total_pages: int
    rows: list[dict]