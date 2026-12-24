from datetime import datetime
from typing import TYPE_CHECKING

from sqlalchemy import DateTime, ForeignKey, Integer, SmallInteger, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base

if TYPE_CHECKING:
    from models.customer import Customer
    from models.inventory import Inventory
    from models.payment import Payment
    from models.staff import Staff


class Rental(Base):
    __tablename__ = "rental"
    __table_args__ = (
        UniqueConstraint("rental_date", "inventory_id", "customer_id",
                         name="uq_rental_date_inventory_customer"),
    )

    rental_id:    Mapped[int]             = mapped_column(Integer, primary_key=True)
    rental_date:  Mapped[datetime]        = mapped_column(DateTime, index=True)
    inventory_id: Mapped[int]             = mapped_column(ForeignKey("inventory.inventory_id"), index=True)
    customer_id:  Mapped[int]             = mapped_column(SmallInteger, ForeignKey("customer.customer_id"), index=True)
    return_date:  Mapped[datetime | None] = mapped_column(DateTime)
    staff_id:     Mapped[int]             = mapped_column(SmallInteger, ForeignKey("staff.staff_id"), index=True)

    inventory: Mapped["Inventory"] = relationship(back_populates="rentals")
    customer:  Mapped["Customer"]  = relationship(back_populates="rentals")
    staff:     Mapped["Staff"]     = relationship(back_populates="rentals")

    payments: Mapped[list["Payment"]] = relationship(back_populates="rental")