from typing import TYPE_CHECKING

from sqlalchemy import ForeignKey, SmallInteger
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base

if TYPE_CHECKING:
    from models.address import Address
    from models.customer import Customer
    from models.inventory import Inventory
    from models.staff import Staff


class Store(Base):
    __tablename__ = "store"

    store_id:         Mapped[int] = mapped_column(SmallInteger, primary_key=True)
    manager_staff_id: Mapped[int] = mapped_column(
        ForeignKey("staff.staff_id"), unique=True, index=True,
    )
    address_id:       Mapped[int] = mapped_column(
        ForeignKey("address.address_id"), unique=True, index=True,
    )

    # 1:1 with Address — enforced by unique=True above
    address: Mapped["Address"] = relationship(back_populates="store")

    # 1:1 with the manager — enforced by unique=True on manager_staff_id
    manager: Mapped["Staff"] = relationship(
        foreign_keys=[manager_staff_id],
        back_populates="manages_store",
    )

    # 1:N — employees assigned to this store
    staff: Mapped[list["Staff"]] = relationship(
        foreign_keys="Staff.store_id",
        back_populates="store",
    )

    customers:   Mapped[list["Customer"]]  = relationship(back_populates="store")
    inventories: Mapped[list["Inventory"]] = relationship(back_populates="store")