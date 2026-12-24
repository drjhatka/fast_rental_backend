from typing import TYPE_CHECKING

from sqlalchemy import ForeignKey, Integer, SmallInteger
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base

if TYPE_CHECKING:
    from models.film import Film
    from models.rental import Rental
    from models.store import Store


class Inventory(Base):
    __tablename__ = "inventory"

    inventory_id: Mapped[int] = mapped_column(Integer, primary_key=True)          # MEDIUMINT UNSIGNED in Sakila
    film_id:      Mapped[int] = mapped_column(ForeignKey("film.film_id"),    index=True)
    store_id:     Mapped[int] = mapped_column(SmallInteger, ForeignKey("store.store_id"), index=True)

    film:  Mapped["Film"]  = relationship(back_populates="inventories")
    store: Mapped["Store"] = relationship(back_populates="inventories")

    rentals: Mapped[list["Rental"]] = relationship(back_populates="inventory")