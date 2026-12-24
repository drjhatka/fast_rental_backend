from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from app.database import get_db
from app.schemas.customer import CustomerPage
from app.services import customer_service

router = APIRouter(prefix="/customers", tags=["customers"])


@router.get("", response_model=CustomerPage)
def list_customers(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    db: Session = Depends(get_db),
):
    return customer_service.list_customers(db, page, page_size)

@router.get("/top-five-countries")
def top_five_countries(
    db: Session = Depends(get_db)
):
    return customer_service.top_five_countries(db)