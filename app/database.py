from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, Session
from app.config import  DB_HOST, DB_NAME,  DB_PASSWORD, DB_PORT,  DB_USER


DATABASE_URL = (
    f"mysql+pymysql://{DB_USER}:{DB_PASSWORD}"
    f"@{DB_HOST}:{DB_PORT}/{DB_NAME}?charset=utf8mb4"
)

engine = create_engine(
    DATABASE_URL,
    pool_pre_ping=True,   # drops dead connections before they fail a request
    echo=True,           # set True temporarily if you want to see SQL
)

SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine,
)

def get_db():
    """FastAPI dependency: yields a session, always closes it."""
    db: Session = SessionLocal() 
    try:
        yield db
    finally:
        db.close()