from typing import TYPE_CHECKING

from sqlalchemy import SmallInteger, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.associations import film_category
from app.models.base import Base

if TYPE_CHECKING:
    from models.film import Film


class Category(Base):
    __tablename__ = "category"

    category_id: Mapped[int] = mapped_column(SmallInteger, primary_key=True)
    name:        Mapped[str] = mapped_column(String(25))

    films: Mapped[list["Film"]] = relationship(
        secondary=film_category,
        back_populates="categories",
    )