"""create hashed password column for staff password

Revision ID: 01f647a16ab2
Revises: 
Create Date: 2026-12-16 18:01:16.759782

"""
from typing import Sequence, Union
from alembic import op
import sqlalchemy as sa
from app.utils.alembic_utils.alembic_utils import backfill_password

# revision identifiers, used by Alembic.
revision: str = '01f647a16ab2'
down_revision: Union[str, Sequence[str], None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """add hashed password columns to staff table and backfill existing rows"""
    connection= op.get_bind()
    
    # add hashed password column to staff table
    op.add_column( "staff", sa.Column("hashed_password", sa.String(255), nullable=True))
    
    # change picture column from blob to long string
    op.alter_column("staff","picture", existing_type=sa.BLOB(), type_=sa.String(255), existing_nullable=True)
    
    # add must_reset_password col and set to true for default password
    op.add_column("staff",sa.Column("must_reset_password", sa.Boolean(), nullable=False, server_default=sa.false()))

    # fill existing password as hash and default password if null
    backfill_password(
                connection,
                "staff",                 
                id_column="staff_id",
                password_column="password",
                target_column="hashed_password"                      
                )
    
    # Tighten before dropping — the replacement must be NOT NULL.
    op.alter_column("staff", "hashed_password", existing_type=sa.String(255), nullable=False)    
    op.drop_column("staff", "password")
    
            
def downgrade() -> None: 
    op.add_column("staff", sa.Column("password", sa.String(255), nullable=True))
    op.alter_column( # revert picture col to blob type & null=true
        "staff",
        "picture",
        existing_type=sa.String(255),
        type_=sa.BLOB(),
        nullable=True,
        existing_nullable=True,
    )
    op.drop_column("staff", "must_reset_password")
    op.drop_column("staff", "hashed_password")