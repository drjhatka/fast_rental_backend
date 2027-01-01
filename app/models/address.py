from typing import TYPE_CHECKING

from sqlalchemy import ForeignKey, SmallInteger, String
from sqlalchemy.orm import Mapped, mapped_column, relationship
from geoalchemy2.elements import WKBElement
from geoalchemy2 import Geometry
from app.models.base import Base

if TYPE_CHECKING:
    from models.customer import Customer
    from models.staff import Staff, Store
    from models.user import User


class Country(Base):
    __tablename__ = "country"

    country_id: Mapped[int] = mapped_column(SmallInteger, primary_key=True)
    country:    Mapped[str] = mapped_column(String(50))

    cities: Mapped[list["City"]] = relationship(back_populates="country") # one country can have many cities


class City(Base):
    __tablename__ = "city"

    city_id:    Mapped[int] = mapped_column(SmallInteger, primary_key=True)
    city:       Mapped[str] = mapped_column(String(50))
    country_id: Mapped[int] = mapped_column(ForeignKey("country.country_id"), name="fk_city_country", index=True)

    country:   Mapped["Country"]       = relationship(back_populates="cities")
    addresses: Mapped[list["Address"]] = relationship(back_populates="city") # one city can have many addresses


class Address(Base):
    __tablename__ = "address"

    address_id:  Mapped[int]        = mapped_column(SmallInteger, primary_key=True)
    address:     Mapped[str]        = mapped_column(String(50))
    address2:    Mapped[str | None] = mapped_column(String(50))
    district:    Mapped[str]        = mapped_column(String(20))
    city_id:     Mapped[int]        = mapped_column(ForeignKey("city.city_id", name="fk_address_city"), index=True)
    postal_code: Mapped[str | None] = mapped_column(String(10))
    phone:       Mapped[str]        = mapped_column(String(20))
    location: Mapped[WKBElement | None] = mapped_column(
            Geometry(geometry_type="GEOMETRY", srid=0, spatial_index=False),
            nullable=True,
        )
    city: Mapped["City"] = relationship(back_populates="addresses")

    customers: Mapped[list["Customer"]] = relationship(back_populates="address")
    staff:     Mapped[list["Staff"]]    = relationship(back_populates="address")
    store:     Mapped["Store | None"]   = relationship(back_populates="address", uselist=False)
   