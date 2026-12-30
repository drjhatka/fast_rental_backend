from typing import Annotated
from sqlalchemy import select, func, table, column
from sqlalchemy.orm import Session
from app.database import get_db 
from app.auth.auth import require_role
from app.models.user import UserAccount as User
from fastapi import APIRouter, Depends, Query, HTTPException, Response
from app.schemas.user import UserListOut, UserRole


router = APIRouter(prefix="/users", tags=["users"])



@router.get("", response_model= UserListOut)
def get_all_users(
    db: Annotated[Session, Depends(get_db)],
    _: Annotated[User, Depends(require_role(UserRole.ADMIN))],
    skip: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=200),
):

    total = db.scalar(select(func.count()).select_from(User)) or 0
    users = db.scalars(
        select(User).order_by(User.id).offset(skip).limit(limit)
    ).all()
    return UserListOut(items=users, total=total, limit=limit, offset=skip)

@router.get("/view-image/{staff_id}")
def view_blob_image(
    staff_id:int,
    db: Annotated[Session, Depends(get_db)]
    ):
    staff_table = table("staff", column("staff_id"), column("picture"))
    stmt = select(staff_table.c.picture).select_from(staff_table).where(staff_id ==staff_table.c.staff_id)
    
    image_blob = db.execute(stmt).scalar()
    if not image_blob:
        raise HTTPException(status_code=404, detail="Image not found")

    # Sakila staff pictures are typically PNGs or JPEGs
    return Response(content=image_blob, media_type="image/png")
    


