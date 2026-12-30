import enum
from datetime import datetime
from typing import TYPE_CHECKING
from sqlalchemy import DateTime, Enum, ForeignKey, Integer, SmallInteger, String, UniqueConstraint, func
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.models.base import Base

if TYPE_CHECKING:
    from app.models.address import Address

class UserRole(str, enum.Enum):
    CUSTOMER = "CUSTOMER"
    STAFF = "STAFF"
    MANAGER = "MANAGER"
    ADMIN = "ADMIN"
    GUEST = "GUEST"


class UserAccount(Base):
    __tablename__ = "user_account"
    __table_args__ = (
    # 'customer':1 (OK), "staff":1 (OK), "customer"	2 (OK), "customer":	1 (FAIL, ALREADY EXIST)
	    UniqueConstraint("source_type", "source_id", name="uq_user_account_source"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    
    role: Mapped[UserRole] = mapped_column(
        Enum(UserRole, name="user_role_enum"),
        nullable=False,
        default=UserRole.GUEST,
        index=True,
    )
    
    source_type: Mapped[str] = mapped_column(String(16), nullable=False)
    source_id: Mapped[int] = mapped_column(Integer, nullable=False)

    username: Mapped[str | None] = mapped_column(String(50), unique=True, index=True, nullable=True)
    email: Mapped[str | None] = mapped_column(String(120), unique=True, index=True, nullable=True)
    hashed_password: Mapped[str | None] = mapped_column(String(250), nullable=True)
    first_name: Mapped[str] = mapped_column(String(50), nullable=False)
    last_name: Mapped[str | None] = mapped_column(String(50), nullable=True)
    image_path: Mapped[str | None] = mapped_column(String(50), nullable=True)

    address_id: Mapped[int] = mapped_column(
        SmallInteger,
        ForeignKey("address.address_id"),
        index=True,
    )
    address: Mapped["Address"] = relationship(back_populates="user")

    created_at: Mapped[datetime] = mapped_column(DateTime, nullable=False, server_default=func.now())
    last_update: Mapped[datetime] = mapped_column(
        DateTime,
        nullable=False,
        server_default=func.now(),
        onupdate=func.now(),
    )