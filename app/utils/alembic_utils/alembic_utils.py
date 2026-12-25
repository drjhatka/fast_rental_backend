import sqlalchemy as sa
from app.auth.auth import get_password_hash
import os

# DEFAULT_PASSWORD = os.getenv("ALEMBIC_DEFAULT_PASSWORD","ChangeMe") 


# fill hashed password column 
def backfill_password(
       connection:sa.Connection, 
       table:str,       
       *,
       id_column: str,
       password_column: str,
       target_column: str,       
       )-> None:
# 
       default_hashed_password = get_password_hash("ChangeMe")

# create expandable table dummy
       table = sa.table(
              table,
              sa.column(id_column, sa.Integer),
              sa.column(password_column, sa.String),
              sa.column(target_column, sa.String),
              sa.column("must_reset_password", sa.Boolean )              
       )
       
#initialize required columns 
       id_col = table.c.get(id_column)
       pwd_col = table.c.get(password_column)
       target_col = table.c.get(target_column)
       
       if id_col is None or pwd_col is None or target_col is None:
              raise ValueError(f"Missing expected column(s) on table '{table.name}'.")
       
# extract id and plain text password (if any) from table
       rows = connection.execute(sa.select(id_col, pwd_col)).fetchall()

# backfill password
       for row_id, plain_password in rows:
              
              # if raw password exists, hash and add to col else store default hashed password
              hashed_password = (get_password_hash(plain_password) 
                                   if plain_password else default_hashed_password 
                            )                
              #fill hashed password values in database  
              connection.execute(
                     sa.update(table)
                     .where(id_col==row_id)
                     .values({target_col.key:hashed_password})
                     )
              
# Flag every row that got the default - BEFORE password is dropped.
       connection.execute(
              sa.update(table).where(sa.or_(
              pwd_col.is_(None),
              pwd_col == ""
              )).values(
              must_reset_password = True
              )
       )

