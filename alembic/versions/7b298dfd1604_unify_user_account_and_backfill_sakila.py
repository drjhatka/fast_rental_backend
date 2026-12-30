"""unify user_account and backfill sakila

Revision ID: 7b298dfd1604
Revises: 
Create Date: 2026-12-27 03:49:15.910507

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import mysql

# revision identifiers, used by Alembic.
revision: str = '7b298dfd1604'
down_revision: Union[str, Sequence[str], None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    # create user account table 
    op.create_table('user_account',
        sa.Column('id', sa.Integer(), autoincrement=True, nullable=False),
        sa.Column('role', sa.Enum('CUSTOMER', 'STAFF', 'MANAGER', 'ADMIN', 'GUEST', name='user_role_enum'), nullable=False),
        sa.Column('source_type', sa.String(length=16), nullable=False),
        sa.Column('source_id', sa.Integer(), nullable=False),
        sa.Column('username', sa.String(length=50), nullable=True),
        sa.Column('email', sa.String(length=120), nullable=True),
        sa.Column('hashed_password', sa.String(length=250), nullable=True),
        sa.Column('first_name', sa.String(length=50), nullable=False),
        sa.Column('last_name', sa.String(length=50), nullable=True),
        sa.Column('image_path', sa.String(length=50), nullable=True),
        sa.Column('address_id', sa.SmallInteger(), nullable=False),
        sa.Column('created_at', sa.DateTime(), server_default=sa.text('now()'), nullable=False),
        sa.Column('last_update', sa.DateTime(), server_default=sa.text('now()'), nullable=False),
        sa.ForeignKeyConstraint(['address_id'], ['address.address_id'], name=op.f('fk_user_account_address_id_address')),
        sa.PrimaryKeyConstraint('id', name=op.f('pk_user_account')),
        sa.UniqueConstraint('source_type', 'source_id', name='uq_user_account_source')
    )
    
    op.create_index(op.f('ix_user_account_address_id'), 'user_account', ['address_id'], unique=False)
    op.create_index(op.f('ix_user_account_email'), 'user_account', ['email'], unique=True)
    op.create_index(op.f('ix_user_account_role'), 'user_account', ['role'], unique=False)
    op.create_index(op.f('ix_user_account_username'), 'user_account', ['username'], unique=True)
    

    op.create_index(op.f('ix_address_city_id'), 'address', ['city_id'], unique=False)
    op.drop_constraint(op.f('fk_address_city'), 'address', type_='foreignkey')
    op.create_foreign_key('fk_address_city', 'address', 'city', ['city_id'], ['city_id'])
    
    op.add_column('city', sa.Column('fk_city_country', sa.SmallInteger(), nullable=False))
    op.create_index(op.f('ix_city_fk_city_country'), 'city', ['fk_city_country'], unique=False)
    op.drop_constraint(op.f('fk_city_country'), 'city', type_='foreignkey')
    op.create_foreign_key(op.f('fk_city_fk_city_country_country'), 'city', 'country', ['fk_city_country'], ['country_id'])
    op.drop_column('city', 'country_id')
    op.drop_column('city', 'last_update')
    op.drop_column('country', 'last_update')
    op.add_column('customer', sa.Column('user_account_id', sa.Integer(), nullable=True))
    op.alter_column('customer', 'store_id',
               existing_type=mysql.TINYINT(unsigned=True),
               type_=sa.SmallInteger(),
               existing_nullable=False)
    op.alter_column('customer', 'create_date',
               existing_type=mysql.DATETIME(),
               type_=sa.Date(),
               existing_nullable=False)
    op.drop_index(op.f('idx_fk_address_id'), table_name='customer')
    op.drop_index(op.f('idx_fk_store_id'), table_name='customer')
    op.drop_index(op.f('idx_last_name'), table_name='customer')
    op.create_index(op.f('ix_customer_address_id'), 'customer', ['address_id'], unique=False)
    op.create_index(op.f('ix_customer_store_id'), 'customer', ['store_id'], unique=False)
    op.create_index(op.f('ix_customer_user_account_id'), 'customer', ['user_account_id'], unique=True)
    op.drop_constraint(op.f('fk_customer_store'), 'customer', type_='foreignkey')
    op.drop_constraint(op.f('fk_customer_address'), 'customer', type_='foreignkey')
    op.create_foreign_key(op.f('fk_customer_user_account_id_user_account'), 'customer', 'user_account', ['user_account_id'], ['id'])
    op.create_foreign_key(op.f('fk_customer_store_id_store'), 'customer', 'store', ['store_id'], ['store_id'])
    op.create_foreign_key(op.f('fk_customer_address_id_address'), 'customer', 'address', ['address_id'], ['address_id'])
    op.drop_column('customer', 'last_update')
    
    op.add_column('staff', sa.Column('hashed_password', sa.String(length=255), nullable=True))
    op.add_column('staff', sa.Column('user_account_id', sa.Integer(), nullable=True))
    op.alter_column('staff', 'staff_id',
               existing_type=mysql.TINYINT(unsigned=True),
               type_=sa.SmallInteger(),
               existing_nullable=False,
               autoincrement=True)
    op.alter_column('staff', 'store_id',
               existing_type=mysql.TINYINT(unsigned=True),
               type_=sa.SmallInteger(),
               existing_nullable=False)
    op.alter_column('staff', 'password',
               existing_type=mysql.VARCHAR(charset='utf8mb4', collation='utf8mb4_bin', length=40),
               nullable=False)
    op.drop_index(op.f('idx_fk_address_id'), table_name='staff')
    op.drop_index(op.f('idx_fk_store_id'), table_name='staff')
    op.create_index(op.f('ix_staff_address_id'), 'staff', ['address_id'], unique=False)
    op.create_index(op.f('ix_staff_store_id'), 'staff', ['store_id'], unique=False)
    op.create_index(op.f('ix_staff_user_account_id'), 'staff', ['user_account_id'], unique=True)
    op.create_index(op.f('ix_staff_username'), 'staff', ['username'], unique=True)
    op.drop_constraint(op.f('fk_staff_store'), 'staff', type_='foreignkey')
    op.drop_constraint(op.f('fk_staff_address'), 'staff', type_='foreignkey')
    op.create_foreign_key(op.f('fk_staff_address_id_address'), 'staff', 'address', ['address_id'], ['address_id'])
    op.create_foreign_key(op.f('fk_staff_store_id_store'), 'staff', 'store', ['store_id'], ['store_id'])
    op.create_foreign_key(op.f('fk_staff_user_account_id_user_account'), 'staff', 'user_account', ['user_account_id'], ['id'])
    op.drop_column('staff', 'last_update')
    op.alter_column('store', 'store_id',
               existing_type=mysql.TINYINT(unsigned=True),
               type_=sa.SmallInteger(),
               existing_nullable=False,
               autoincrement=True)
    op.alter_column('store', 'manager_staff_id',
               existing_type=mysql.TINYINT(unsigned=True),
               type_=sa.SmallInteger(),
               existing_nullable=False)
    op.drop_index(op.f('idx_fk_address_id'), table_name='store')
    op.drop_index(op.f('idx_unique_manager'), table_name='store')
    op.create_index(op.f('ix_store_address_id'), 'store', ['address_id'], unique=True)
    op.create_index(op.f('ix_store_manager_staff_id'), 'store', ['manager_staff_id'], unique=True)
    op.drop_constraint(op.f('fk_store_staff'), 'store', type_='foreignkey')
    op.drop_constraint(op.f('fk_store_address'), 'store', type_='foreignkey')
    op.create_foreign_key(op.f('fk_store_manager_staff_id_staff'), 'store', 'staff', ['manager_staff_id'], ['staff_id'])
    op.create_foreign_key(op.f('fk_store_address_id_address'), 'store', 'address', ['address_id'], ['address_id'])
    op.drop_column('store', 'last_update')
    # ### end Alembic commands ###


def downgrade() -> None:
    """Downgrade schema."""
    # ### commands auto generated by Alembic - please adjust! ###
    op.add_column('store', sa.Column('last_update', mysql.TIMESTAMP(), server_default=sa.text('CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP'), nullable=False))
    op.drop_constraint(op.f('fk_store_address_id_address'), 'store', type_='foreignkey')
    op.drop_constraint(op.f('fk_store_manager_staff_id_staff'), 'store', type_='foreignkey')
    op.create_foreign_key(op.f('fk_store_address'), 'store', 'address', ['address_id'], ['address_id'], onupdate='CASCADE', ondelete='RESTRICT')
    op.create_foreign_key(op.f('fk_store_staff'), 'store', 'staff', ['manager_staff_id'], ['staff_id'], onupdate='CASCADE', ondelete='RESTRICT')
    op.drop_index(op.f('ix_store_manager_staff_id'), table_name='store')
    op.drop_index(op.f('ix_store_address_id'), table_name='store')
    op.create_index(op.f('idx_unique_manager'), 'store', ['manager_staff_id'], unique=True)
    op.create_index(op.f('idx_fk_address_id'), 'store', ['address_id'], unique=False)
    op.alter_column('store', 'manager_staff_id',
               existing_type=sa.SmallInteger(),
               type_=mysql.TINYINT(unsigned=True),
               existing_nullable=False)
    op.alter_column('store', 'store_id',
               existing_type=sa.SmallInteger(),
               type_=mysql.TINYINT(unsigned=True),
               existing_nullable=False,
               autoincrement=True)
    op.add_column('staff', sa.Column('last_update', mysql.TIMESTAMP(), server_default=sa.text('CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP'), nullable=False))
    op.drop_constraint(op.f('fk_staff_user_account_id_user_account'), 'staff', type_='foreignkey')
    op.drop_constraint(op.f('fk_staff_store_id_store'), 'staff', type_='foreignkey')
    op.drop_constraint(op.f('fk_staff_address_id_address'), 'staff', type_='foreignkey')
    op.create_foreign_key(op.f('fk_staff_address'), 'staff', 'address', ['address_id'], ['address_id'], onupdate='CASCADE', ondelete='RESTRICT')
    op.create_foreign_key(op.f('fk_staff_store'), 'staff', 'store', ['store_id'], ['store_id'], onupdate='CASCADE', ondelete='RESTRICT')
    op.drop_index(op.f('ix_staff_username'), table_name='staff')
    op.drop_index(op.f('ix_staff_user_account_id'), table_name='staff')
    op.drop_index(op.f('ix_staff_store_id'), table_name='staff')
    op.drop_index(op.f('ix_staff_address_id'), table_name='staff')
    op.create_index(op.f('idx_fk_store_id'), 'staff', ['store_id'], unique=False)
    op.create_index(op.f('idx_fk_address_id'), 'staff', ['address_id'], unique=False)
    op.alter_column('staff', 'password',
               existing_type=mysql.VARCHAR(charset='utf8mb4', collation='utf8mb4_bin', length=40),
               nullable=True)
    op.alter_column('staff', 'store_id',
               existing_type=sa.SmallInteger(),
               type_=mysql.TINYINT(unsigned=True),
               existing_nullable=False)
    op.alter_column('staff', 'staff_id',
               existing_type=sa.SmallInteger(),
               type_=mysql.TINYINT(unsigned=True),
               existing_nullable=False,
               autoincrement=True)
    op.drop_column('staff', 'user_account_id')
    op.drop_column('staff', 'hashed_password')
    op.add_column('rental', sa.Column('last_update', mysql.TIMESTAMP(), server_default=sa.text('CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP'), nullable=False))
    op.drop_constraint(op.f('fk_rental_customer_id_customer'), 'rental', type_='foreignkey')
    op.drop_constraint(op.f('fk_rental_staff_id_staff'), 'rental', type_='foreignkey')
    op.drop_constraint(op.f('fk_rental_inventory_id_inventory'), 'rental', type_='foreignkey')
    op.create_foreign_key(op.f('fk_rental_customer'), 'rental', 'customer', ['customer_id'], ['customer_id'], onupdate='CASCADE', ondelete='RESTRICT')
    op.create_foreign_key(op.f('fk_rental_staff'), 'rental', 'staff', ['staff_id'], ['staff_id'], onupdate='CASCADE', ondelete='RESTRICT')
    op.create_foreign_key(op.f('fk_rental_inventory'), 'rental', 'inventory', ['inventory_id'], ['inventory_id'], onupdate='CASCADE', ondelete='RESTRICT')
    op.drop_constraint('uq_rental_date_inventory_customer', 'rental', type_='unique')
    op.drop_index(op.f('ix_rental_staff_id'), table_name='rental')
    op.drop_index(op.f('ix_rental_rental_date'), table_name='rental')
    op.drop_index(op.f('ix_rental_inventory_id'), table_name='rental')
    op.drop_index(op.f('ix_rental_customer_id'), table_name='rental')
    op.create_index(op.f('rental_date'), 'rental', ['rental_date', 'inventory_id', 'customer_id'], unique=True)
    op.create_index(op.f('idx_fk_staff_id'), 'rental', ['staff_id'], unique=False)
    op.create_index(op.f('idx_fk_inventory_id'), 'rental', ['inventory_id'], unique=False)
    op.create_index(op.f('idx_fk_customer_id'), 'rental', ['customer_id'], unique=False)
    op.alter_column('rental', 'staff_id',
               existing_type=sa.SmallInteger(),
               type_=mysql.TINYINT(unsigned=True),
               existing_nullable=False)
    op.alter_column('rental', 'inventory_id',
               existing_type=sa.Integer(),
               type_=mysql.MEDIUMINT(unsigned=True),
               existing_nullable=False)
    op.add_column('payment', sa.Column('last_update', mysql.TIMESTAMP(), server_default=sa.text('CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP'), nullable=True))
    op.drop_constraint(op.f('fk_payment_staff_id_staff'), 'payment', type_='foreignkey')
    op.drop_constraint(op.f('fk_payment_rental_id_rental'), 'payment', type_='foreignkey')
    op.drop_constraint(op.f('fk_payment_customer_id_customer'), 'payment', type_='foreignkey')
    op.create_foreign_key(op.f('fk_payment_customer'), 'payment', 'customer', ['customer_id'], ['customer_id'], onupdate='CASCADE', ondelete='RESTRICT')
    op.create_foreign_key(op.f('fk_payment_rental'), 'payment', 'rental', ['rental_id'], ['rental_id'], onupdate='CASCADE', ondelete='SET NULL')
    op.create_foreign_key(op.f('fk_payment_staff'), 'payment', 'staff', ['staff_id'], ['staff_id'], onupdate='CASCADE', ondelete='RESTRICT')
    op.drop_index(op.f('ix_payment_staff_id'), table_name='payment')
    op.drop_index(op.f('ix_payment_rental_id'), table_name='payment')
    op.drop_index(op.f('ix_payment_payment_date'), table_name='payment')
    op.drop_index(op.f('ix_payment_customer_id'), table_name='payment')
    op.create_index(op.f('idx_fk_staff_id'), 'payment', ['staff_id'], unique=False)
    op.create_index(op.f('idx_fk_customer_id'), 'payment', ['customer_id'], unique=False)
    op.alter_column('payment', 'staff_id',
               existing_type=sa.SmallInteger(),
               type_=mysql.TINYINT(unsigned=True),
               existing_nullable=False)
    op.add_column('language', sa.Column('last_update', mysql.TIMESTAMP(), server_default=sa.text('CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP'), nullable=False))
    op.alter_column('language', 'name',
               existing_type=sa.String(length=20),
               type_=mysql.CHAR(length=20),
               existing_nullable=False)
    op.alter_column('language', 'language_id',
               existing_type=sa.SmallInteger(),
               type_=mysql.TINYINT(unsigned=True),
               existing_nullable=False,
               autoincrement=True)
    op.add_column('inventory', sa.Column('last_update', mysql.TIMESTAMP(), server_default=sa.text('CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP'), nullable=False))
    op.drop_constraint(op.f('fk_inventory_film_id_film'), 'inventory', type_='foreignkey')
    op.drop_constraint(op.f('fk_inventory_store_id_store'), 'inventory', type_='foreignkey')
    op.create_foreign_key(op.f('fk_inventory_film'), 'inventory', 'film', ['film_id'], ['film_id'], onupdate='CASCADE', ondelete='RESTRICT')
    op.create_foreign_key(op.f('fk_inventory_store'), 'inventory', 'store', ['store_id'], ['store_id'], onupdate='CASCADE', ondelete='RESTRICT')
    op.drop_index(op.f('ix_inventory_store_id'), table_name='inventory')
    op.drop_index(op.f('ix_inventory_film_id'), table_name='inventory')
    op.create_index(op.f('idx_store_id_film_id'), 'inventory', ['store_id', 'film_id'], unique=False)
    op.create_index(op.f('idx_fk_film_id'), 'inventory', ['film_id'], unique=False)
    op.alter_column('inventory', 'store_id',
               existing_type=sa.SmallInteger(),
               type_=mysql.TINYINT(unsigned=True),
               existing_nullable=False)
    op.alter_column('inventory', 'inventory_id',
               existing_type=sa.Integer(),
               type_=mysql.MEDIUMINT(unsigned=True),
               existing_nullable=False,
               autoincrement=True)
    op.add_column('film_category', sa.Column('last_update', mysql.TIMESTAMP(), server_default=sa.text('CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP'), nullable=False))
    op.drop_constraint(op.f('fk_film_category_category_id_category'), 'film_category', type_='foreignkey')
    op.drop_constraint(op.f('fk_film_category_film_id_film'), 'film_category', type_='foreignkey')
    op.create_foreign_key(op.f('fk_film_category_category'), 'film_category', 'category', ['category_id'], ['category_id'], onupdate='CASCADE', ondelete='RESTRICT')
    op.create_foreign_key(op.f('fk_film_category_film'), 'film_category', 'film', ['film_id'], ['film_id'], onupdate='CASCADE', ondelete='RESTRICT')
    op.alter_column('film_category', 'category_id',
               existing_type=sa.SmallInteger(),
               type_=mysql.TINYINT(unsigned=True),
               existing_nullable=False)
    op.add_column('film_actor', sa.Column('last_update', mysql.TIMESTAMP(), server_default=sa.text('CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP'), nullable=False))
    op.drop_constraint(op.f('fk_film_actor_film_id_film'), 'film_actor', type_='foreignkey')
    op.drop_constraint(op.f('fk_film_actor_actor_id_actor'), 'film_actor', type_='foreignkey')
    op.create_foreign_key(op.f('fk_film_actor_actor'), 'film_actor', 'actor', ['actor_id'], ['actor_id'], onupdate='CASCADE', ondelete='RESTRICT')
    op.create_foreign_key(op.f('fk_film_actor_film'), 'film_actor', 'film', ['film_id'], ['film_id'], onupdate='CASCADE', ondelete='RESTRICT')
    op.create_index(op.f('idx_fk_film_id'), 'film_actor', ['film_id'], unique=False)
    op.add_column('film', sa.Column('last_update', mysql.TIMESTAMP(), server_default=sa.text('CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP'), nullable=False))
    op.drop_constraint(op.f('fk_film_original_language_id_language'), 'film', type_='foreignkey')
    op.drop_constraint(op.f('fk_film_language_id_language'), 'film', type_='foreignkey')
    op.create_foreign_key(op.f('fk_film_language_original'), 'film', 'language', ['original_language_id'], ['language_id'], onupdate='CASCADE', ondelete='RESTRICT')
    op.create_foreign_key(op.f('fk_film_language'), 'film', 'language', ['language_id'], ['language_id'], onupdate='CASCADE', ondelete='RESTRICT')
    op.drop_index(op.f('ix_film_title'), table_name='film')
    op.drop_index(op.f('ix_film_original_language_id'), table_name='film')
    op.drop_index(op.f('ix_film_language_id'), table_name='film')
    op.create_index(op.f('idx_title'), 'film', ['title'], unique=False)
    op.create_index(op.f('idx_fk_original_language_id'), 'film', ['original_language_id'], unique=False)
    op.create_index(op.f('idx_fk_language_id'), 'film', ['language_id'], unique=False)
    op.alter_column('film', 'special_features',
               existing_type=sa.String(length=100),
               type_=mysql.SET('Trailers', 'Commentaries', 'Deleted Scenes', 'Behind the Scenes'),
               existing_nullable=True)
    op.alter_column('film', 'rental_duration',
               existing_type=sa.SmallInteger(),
               type_=mysql.TINYINT(unsigned=True),
               existing_nullable=False,
               existing_server_default=sa.text("'3'"))
    op.alter_column('film', 'original_language_id',
               existing_type=sa.SmallInteger(),
               type_=mysql.TINYINT(unsigned=True),
               existing_nullable=True)
    op.alter_column('film', 'language_id',
               existing_type=sa.SmallInteger(),
               type_=mysql.TINYINT(unsigned=True),
               existing_nullable=False)
    op.alter_column('film', 'release_year',
               existing_type=sa.SmallInteger(),
               type_=mysql.YEAR(),
               existing_nullable=True)
    op.alter_column('film', 'title',
               existing_type=sa.String(length=255),
               type_=mysql.VARCHAR(length=128),
               existing_nullable=False)
    op.add_column('customer', sa.Column('last_update', mysql.TIMESTAMP(), server_default=sa.text('CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP'), nullable=True))
    op.drop_constraint(op.f('fk_customer_address_id_address'), 'customer', type_='foreignkey')
    op.drop_constraint(op.f('fk_customer_store_id_store'), 'customer', type_='foreignkey')
    op.drop_constraint(op.f('fk_customer_user_account_id_user_account'), 'customer', type_='foreignkey')
    op.create_foreign_key(op.f('fk_customer_address'), 'customer', 'address', ['address_id'], ['address_id'], onupdate='CASCADE', ondelete='RESTRICT')
    op.create_foreign_key(op.f('fk_customer_store'), 'customer', 'store', ['store_id'], ['store_id'], onupdate='CASCADE', ondelete='RESTRICT')
    op.drop_index(op.f('ix_customer_user_account_id'), table_name='customer')
    op.drop_index(op.f('ix_customer_store_id'), table_name='customer')
    op.drop_index(op.f('ix_customer_address_id'), table_name='customer')
    op.create_index(op.f('idx_last_name'), 'customer', ['last_name'], unique=False)
    op.create_index(op.f('idx_fk_store_id'), 'customer', ['store_id'], unique=False)
    op.create_index(op.f('idx_fk_address_id'), 'customer', ['address_id'], unique=False)
    op.alter_column('customer', 'create_date',
               existing_type=sa.Date(),
               type_=mysql.DATETIME(),
               existing_nullable=False)
    op.alter_column('customer', 'store_id',
               existing_type=sa.SmallInteger(),
               type_=mysql.TINYINT(unsigned=True),
               existing_nullable=False)
    op.drop_column('customer', 'user_account_id')
    op.add_column('country', sa.Column('last_update', mysql.TIMESTAMP(), server_default=sa.text('CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP'), nullable=False))
    op.add_column('city', sa.Column('last_update', mysql.TIMESTAMP(), server_default=sa.text('CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP'), nullable=False))
    op.add_column('city', sa.Column('country_id', mysql.SMALLINT(unsigned=True), autoincrement=False, nullable=False))
    op.drop_constraint(op.f('fk_city_fk_city_country_country'), 'city', type_='foreignkey')
    op.create_foreign_key(op.f('fk_city_country'), 'city', 'country', ['country_id'], ['country_id'], onupdate='CASCADE', ondelete='RESTRICT')
    op.drop_index(op.f('ix_city_fk_city_country'), table_name='city')
    op.create_index(op.f('idx_fk_country_id'), 'city', ['country_id'], unique=False)
    op.drop_column('city', 'fk_city_country')
    op.add_column('category', sa.Column('last_update', mysql.TIMESTAMP(), server_default=sa.text('CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP'), nullable=False))
    op.alter_column('category', 'category_id',
               existing_type=sa.SmallInteger(),
               type_=mysql.TINYINT(unsigned=True),
               existing_nullable=False,
               autoincrement=True)
    op.add_column('address', sa.Column('last_update', mysql.TIMESTAMP(), server_default=sa.text('CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP'), nullable=False))
    op.add_column('address', sa.Column('location', sa.NullType(), nullable=False))
    op.drop_constraint('fk_address_city', 'address', type_='foreignkey')
    op.create_foreign_key(op.f('fk_address_city'), 'address', 'city', ['city_id'], ['city_id'], onupdate='CASCADE', ondelete='RESTRICT')
    op.drop_index(op.f('ix_address_city_id'), table_name='address')
    op.create_index(op.f('idx_location'), 'address', ['location'], unique=False, mysql_prefix='SPATIAL')
    op.create_index(op.f('idx_fk_city_id'), 'address', ['city_id'], unique=False)
    op.add_column('actor', sa.Column('last_update', mysql.TIMESTAMP(), server_default=sa.text('CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP'), nullable=False))
    op.create_index(op.f('idx_actor_last_name'), 'actor', ['last_name'], unique=False)
    op.create_table('film_text',
    sa.Column('film_id', mysql.SMALLINT(unsigned=True), autoincrement=False, nullable=False),
    sa.Column('title', mysql.VARCHAR(length=255), nullable=False),
    sa.Column('description', mysql.TEXT(), nullable=True),
    sa.PrimaryKeyConstraint('film_id'),
    mysql_collate='utf8mb4_0900_ai_ci',
    mysql_default_charset='utf8mb4',
    mysql_engine='InnoDB'
    )
    op.create_index(op.f('idx_title_description'), 'film_text', ['title', 'description'], unique=False, mysql_prefix='FULLTEXT')
    op.drop_index(op.f('ix_user_account_username'), table_name='user_account')
    op.drop_index(op.f('ix_user_account_role'), table_name='user_account')
    op.drop_index(op.f('ix_user_account_email'), table_name='user_account')
    op.drop_index(op.f('ix_user_account_address_id'), table_name='user_account')
    op.drop_table('user_account')
    # ### end Alembic commands ###
