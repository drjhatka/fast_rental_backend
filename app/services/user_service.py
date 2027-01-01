import random
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session
from datetime import datetime
from app.auth.auth import get_password_hash
from app.models.user import UserAccount, UserRole
from app.models.customer import Customer
from app.models.address import Address
from app.models.staff import Staff
from app.schemas.user import UserCreate, RegisterResult


def create_default_address(db: Session) -> int | None:
    """Create default placeholder address for the user."""
    address = Address(
        address="Change Default Address",
        district="Change Default District",
        city_id=565,
        location=bytes.fromhex("0000000001010000003E0A325D63345CC0761FDB8D99D94840")
    )
    try:
        db.add(address)
        db.flush()
        return address.address_id
    except IntegrityError:
        return None


def register_user(
    db: Session,
    body: UserCreate,
    *,
    must_reset_password: bool,
) -> tuple[RegisterResult, UserAccount | None]:
    """Create a user_account and corresponding customer/staff record atomically."""

    email = body.email.strip().lower()

    # Check existing accounts
    if db.query(UserAccount).filter(UserAccount.email == email).first():
        return RegisterResult.EMAIL_TAKEN, None
    if body.username and db.query(UserAccount).filter(UserAccount.username == body.username).first():
        return RegisterResult.USERNAME_TAKEN, None


    source_id = None
    source_type = None

    try:
        # 3. Create the role-specific profile (Customer or Staff)
        if body.role == UserRole.CUSTOMER.value:
            
            customer = Customer(
                first_name=body.first_name,
                last_name=body.last_name,
                store_id=random.randint(1, 2),  # default
                created_at = datetime.now(),
                email=email,
                address_id=606
            )
            db.add(customer)
            db.flush()  # Populates customer.customer_id
            source_id = customer.customer_id
            source_type = "customer"

        elif body.role == UserRole.STAFF.value:
            staff = Staff(
                first_name=body.first_name,
                last_name=body.last_name,
                store_id=random.randint(1, 2),  # default
                email=email,
                address_id=606
            )
            db.add(staff)
            db.flush()  # Populates staff.staff_id
            source_id = staff.staff_id
            source_type = "staff"

        else:
            # Handle unknown role or unhandled manager/admin logic
            source_type = str(body.role).lower()


        # 4. Create the central UserAccount
        user = UserAccount(
            first_name=body.first_name,
            last_name=body.last_name,
            email=email,
            username=body.username,
            role=body.role,
            hashed_password=get_password_hash(body.password),
            must_reset_password=must_reset_password,
            source_type=source_type,
            source_id=source_id,
            active=True,
        )

        db.add(user)
        db.commit()  # Single atomic commit for Address -> Customer/Staff -> UserAccount
        db.refresh(user)
        return RegisterResult.OK, user

    except IntegrityError:
        db.rollback()  # Roll back all three insertions safely on conflict
        return RegisterResult.DB_ERROR, None


# Convenience wrappers — correctly passing body attributes
def register_customer(db: Session, body: UserCreate):
    """Self-registration. User chose their password → no forced reset."""
    body.role = UserRole.CUSTOMER
    return register_user(db, body, must_reset_password=False)


def register_staff(db: Session, body: UserCreate):
    """Admin/manager creates a staff account with a temp password → force reset."""
    body.role = UserRole.STAFF
    return register_user(db, body, must_reset_password=True)