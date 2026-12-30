from datetime import datetime
from sqlalchemy import func
from typing import Any
from collections.abc import Sequence, Iterable
import pprint
from app.sakiladb.raw_insert_data.actors import actors
from app.sakiladb.raw_insert_data.addresses import addresses
from app.sakiladb.raw_insert_data.cities import cities
from app.sakiladb.raw_insert_data.countries import countries
from app.sakiladb.raw_insert_data.customers import customers
from app.sakiladb.raw_insert_data.films import films
from app.sakiladb.raw_insert_data.staffs import staffs
from app.sakiladb.raw_insert_data.stores import stores
from app.sakiladb.raw_insert_data.rentals import rentals 
from app.sakiladb.raw_insert_data.inventories import inventories 
from app.sakiladb.raw_insert_data.payments import payments  
from app.sakiladb.raw_insert_data.categories import categories  
from app.sakiladb.raw_insert_data.film_actors import film_actors  
from app.sakiladb.raw_insert_data.film_categories import film_categories  
from app.sakiladb.raw_insert_data.languages import languages 

DATETIME_COLS = ("last_update", "create_date", "payment_date", "rental_date", "return_date")

VALID_RATINGS = {"G", "PG", "PG-13", "R", "NC-17"}
SPECIAL_FEATURES_ORDER = (
    "Trailers",
    "Commentaries",
    "Deleted Scenes",
    "Behind the Scenes",
)

VALID_SPECIAL_FEATURES = set(SPECIAL_FEATURES_ORDER)
#_FEATURE_ORDER = {name: i for i, name in enumerate(SPECIAL_FEATURES_ORDER)}



TABLE_SPECS: list[tuple[str, Sequence[Sequence[Any]], list[str]]] = [
    ("address", addresses, ['address_id', 'address', 'address2', 'district', 'city_id', 'postal_code', 'phone', 'location', 'last_update']),
    ("city", cities, ['city_id', 'city', 'country_id', 'last_update']),
    ("country", countries, ['country_id', 'country', 'last_update']),
    ("actor", actors, ['actor_id', 'first_name', 'last_name', 'last_update']),
    ("customer", customers, ['customer_id', 'store_id', 'first_name', 'last_name', 'email', 'address_id', 'active', 'create_date', 'last_update']),
    ("staff", staffs, ['staff_id', 'first_name', 'last_name', 'address_id', 'image_url', 'email', 'store_id', 'active', 'username', 'last_update']),
    ("store", stores, ['store_id', 'manager_staff_id', 'address_id', 'last_update']),
    ("film", films, ['film_id', 'title', 'description', 'release_year', 'language_id', 'original_language_id', 'rental_duration', 'rental_rate', 'length', 'replacement_cost', 'rating', 'special_features', 'last_update']),
    
    ("rental", rentals, ['rental_id', 'rental_date', 'inventory_id', 'customer_id', 'return_date', 'staff_id', 'last_update']),
    ("inventory", inventories, ['inventory_id', 'film_id', 'store_id', 'last_update']),
    ("payment", payments, ['payment_id', 'customer_id', 'staff_id', 'rental_id', 'amount', 'payment_date', 'last_update']),
    
    ("category", categories, ['category_id', 'name', 'last_update']),
    ("film_actor", film_actors, ['actor_id', 'film_id', 'last_update']),
    ("film_category", film_categories, ['film_id', 'category_id', 'last_update']),
    ("language", languages, ['language_id', 'name', 'last_update']),

]


SRID_PREFIX_BYTES = 4
SAKILA_POINT_BYTES = 25  # 4-byte SRID + 21-byte WKB POINT


def normalize_location(value: object) -> bytes | None:
    if value is None:
        return None

    if isinstance(value, (bytes, bytearray, memoryview)):
        raw = bytes(value)
    elif isinstance(value, int):
        if value == 0:
            return None
        byte_len = (value.bit_length() + 7) // 8
        raw = value.to_bytes(byte_len, "big")
        if len(raw) < SAKILA_POINT_BYTES:
            raw = raw.rjust(SAKILA_POINT_BYTES, b"\x00")
    elif isinstance(value, str):
        s = value.strip()
        if not s:
            return None
        if s.lower().startswith("0x"):
            s = s[2:]
        raw = bytes.fromhex(s)
    else:
        raise TypeError(f"Unsupported location type: {type(value).__name__}")

    if len(raw) <= SRID_PREFIX_BYTES:
        raise ValueError(f"Invalid Sakila GEOMETRY length: {len(raw)} bytes")

    return raw

# normalize film rating as input is within VALID_RATINGS values
def normalize_rating(value: object) -> str | None:
    if value is None:
        return None
    if not isinstance(value, str):
        raise TypeError(f"Unexpected rating type: {type(value).__name__}")
    cleaned = value.strip().upper()
    if cleaned not in VALID_RATINGS:
        raise ValueError(f"Invalid Sakila rating: {value!r}")
    return cleaned


# remove trailing spaces and check for VALID_SPECIAL_FEATURES values
def normalize_special_features(value: object) -> str | None:
    if value is None:
        return None

    if isinstance(value, str):
        parts = {p.strip() for p in value.split(",") if p.strip()}
    elif isinstance(value, (list, tuple, set)):
        parts = {str(p).strip() for p in value if str(p).strip()}
    else:
        raise TypeError(f"Unexpected special_features type: {type(value).__name__}")

    if not parts:
        return None
    
    # Preserve Sakila ordering & deduplicate
    unknown = parts - VALID_SPECIAL_FEATURES
    if unknown:
        raise ValueError(f"Invalid special_features values: {sorted(unknown)}")

    ordered = [f for f in SPECIAL_FEATURES_ORDER if f in parts]
    return ",".join(ordered)


def parse_and_normalize_data(raw_data: Sequence[Sequence[Any]], 
    col_names: list[str], 
    table_name: str = "") -> list[dict[str,Any]]:
    
    normalized_rows: list[dict[str,Any]] = []
    expected_len = len(col_names)

    for row_idx, row in enumerate(raw_data):
        if len(row) != expected_len:
            raise ValueError(
                f"{table_name} row {row_idx}: expected {expected_len} columns, got {len(row)}"
            )

        item = dict(zip(col_names, row, strict=True))
        
        #Normalize name casing
        for name_col in ("first_name", "last_name"):
            if isinstance(item.get(name_col), str):
                item[name_col] = item[name_col].strip().title()
                
        #Normalize email casing
        if isinstance(item.get("email"), str):
            cleaned = item["email"].strip().lower()
            item["email"] = cleaned or None
        
        if "rating" in item:
            item["rating"] = normalize_rating(item["rating"])

        if "special_features" in item:
            item["special_features"] = normalize_special_features(item["special_features"])
        # normalize location geometry data
        if "location" in item:
            item["location"] = normalize_location(item["location"])  
                
        #Normalize date compatibility
        for dt_col in DATETIME_COLS:
            if isinstance(item.get(dt_col), str):
                item[dt_col] = datetime.fromisoformat(item[dt_col])

        normalized_rows.append(item)

    return normalized_rows


def convert_and_prepare_data():
    all_data: dict[str, list[dict]] = {
            table_name: parse_and_normalize_data(raw_rows, cols, table_name)
            for table_name, raw_rows, cols in TABLE_SPECS
        }
    pprint.pprint(all_data["film_actor"][:2])
    
    return all_data

#if __name__ == "__main__":
    
    #convert_and_prepare_data()
    