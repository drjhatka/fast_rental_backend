from datetime import datetime
from decimal import Decimal
from typing import TYPE_CHECKING

from sqlalchemy import DateTime, ForeignKey, Integer, Numeric, SmallInteger
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base

if TYPE_CHECKING:
    from models.customer import Customer
    from models.rental import Rental
    from models.staff import Staff


class Payment(Base):
    __tablename__ = "payment"

    payment_id:   Mapped[int]             = mapped_column(SmallInteger, primary_key=True)
    customer_id:  Mapped[int]             = mapped_column(SmallInteger, ForeignKey("customer.customer_id"), index=True)
    staff_id:     Mapped[int]             = mapped_column(SmallInteger, ForeignKey("staff.staff_id"),       index=True)
    rental_id:    Mapped[int | None]      = mapped_column(Integer, ForeignKey("rental.rental_id"),          index=True)
    amount:       Mapped[Decimal]         = mapped_column(Numeric(5, 2))
    payment_date: Mapped[datetime]        = mapped_column(DateTime, index=True)

    customer: Mapped["Customer"]      = relationship(back_populates="payments")
    staff:    Mapped["Staff"]         = relationship(back_populates="payments")
    rental:   Mapped["Rental | None"] = relationship(back_populates="payments")