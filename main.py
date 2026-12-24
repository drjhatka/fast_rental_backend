from fastapi import FastAPI, Depends
from sqlalchemy import text
from sqlalchemy.orm import Session
from app.database import get_db
from app.routers import tables as tables_router
from app.routers import customer as customers_router
from fastapi.middleware.cors import CORSMiddleware
from app.routers import auth as auth_router
from app.routers import user as user_router

app = FastAPI(title="Sakila Explorer API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000/", 'http://0.0.0.0:8000/'],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(tables_router.router)
app.include_router(customers_router.router)
app.include_router(auth_router.router)
app.include_router(user_router.router)



@app.get("/health")
def health(db: Session = Depends(get_db)):
    db.execute(text("SELECT 1"))
    return {"status": "ok", "database": "sakila"}
