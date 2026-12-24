from typing import TYPE_CHECKING

from sqlalchemy import ForeignKey, SmallInteger, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base

if TYPE_CHECKING:
    from models.address import Address


class User(Base):
    __tablename__ = "user_account"

    id:              Mapped[int]        = mapped_column(SmallInteger, primary_key=True, autoincrement=True)
    username:        Mapped[str | None] = mapped_column(String(50), unique=True, index=True)
    email:           Mapped[str]        = mapped_column(String(120), unique=True, index=True)
    hashed_password: Mapped[str]        = mapped_column(String(250))
    role:            Mapped[str]        = mapped_column(String(20), default="USER")
    first_name:      Mapped[str]        = mapped_column(String(50))
    last_name:       Mapped[str | None] = mapped_column(String(50))
    image_path:      Mapped[str | None] = mapped_column(String(50))

    address_id: Mapped[int] = mapped_column(
        SmallInteger, ForeignKey("address.address_id"), unique=True, index=True,
    )
    address: Mapped["Address"] = relationship(back_populates="user")