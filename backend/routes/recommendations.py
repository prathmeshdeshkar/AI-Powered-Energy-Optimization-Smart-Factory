
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from database import SessionLocal
from models import Machine
from services.optimization_service import (
    generate_optimization_recommendations
)

router = APIRouter()


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


@router.get("/")
def get_recommendations(db: Session = Depends(get_db)):

    machines = db.query(Machine).all()

    results = []

    for machine in machines:
        recommendations = generate_optimization_recommendations(
            db,
            machine
        )

        results.extend(recommendations)

    return {
        "total_recommendations": len(results),
        "recommendations": results
    }
