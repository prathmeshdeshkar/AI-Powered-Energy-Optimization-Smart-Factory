from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from database import SessionLocal
from models import Machine

router = APIRouter()


# Database connection
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


# Get all machines from MySQL
@router.get("/")
def get_machines(db: Session = Depends(get_db)):
    return db.query(Machine).all()


# Add a new machine to MySQL
@router.post("/")
def add_machine(
    name: str,
    department: str,
    db: Session = Depends(get_db)
):
    new_machine = Machine(
        name=name,
        department=department,
        status="Running"
    )

    db.add(new_machine)
    db.commit()
    db.refresh(new_machine)

    return new_machine