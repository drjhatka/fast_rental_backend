from __future__ import annotations

from collections.abc import Iterable
from datetime import datetime
from decimal import Decimal
from typing import Any

from sqlalchemy import DateTime, Enum, ForeignKey, Integer, Numeric, SmallInteger, String, Text, TypeDecorator
from sqlalchemy.dialects.mysql import SET as MySQLSetDDL
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column
from app.sakiladb.data_converter import MySQLSetType

class Base(DeclarativeBase):
    pass


class Film(Base):
    __tablename__ = "film"

    film_id: Mapped[int] = mapped_column(SmallInteger, primary_key=True)
    title: Mapped[str] = mapped_column(String(128), nullable=False)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    release_year: Mapped[int | None] = mapped_column(Integer, nullable=True)
    language_id: Mapped[int] = mapped_column(ForeignKey("language.language_id"), nullable=False)
    original_language_id: Mapped[int | None] = mapped_column(
        ForeignKey("language.language_id"), nullable=True
    )
    rental_duration: Mapped[int] = mapped_column(SmallInteger, nullable=False, default=3)
    rental_rate: Mapped[Decimal] = mapped_column(Numeric(4, 2), nullable=False, default=Decimal("4.99"))
    length: Mapped[int | None] = mapped_column(SmallInteger, nullable=True)
    replacement_cost: Mapped[Decimal] = mapped_column(
        Numeric(5, 2), nullable=False, default=Decimal("19.99")
    )
    rating: Mapped[str | None] = mapped_column(
        Enum("G", "PG", "PG-13", "R", "NC-17", name="film_rating", native_enum=False),
        nullable=True,
        default="G",
    )
    special_features: Mapped[list[str]] = mapped_column(
        MySQLSetType(), nullable=True, default=list
    )
    last_update: Mapped[datetime] = mapped_column(DateTime, nullable=False)