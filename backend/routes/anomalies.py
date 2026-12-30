
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sklearn.ensemble import IsolationForest
import pandas as pd

from database import SessionLocal
from models import EnergyReading

router = APIRouter()


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


@router.get("/")
def detect_anomalies(db: Session = Depends(get_db)):

    readings = (
        db.query(EnergyReading)
        .order_by(EnergyReading.timestamp.desc())
        .limit(200)
        .all()
    )

    if len(readings) < 10:
        return {
            "total_readings": len(readings),
            "total_anomalies": 0,
            "message": "Insufficient data for anomaly detection.",
            "anomalies": []
        }

    data = pd.DataFrame([
        {
            "id": reading.id,
            "machine_id": reading.machine_id,
            "power_kw": float(reading.power_kw),
            "voltage": float(reading.voltage),
            "current": float(reading.current),
            "timestamp": reading.timestamp
        }
        for reading in readings
    ])

    features = data[["power_kw", "voltage", "current"]]

    model = IsolationForest(
        contamination=0.05,
        random_state=42
    )

    data["prediction"] = model.fit_predict(features)

    anomalies = data[data["prediction"] == -1]

    return {
        "total_readings": len(data),
        "total_anomalies": len(anomalies),
        "anomalies": anomalies.drop(
            columns=["prediction"]
        ).to_dict(orient="records")
    }
