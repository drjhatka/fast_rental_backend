from typing import TYPE_CHECKING

from sqlalchemy import SmallInteger, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.associations import film_actor
from app.models.base import Base

if TYPE_CHECKING:
    from models.film import Film


class Actor(Base):
    __tablename__ = "actor"

    actor_id:   Mapped[int] = mapped_column(SmallInteger, primary_key=True)
    first_name: Mapped[str] = mapped_column(String(45))
    last_name:  Mapped[str] = mapped_column(String(45))

    films: Mapped[list["Film"]] = relationship(
        secondary=film_actor,
        back_populates="actors",
    )