from typing import TYPE_CHECKING

from sqlalchemy import SmallInteger, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base

if TYPE_CHECKING:
    from models.film import Film


class Language(Base):
    __tablename__ = "language"

    language_id: Mapped[int] = mapped_column(SmallInteger, primary_key=True)
    name:        Mapped[str] = mapped_column(String(20))

    films: Mapped[list["Film"]] = relationship(
        back_populates="language",
        foreign_keys="Film.language_id",
    )