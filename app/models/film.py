from decimal import Decimal
from typing import TYPE_CHECKING

from sqlalchemy import (
    Enum, ForeignKey, Numeric, SmallInteger, String, Text,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.associations import film_actor, film_category
from app.models.base import Base

if TYPE_CHECKING:
    from models.actor import Actor
    from models.category import Category
    from models.inventory import Inventory
    from models.language import Language


class Film(Base):
    __tablename__ = "film"

    film_id:              Mapped[int]           = mapped_column(SmallInteger, primary_key=True)
    title:                Mapped[str]           = mapped_column(String(255), index=True)
    description:          Mapped[str | None]    = mapped_column(Text)
    release_year:         Mapped[int | None]    = mapped_column(SmallInteger)
    language_id:          Mapped[int]           = mapped_column(ForeignKey("language.language_id"), index=True)
    original_language_id: Mapped[int | None]    = mapped_column(ForeignKey("language.language_id"), index=True)
    rental_duration:      Mapped[int]           = mapped_column(SmallInteger, default=3)
    rental_rate:          Mapped[Decimal]       = mapped_column(Numeric(4, 2), default=Decimal("4.99"))
    length:               Mapped[int | None]    = mapped_column(SmallInteger)
    replacement_cost:     Mapped[Decimal]       = mapped_column(Numeric(5, 2), default=Decimal("19.99"))
    rating:               Mapped[str | None]    = mapped_column(
        Enum("G", "PG", "PG-13", "R", "NC-17", name="film_rating"),
        default="G",
    )
    special_features:     Mapped[str | None]    = mapped_column(String(100))

    language:          Mapped["Language"]        = relationship(
        foreign_keys=[language_id], back_populates="films",
    )
    original_language: Mapped["Language | None"] = relationship(
        foreign_keys=[original_language_id],
    )

    actors:     Mapped[list["Actor"]]    = relationship(
        secondary=film_actor, back_populates="films",
    )
    categories: Mapped[list["Category"]] = relationship(
        secondary=film_category, back_populates="films",
    )

    inventories: Mapped[list["Inventory"]] = relationship(back_populates="film")