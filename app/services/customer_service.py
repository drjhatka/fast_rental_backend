from fastapi import HTTPException
from sqlalchemy import func, select, text
from sqlalchemy.orm import Session

# import sqlalchemy models for customer service --
from app.models.customer import Customer 
from app.models.inventory import Inventory
from app.models.rental import Rental
from app.models.film import Film
from app.utils.orm import object_as_dict

from app.models.address import Address, City, Country

MAX_PAGE_SIZE = 100


def _base_query():
    """Customer + address chain + current-rental count + overdue flag."""
    
    current_rentals_sq = ( # subquery to count current rentals for each customer
        select(func.count(Rental.rental_id)) # count current rentals for each customer
        .where(Rental.customer_id == Customer.customer_id) # for the current customer
        .where(Rental.return_date.is_(None)) # for rentals that haven't been returned
        .correlate(Customer) # correlate the subquery with the outer query (Customer) so that it can reference the Customer table
        .scalar_subquery() # return the result as a scalar subquery that can be used in the outer query
    )

    has_overdue_expr = (
        select(1)
        .select_from(Rental)

        .join(Inventory, Inventory.inventory_id == Rental.inventory_id)
        .join(Film, Film.film_id == Inventory.film_id)

        .where(Rental.customer_id == Customer.customer_id) # for the current rental's customer
        .where(Rental.return_date.is_(None)) # check only rentals that haven't been returned yet
        .where( # check if the rental is overdue by comparing the rental date + film rental duration with the current date
            func.date_add(
                Rental.rental_date,
                text("INTERVAL film.rental_duration DAY"),
            )
            < func.now()
        )
        .correlate(Customer) # correlate the subquery with the outer query (Customer) so that it can reference the Customer table
        .exists()
    )

    return (
        select(
            Customer.customer_id,
            Customer.first_name,
            Customer.last_name,
            Customer.email,
            Customer.active,
            Address.address,
            Address.district,
            Address.postal_code,
            Address.phone,
                                
            City.city,
            Country.country,
            current_rentals_sq.label("current_rentals"),
            has_overdue_expr.label("has_overdue"),
        )
        .join(Address, Address.address_id == Customer.address_id)
        .join(City, City.city_id == Address.city_id)
        .join(Country, Country.country_id == City.country_id)
    )


def list_customers(db: Session, page: int, page_size: int) -> dict:
    page_size = min(max(page_size, 1), MAX_PAGE_SIZE)
    offset = (page - 1) * page_size

    total_rows = db.execute(select(func.count(Customer.customer_id))).scalar() or 0
    total_pages = (total_rows + page_size - 1) // page_size if total_rows else 0

    rows = db.execute(
        _base_query()
        .order_by(Customer.customer_id)
        .offset(offset)
        .limit(page_size)
    ).all()

    return {
        "page": page,
        "page_size": page_size,
        "total_rows": total_rows,
        "total_pages": total_pages,
        "rows": [
            {
                "customer_id": r.customer_id,
                "full_name": f"{r.first_name} {r.last_name}",
                "email": r.email,
                "active": bool(r.active),
                "city": r.city,
                "country": r.country,
                "address": r.address,
                "phone": r.phone,
                "district": r.district,
                "postal_code": r.postal_code,
                "current_rentals": int(r.current_rentals or 0),
                "has_overdue": bool(r.has_overdue),
            }
            for r in rows
        ],
    }

def top_five_countries(db: Session):
    rows = db.execute(text("Select * from top_5_active_country")).mappings().all()
    for row in rows:
        print(row)
    return [dict(row) for row in rows]

