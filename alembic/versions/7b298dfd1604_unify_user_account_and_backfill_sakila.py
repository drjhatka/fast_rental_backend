"""unify user_account and backfill sakila

Revision ID: 7b298dfd1604
Revises: 
Create Date: 2026-12-27 03:49:15.910507

"""
from typing import Sequence, Union
import logging
from alembic import op
from sqlalchemy import text
import sqlalchemy as sa
from sqlalchemy.dialects import mysql
from app.db.helpers import (
    backfill_customers_to_user_account, 
    backfill_staff_and_managers_to_user_account, 
    verify_backfill_counts)

# revision identifiers, used by Alembic.
revision: str = '7b298dfd1604'
down_revision: Union[str, Sequence[str], None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None

logger = logging.getLogger("alembic.runtime.migration")

def upgrade() -> None:
    """Upgrade schema."""
    # backfill customer and staff data to user
    conn = op.get_bind()

    backfill_customers_to_user_account(conn)
    backfill_staff_and_managers_to_user_account(conn)

    counts = verify_backfill_counts(conn)
    logger.info("user_account backfill counts: %s", counts)

    if counts["missing_customer_accounts"] > 0 or counts["missing_staff_accounts"] > 0:
        raise RuntimeError(f"Backfill verification failed (unlinked rows): {counts}")

    if counts["duplicate_emails"] > 0:
        raise RuntimeError(f"Backfill verification failed (duplicate emails): {counts}")
    
    
    # Guard against empty-string values, which would pass NOT NULL
    missing = conn.execute(
        sa.text(
            """
            SELECT COUNT(*) FROM user_account
             WHERE email IS NULL OR email = ''
                OR first_name IS NULL OR first_name = ''                
                OR role IS NULL OR role = ''
                OR hashed_password IS NULL OR hashed_password = ''
            """
        )
    ).scalar()
    if missing:
        raise RuntimeError(
            f"Backfill verification failed: {missing} rows have NULL/empty required fields"
        )

    
    # tighten the table structure
    
    
    # ------------------------------------------------------------------
    # Tighten the table structure
    # ------------------------------------------------------------------

    # These columns were nullable only to allow the migration to run.
    # Once backfilled they must always have a value.
    op.alter_column(
        "user_account", "first_name",
        existing_type=sa.String(length=45), nullable=False,
    )
    op.alter_column(
        "user_account", "email",
        existing_type=sa.String(length=255), nullable=False,
    )
    op.alter_column(
        "user_account", "role",
        existing_type=sa.String(length=30), nullable=False,
    )
    op.alter_column(
        "user_account", "hashed_password",
        existing_type=sa.String(length=255), nullable=False,
    )
    # enforce unique email constraint
    op.create_unique_constraint(
        "uq_user_account_email", "user_account", ["email"]
    )

    # source_type and source_id must be populated together or not at all.
    # op.create_check_constraint(
    #     "ck_user_account_source_pair",
    #     "user_account",
    #     "(source_type IS NULL AND source_id IS NULL) "
    #     "OR (source_type IS NOT NULL AND source_id IS NOT NULL)",
    # )

    
    # ### end Alembic upgrade commands ###


def downgrade() -> None:
    """Downgrade schema."""
    conn = op.get_bind()
    # Remove only rows created by this migration's backfill.
    conn.execute(text(
        """
        DELETE FROM user_account
        WHERE (source_type = 'customer'
               AND source_id IN (SELECT customer_id FROM customer))
           OR (source_type = 'staff'
               AND source_id IN (SELECT staff_id FROM staff))
        """
    ))
    # ### end Alembic downgrade commands ###
