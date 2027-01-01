from datetime import datetime
from pydantic import BaseModel, ConfigDict


model_config = ConfigDict(from_attributes=True, validate_by_name=True) # validate_by_name for future pydantic v2

class CountryOut(BaseModel):
    country: str


class CityOut(BaseModel):
    city: str
    country: CountryOut


class AddressOut(BaseModel):
    address: str
    address2: str | None = None
    district: str
    postal_code: str | None = None
    phone: str
    city: CityOut


class CustomerOut(BaseModel):
    customer_id: int
    first_name: str
    last_name: str | None = None
    email: str
    store_id:int
    address: AddressOut
    active: bool

class CustomerListItem(BaseModel):
    customer_id: int
    full_name: str
    email: str | None
    active: bool
    city: str
    country: str
    address: str | None
    phone: str | None
    district: str | None
    postal_code: str | None
    current_rentals: int = 0
    has_overdue: bool = False


class CustomerPage(BaseModel):
    page: int
    page_size: int
    total_rows: int
    total_pages: int
    rows: list[CustomerListItem]
    
class CustomerDetail(BaseModel):
    customer_id: int
    first_name: str
    last_name: str
    email: str | None
    active: bool
    address: AddressOut
    created_at: datetime


class RentalOut(BaseModel):
    rental_id: int
    rental_date: datetime
    return_date: datetime | None
    inventory_id: int


class PaymentOut(BaseModel):
    payment_id: int
    amount: float
    payment_date: datetime
    rental_id: int | None

