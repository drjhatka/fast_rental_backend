from sqlalchemy import text
from sqlalchemy.engine import Connection


def backfill_customers_to_user_account(conn: Connection) -> None:
    conn.execute(
        text(
            """
            INSERT INTO user_account (
                role, source_type, source_id, first_name, last_name,
                email, address_id, is_active, created_at, last_update
            )
            SELECT
                'CUSTOMER',
                'customer',
                c.customer_id,
                c.first_name,
                c.last_name,
                NULLIF(c.email, ''),
                c.address_id,
                c.active,
                c.create_date,
                c.last_update
            FROM customer c
            LEFT JOIN user_account ua
                ON ua.source_type = 'customer' AND ua.source_id = c.customer_id
            WHERE ua.id IS NULL
            """
        )
    )

    conn.execute(
        text(
            """
            UPDATE customer c
            JOIN user_account ua
                ON ua.source_type = 'customer' AND ua.source_id = c.customer_id
            SET c.user_account_id = ua.id
            WHERE c.user_account_id IS NULL
            """
        )
    )


def backfill_staff_and_managers_to_user_account(conn: Connection) -> None:
    conn.execute(
        text(
            """
            INSERT INTO user_account (
                role, source_type, source_id, first_name, last_name,
                email, username, hashed_password, address_id, is_active, created_at, last_update
            )
            SELECT
                CASE
                    WHEN EXISTS (
                        SELECT 1 FROM store s WHERE s.manager_staff_id = st.staff_id
                    ) THEN 'MANAGER'
                    ELSE 'STAFF'
                END,
                'staff',
                st.staff_id,
                st.first_name,
                st.last_name,
                NULLIF(st.email, ''),
                st.username,
                st.password,
                st.address_id,
                st.active,
                st.last_update,
                st.last_update
            FROM staff st
            LEFT JOIN user_account ua
                ON ua.source_type = 'staff' AND ua.source_id = st.staff_id
            WHERE ua.id IS NULL
            """
        )
    )

    conn.execute(
        text(
            """
            UPDATE staff st
            JOIN user_account ua
                ON ua.source_type = 'staff' AND ua.source_id = st.staff_id
            SET st.user_account_id = ua.id
            WHERE st.user_account_id IS NULL
            """
        )
    )


def verify_backfill_counts(conn: Connection) -> dict[str, int]:
    """Run post-upgrade sanity checks before switching JWT auth reads."""
    counts = {}
    queries = {
        "unlinked_customers": "SELECT COUNT(*) FROM customer WHERE user_account_id IS NULL",
        "unlinked_staff": "SELECT COUNT(*) FROM staff WHERE user_account_id IS NULL",
        "duplicate_emails": (
            "SELECT COUNT(*) FROM ("
            "  SELECT email FROM user_account WHERE email IS NOT NULL GROUP BY email HAVING COUNT(*) > 1"
            ") t"
        ),
    }
    for key, sql in queries.items():
        counts[key] = int(conn.execute(text(sql)).scalar_one())
    return counts