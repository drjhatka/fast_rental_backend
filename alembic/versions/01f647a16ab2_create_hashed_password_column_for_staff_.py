"""create hashed password column for staff password

Revision ID: 01f647a16ab2
Revises: 
Create Date: 2026-12-16 18:01:16.759782

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
from app.utils.auth import get_password_hash

# revision identifiers, used by Alembic.
revision: str = '01f647a16ab2'
down_revision: Union[str, Sequence[str], None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    op.add_column(
        "staff",
        sa.Column("hashed_password", sa.String(255), nullable=True)
    )
    connection= op.get_bind()
    staff_table = sa.table(
        "staff",
        sa.column("staff_id", sa.Integer),
        sa.column("password", sa.String),
        sa.column("hashed_password", sa.String),
    )
    rows= connection.execute(sa.select(staff_table.columns.staff_id, staff_table.columns.password)).fetchall()


    for staff_id, raw_password in rows:
        if raw_password is not None: # convert pwd to hash if not null
            hashed_password= get_password_hash(raw_password)
            connection.execute(
                sa.update(staff_table)
                .where(staff_table.columns.staff_id==staff_id)
                .values(hashed_password = hashed_password)
            )
        
        connection.execute(
            sa.update(staff_table)
            .where(staff_table.columns.staff_id==staff_id)
            .values(hashed_password = get_password_hash("Change1234"))
        )
            
def downgrade() -> None:
    """Downgrade schema."""
    op.drop_column("staff", "hashed_password")
