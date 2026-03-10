from fastapi import FastAPI, HTTPException, Depends
from sqlalchemy import create_engine, Column, Integer, String
from sqlalchemy.orm import declarative_base, sessionmaker, Session
from pydantic import BaseModel
from typing import List

# Database Setup
SQLALCHEMY_DATABASE_URL = "sqlite:///./sql_app.db"
engine = create_engine(SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

# SQLAlchemy Model
class Item(Base):
    __tablename__ = "items"
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, index=True)
    description = Column(String, index=True, nullable=True)

# Create tables
Base.metadata.create_all(bind=engine)

# Pydantic Schemas
class ItemBase(BaseModel):
    name: str
    description: str | None = None

class ItemResponse(ItemBase):
    id: int

    class Config:
        from_attributes = True

# FastAPI App
app = FastAPI(title="Items API", description="Simple FastAPI + SQLAlchemy + SQLite API")

# Dependency
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# Populate some initial data if empty
def init_db(db: Session):
    if not db.query(Item).first():
        db.add(Item(name="Item 1", description="Description for Item 1"))
        db.add(Item(name="Item 2", description="Description for Item 2"))
        db.add(Item(name="Item 3", description="Description for Item 3"))
        db.commit()

@app.on_event("startup")
def on_startup():
    db = SessionLocal()
    init_db(db)
    db.close()

# Endpoints
@app.get("/items/", response_model=List[ItemResponse])
def read_items(skip: int = 0, limit: int = 10, db: Session = Depends(get_db)):
    """
    Get all items with pagination.
    """
    items = db.query(Item).offset(skip).limit(limit).all()
    return items

@app.get("/items/{id}", response_model=ItemResponse)
def read_item(id: int, db: Session = Depends(get_db)):
    """
    Get a specific item by its ID.
    """
    item = db.query(Item).filter(Item.id == id).first()
    if item is None:
        raise HTTPException(status_code=404, detail="Item not found")
    return item
