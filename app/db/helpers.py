from sqlalchemy import text
from sqlalchemy.engine import Connection
from app.auth.auth import get_password_hash


default_hash = get_password_hash("ChangeMe")

def backfill_customers_to_user_account(conn: Connection) -> None:
    conn.execute(
        text(
            """
            INSERT INTO user_account (
                first_name, 
                last_name, 
                email, 
                role, 
                hashed_password,
                source_type, 
                source_id,
                address, 
                address2,
                location, 
                district, 
                city, 
                postal_code, 
                country, 
                phone,
                active, 
                created_at, 
                last_update
            )
            SELECT
                c.first_name,
                c.last_name,
                NULLIF(c.email, ''),                
                'CUSTOMER',
                :default_hash,
                'customer',
                c.customer_id,
                a.address,
                a.address2,
                a.location,
                a.district,
                ci.city,
                a.postal_code,
                co.country,
                a.phone,
                c.active,
                c.create_date,
                c.last_update
            FROM customer c
            LEFT JOIN address a
                ON a.address_id = c.address_id
            LEFT JOIN city ci
                ON ci.city_id = a.city_id
            LEFT JOIN country co
                ON co.country_id = ci.country_id
            LEFT JOIN user_account ua
                ON ua.source_type = 'customer' AND ua.source_id = c.customer_id
            WHERE ua.user_account_id IS NULL
            """
        ),
        {"default_hash":default_hash},
    )

def backfill_staff_and_managers_to_user_account(conn: Connection) -> None:
    conn.execute(
        text(
            """
            INSERT INTO user_account (
                role, source_type, source_id, first_name, last_name,
                email, username, hashed_password,
                address, address2, district, city, postal_code, country, phone,
                active, created_at, last_update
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
                :default_hash,
                a.address,
                a.address2,
                a.district,
                ci.city,
                a.postal_code,
                co.country,
                a.phone,
                st.active,
                st.last_update,
                st.last_update
            FROM staff st
            LEFT JOIN address a  ON a.address_id = st.address_id
            LEFT JOIN city ci    ON ci.city_id   = a.city_id
            LEFT JOIN country co ON co.country_id = ci.country_id
            LEFT JOIN user_account ua
                ON ua.source_type = 'staff' AND ua.source_id = st.staff_id
            WHERE ua.user_account_id IS NULL
            """
        ),
        {"default_hash":default_hash},
    )

def verify_backfill_counts(conn: Connection) -> dict[str, int]:
    counts = {}
    queries = {
        "missing_customer_accounts": (
            "SELECT COUNT(*) FROM customer c "
            "LEFT JOIN user_account ua "
            "  ON ua.source_type = 'customer' AND ua.source_id = c.customer_id "
            "WHERE ua.user_account_id IS NULL"
        ),
        "missing_staff_accounts": (
            "SELECT COUNT(*) FROM staff st "
            "LEFT JOIN user_account ua "
            "  ON ua.source_type = 'staff' AND ua.source_id = st.staff_id "
            "WHERE ua.user_account_id IS NULL"
        ),
        "duplicate_emails": (
            "SELECT COUNT(*) FROM ("
            "  SELECT email FROM user_account WHERE email IS NOT NULL GROUP BY email HAVING COUNT(*) > 1"
            ") t"
        ),
    }
    for key, sql in queries.items():
        counts[key] = int(conn.execute(text(sql)).scalar_one())
    return counts