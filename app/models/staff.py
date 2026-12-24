from typing import TYPE_CHECKING

from sqlalchemy import Boolean, ForeignKey, LargeBinary, SmallInteger, String, Column
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base

if TYPE_CHECKING:
    from models.address import Address
    from models.payment import Payment
    from models.rental import Rental
    from models.store import Store


class Staff(Base):
    __tablename__ = "staff"

    staff_id:   Mapped[int]          = mapped_column(SmallInteger, primary_key=True)
    first_name: Mapped[str]          = mapped_column(String(45))
    last_name:  Mapped[str]          = mapped_column(String(45))
    address_id: Mapped[int]          = mapped_column(ForeignKey("address.address_id"), index=True)
    picture:    Mapped[bytes | None] = mapped_column(LargeBinary)
    email:      Mapped[str | None]   = mapped_column(String(50))
    store_id:   Mapped[int]          = mapped_column(ForeignKey("store.store_id"), index=True)
    active:     Mapped[bool]         = mapped_column(Boolean, default=True)
    username:   Mapped[str]          = mapped_column(String(16), unique=True, index=True)
    password:   Mapped[str]          = mapped_column(String(40))  # SHA1 in Sakila, NOT bcrypt
    hashed_password:   Mapped[str]   = mapped_column(String(255), nullable=True) 
    
    address: Mapped["Address"] = relationship(back_populates="staff")

    # Employee's store — explicit FK needed (Store has another FK to Staff)
    store: Mapped["Store"] = relationship(
        foreign_keys=[store_id],
        back_populates="staff",
    )

    # Store this staff member manages, if any
    manages_store: Mapped["Store | None"] = relationship(
        foreign_keys="Store.manager_staff_id",
        back_populates="manager",
        uselist=False,
    )

    rentals:  Mapped[list["Rental"]]  = relationship(back_populates="staff")
    payments: Mapped[list["Payment"]] = relationship(back_populates="staff")