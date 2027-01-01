import enum
from datetime import datetime
from geoalchemy2.elements import WKBElement
from geoalchemy2 import Geometry
from sqlalchemy import (
    DateTime, 
    Numeric, 
    Integer,
    Boolean,
    String,
    
    CheckConstraint, 
    UniqueConstraint, 
    func
    )
from sqlalchemy.orm import Mapped, mapped_column, validates
from app.models.base import Base
from decimal import Decimal



class UserRole(str, enum.Enum):
    ADMIN = "ADMIN"
    CUSTOMER = "CUSTOMER"
    MANAGER = "MANAGER"
    STAFF = "STAFF"
    


class UserAccount(Base):
    __tablename__ = "user_account"
    __table_args__ = (
    # 'customer':1 (OK), "staff":1 (OK), "customer"	2 (OK), "customer":	1 (FAIL, ALREADY EXIST)
	UniqueConstraint("source_type", "source_id", name="uq_user_account_source"),
        # CheckConstraint(
        #     "(source_type IS NULL AND source_id IS NULL) "
        #     "OR (source_type IS NOT NULL AND source_id IS NOT NULL)",
        #     name="ck_user_account_source_pair",
        # )
    )

    user_account_id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    first_name: Mapped[str] = mapped_column(String(45), nullable=False)
    last_name: Mapped[str | None] = mapped_column(String(45), nullable=True)
    email: Mapped[str] = mapped_column(String(255), unique=True)
    role: Mapped[str] = mapped_column(
        String(30),
        nullable=False,
        default=UserRole.CUSTOMER,
        index=True,
    )
    username: Mapped[str | None] = mapped_column(String(50), unique=True, nullable=True)
    hashed_password: Mapped[str] = mapped_column(String(255))
    must_reset_password: Mapped[bool] = mapped_column(Boolean, default=True)
    active: Mapped[bool] = mapped_column(Boolean, default=True)
    image_url: Mapped[str | None] = mapped_column(String(255), nullable=True)
    source_type: Mapped[str|None] = mapped_column(String(50), nullable=True)
    source_id: Mapped[int|None] = mapped_column(Integer, nullable=True)


    address: Mapped[str | None] = mapped_column(String(100), nullable=True)
    address2: Mapped[str | None] = mapped_column(String(50), nullable=True)
    district: Mapped[str | None] = mapped_column(String(50), nullable=True)
    city: Mapped[str | None] = mapped_column(String(50), nullable=True)
    country: Mapped[str | None] = mapped_column(String(50), nullable=True)
    postal_code: Mapped[str | None] = mapped_column(String(20), nullable=True)
    phone: Mapped[str | None] = mapped_column(String(20), nullable=True)
    
    location: Mapped[WKBElement | None] = mapped_column(
        Geometry(geometry_type="GEOMETRY", srid=0, spatial_index=False),
        nullable=True,
    )


    created_at: Mapped[datetime] = mapped_column(DateTime, nullable=False, server_default=func.now())
    last_update: Mapped[datetime] = mapped_column(
        DateTime,
        nullable=False,
        server_default=func.now(),
        onupdate=func.now(),
    )
    
    @validates("role")
    def _validate_role(self, key: str, value) -> str:
        if isinstance(value, UserRole):
            return value.value
        if value not in UserRole._value2member_map_:
            raise ValueError(f"Invalid role: {value!r}")
        return value