from typing import TYPE_CHECKING

from sqlalchemy import ForeignKey, Integer, SmallInteger
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base

if TYPE_CHECKING:
    from app.models.user import UserAccount


class Customer(Base):
    __tablename__ = "customer"
    __table_args__ = {"extend_existing": True} 

    customer_id: Mapped[int] = mapped_column(SmallInteger, primary_key=True)
    
    user_account_id: Mapped[int | None] = mapped_column(
        Integer,
        ForeignKey("user_account.id"),
        unique=True,
        nullable=True,
        index=True,
    )
    user_account: Mapped["UserAccount | None"] = relationship(foreign_keys=[user_account_id])


class Staff(Base):
    __tablename__ = "staff"
    __table_args__ = {"extend_existing": True} 

    staff_id: Mapped[int] = mapped_column(SmallInteger, primary_key=True)
    user_account_id: Mapped[int | None] = mapped_column(
        Integer,
        ForeignKey("user_account.id"),
        unique=True,
        nullable=True,
        index=True,
    )
    user_account: Mapped["UserAccount | None"] = relationship(foreign_keys=[user_account_id])