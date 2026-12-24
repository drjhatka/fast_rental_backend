from sqlalchemy import Column, ForeignKey, SmallInteger, Table
from app.models.base import Base

film_actor = Table(
    "film_actor",
    Base.metadata,
    Column("actor_id", SmallInteger, ForeignKey("actor.actor_id"), primary_key=True),
    Column("film_id",  SmallInteger, ForeignKey("film.film_id"),  primary_key=True),
)

film_category = Table(
    "film_category",
    Base.metadata,
    Column("film_id",     SmallInteger, ForeignKey("film.film_id"),     primary_key=True),
    Column("category_id", SmallInteger, ForeignKey("category.category_id"), primary_key=True),
)