from datetime import date
from typing import TYPE_CHECKING
from datetime import datetime
from sqlalchemy import Boolean, Date, ForeignKey, SmallInteger, func, String, text,DateTime 
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base

if TYPE_CHECKING:
    from app.models.address import Address
    from app.models.payment import Payment
    from app.models.rental import Rental
    from app.models.store import Store


class Customer(Base):
    __tablename__ = "customer"

    customer_id: Mapped[int]        = mapped_column(SmallInteger, primary_key=True)
    store_id:    Mapped[int]        = mapped_column(ForeignKey("store.store_id"), index=True)
    first_name:  Mapped[str]        = mapped_column(String(45))
    last_name:   Mapped[str]        = mapped_column(String(45))
    email:       Mapped[str | None] = mapped_column(String(50))
    address_id:  Mapped[int]        = mapped_column(ForeignKey("address.address_id"), index=True)

    create_date: Mapped[date]       = mapped_column(Date)
    active: Mapped[bool] = mapped_column(
        Boolean, 
        default=True, 
        server_default=text("1"),
        nullable=False
    )
    last_update: Mapped[datetime] = mapped_column(
        DateTime,
        nullable=False,
        server_default=func.now(),
        onupdate=func.now(),
    )
    address: Mapped["Address"] = relationship(back_populates="customers")
    store:   Mapped["Store"]   = relationship(back_populates="customers")

    rentals:  Mapped[list["Rental"]]  = relationship(back_populates="customer")
    payments: Mapped[list["Payment"]] = relationship(back_populates="customer")