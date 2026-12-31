import os
import sys

from datetime import datetime, timedelta
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from datetime import datetime
import random

from database import SessionLocal
from models import Machine, EnergyReading, EnergyAlert
from pydantic import BaseModel, Field


# Import ML prediction module
PROJECT_ROOT = os.path.dirname(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
)

PREDICTION_PATH = os.path.join(
    PROJECT_ROOT,
    "ml-model",
    "prediction"
)

sys.path.insert(0, PREDICTION_PATH)

from energy_prediction import predict_energy
from anomaly_prediction import detect_anomaly

router = APIRouter()


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


# Generate and save energy readings
@router.get("/")
def get_energy(db: Session = Depends(get_db)):
    readings = (
        db.query(EnergyReading, Machine)
        .join(Machine, EnergyReading.machine_id == Machine.id)
        .order_by(EnergyReading.timestamp.desc())
        .limit(100)
        .all()
    )

    return [
        {
            "machine_id": machine.id,
            "machine_name": machine.name,
            "voltage": reading.voltage,
            "current": reading.current,
            "power_kw": reading.power_kw,
            "energy_kwh": reading.energy_kwh,
            "status": machine.status,
            "timestamp": reading.timestamp.isoformat()
        }
        for reading, machine in readings
    ]


# Energy summary

# Energy summary
@router.get("/summary")
def energy_summary(db: Session = Depends(get_db)):
    machines = db.query(Machine).all()

    total_power = 0
    active_machines = 0

    for machine in machines:
        latest_reading = db.query(EnergyReading).filter(
            EnergyReading.machine_id == machine.id
        ).order_by(
            EnergyReading.timestamp.desc()
        ).first()

        if latest_reading:
            total_power += latest_reading.power_kw or 0
            active_machines += 1

    return {
        "total_power_kw": round(total_power, 2),
        "machine_count": len(machines),
        "machines_with_readings": active_machines,
        "timestamp": datetime.now().isoformat()
    }


@router.get("/predict/{machine_id}")
def predict_machine_energy(
    machine_id: int,
    db: Session = Depends(get_db)
):
    machine = db.query(Machine).filter(
        Machine.id == machine_id
    ).first()

    if not machine:
        return {"error": "Machine not found"}

    # Fetch the latest 3 historical readings
    latest_readings = db.query(EnergyReading).filter(
        EnergyReading.machine_id == machine_id
    ).order_by(
        EnergyReading.timestamp.desc()
    ).limit(3).all()

    if len(latest_readings) < 3:
        return {"error": "At least 3 readings are required"}

    # Arrange readings from oldest to newest
    latest_readings.reverse()

    power_lag_1 = latest_readings[-1].power_kw
    power_lag_2 = latest_readings[-2].power_kw
    power_lag_3 = latest_readings[-3].power_kw

    rolling_mean = (
        power_lag_1 + power_lag_2 + power_lag_3
    ) / 3

    # Predict the next 5-minute interval
    next_timestamp = (
        latest_readings[-1].timestamp
        + timedelta(minutes=5)
    )

    predicted_power = predict_energy(
        hour=next_timestamp.hour,
        minute=next_timestamp.minute,
        power_lag_1=power_lag_1,
        power_lag_2=power_lag_2,
        power_lag_3=power_lag_3,
        power_rolling_mean_3=rolling_mean
    )

    return {
        "machine_id": machine.id,
        "machine_name": machine.name,
        "latest_actual_power_kw": power_lag_1,
        "predicted_power_kw": predicted_power,
        "prediction_for": next_timestamp.isoformat(),
        "message": "Next 5-minute energy prediction generated successfully"
    }






class EnergyReadingInput(BaseModel):
    machine_id: int
    voltage: float = Field(gt=0)
    current: float = Field(ge=0)
    power_kw: float = Field(ge=0)
    energy_kwh: float = Field(ge=0)
    timestamp: datetime


@router.post("/ingest")
def ingest_energy_reading(
    reading_data: EnergyReadingInput,
    db: Session = Depends(get_db)
):
    machine = db.query(Machine).filter(
        Machine.id == reading_data.machine_id
    ).first()

    if not machine:
        return {"error": "Machine not found"}

    reading = EnergyReading(
        machine_id=reading_data.machine_id,
        voltage=reading_data.voltage,
        current=reading_data.current,
        power_kw=reading_data.power_kw,
        energy_kwh=reading_data.energy_kwh,
        timestamp=reading_data.timestamp
    )

    db.add(reading)
    db.commit()
    db.refresh(reading)

    return {
        "message": "Energy reading saved successfully",
        "reading_id": reading.id,
        "machine_id": reading.machine_id,
        "power_kw": reading.power_kw
    }


@router.get("/anomaly/{machine_id}")
def detect_machine_anomalies(
    machine_id: int,
    db: Session = Depends(get_db)
):
    machine = db.query(Machine).filter(
        Machine.id == machine_id
    ).first()

    if not machine:
        return {"error": "Machine not found"}

    readings = db.query(EnergyReading).filter(
        EnergyReading.machine_id == machine_id,
    ).order_by(
        EnergyReading.timestamp.desc()
    ).limit(100).all()

    readings.reverse()

    if not readings:
        return {"error": "No energy readings found"}

    results = []

    for reading in readings:
        detection = detect_anomaly(
            machine_id=machine_id,
            voltage=reading.voltage,
            power_kw=reading.power_kw,
            energy_kwh=reading.energy_kwh
        )

        status = detection["status"]
        score = detection["anomaly_score"]

        results.append({
            "reading_id": reading.id,
            "timestamp": reading.timestamp.isoformat(),
            "power_kw": reading.power_kw,
            "status": status,
            "anomaly_score": score
        })

    anomaly_count = sum(
        1 for item in results
        if item["status"] == "Anomaly"
    )

    return {
        "machine_id": machine.id,
        "machine_name": machine.name,
        "total_readings_checked": len(results),
        "normal_readings": len(results) - anomaly_count,
        "anomalies_detected": anomaly_count,
        "results": results
    }




@router.get("/alerts/{machine_id}")
def get_machine_alerts(
    machine_id: int,
    db: Session = Depends(get_db)
):
    machine = db.query(Machine).filter(
        Machine.id == machine_id
    ).first()

    if not machine:
        return {"error": "Machine not found"}

    readings = db.query(EnergyReading).filter(
        EnergyReading.machine_id == machine_id
    ).order_by(
        EnergyReading.timestamp.desc()
    ).limit(100).all()

    readings.reverse()

    current_anomaly_ids = []

    for reading in readings:
        detection = detect_anomaly(
            machine_id=machine_id,
            voltage=reading.voltage,
            power_kw=reading.power_kw,
            energy_kwh=reading.energy_kwh
        )

        if detection["status"] == "Anomaly":

            current_anomaly_ids.append(reading.id)

            existing_alert = db.query(EnergyAlert).filter(
                EnergyAlert.reading_id == reading.id
            ).first()

            if existing_alert:
                continue

            new_alert = EnergyAlert(
                machine_id=machine.id,
                reading_id=reading.id,
                alert_type="Abnormal Energy Consumption",
                severity="Warning",
                message=f"Anomalous energy reading detected for {machine.name}",
                occurred_at=reading.timestamp,
                is_acknowledged=False
            )

            db.add(new_alert)

    db.commit()

    current_alerts = []

    if current_anomaly_ids:
        current_alerts = db.query(EnergyAlert).filter(
            EnergyAlert.machine_id == machine_id,
            EnergyAlert.reading_id.in_(current_anomaly_ids)
        ).order_by(
            EnergyAlert.occurred_at.desc()
        ).all()

    total_historical_alerts = db.query(EnergyAlert).filter(
        EnergyAlert.machine_id == machine_id
    ).count()

    return {
        "machine_id": machine.id,
        "machine_name": machine.name,
        "total_readings_checked": len(readings),
        "current_anomalies_detected": len(current_anomaly_ids),
        "current_alerts": len(current_alerts),
        "historical_alerts": total_historical_alerts - len(current_alerts),
        "alerts": [
            {
                "alert_id": alert.id,
                "reading_id": alert.reading_id,
                "alert_type": alert.alert_type,
                "severity": alert.severity,
                "message": alert.message,
                "occurred_at": alert.occurred_at.isoformat(),
                "is_acknowledged": alert.is_acknowledged
            }
            for alert in current_alerts
        ]
    }

@router.put("/alerts/acknowledge/{alert_id}")
def acknowledge_alert(
    alert_id: int,
    db: Session = Depends(get_db)
):
    alert = db.query(EnergyAlert).filter(
        EnergyAlert.id == alert_id
    ).first()

    if not alert:
        return {"error": "Alert not found"}

    if alert.is_acknowledged:
        return {
            "message": "Alert is already acknowledged",
            "alert_id": alert.id,
            "is_acknowledged": True
        }

    alert.is_acknowledged = True

    db.commit()
    db.refresh(alert)

    return {
        "message": "Alert acknowledged successfully",
        "alert_id": alert.id,
        "machine_id": alert.machine_id,
        "is_acknowledged": alert.is_acknowledged
    }

@router.get("/saved-alerts/{machine_id}")
def get_saved_alerts(
    machine_id: int,
    db: Session = Depends(get_db)
):
    machine = db.query(Machine).filter(
        Machine.id == machine_id
    ).first()

    if not machine:
        return {"error": "Machine not found"}

    alerts = db.query(EnergyAlert).filter(
        EnergyAlert.machine_id == machine_id
    ).order_by(
        EnergyAlert.occurred_at.desc()
    ).all()

    return {
        "machine_id": machine.id,
        "machine_name": machine.name,
        "total_alerts": len(alerts),
        "acknowledged_alerts": sum(
            1 for alert in alerts if alert.is_acknowledged
        ),
        "unacknowledged_alerts": sum(
            1 for alert in alerts if not alert.is_acknowledged
        ),
        "alerts": [
            {
                "alert_id": alert.id,
                "reading_id": alert.reading_id,
                "alert_type": alert.alert_type,
                "severity": alert.severity,
                "message": alert.message,
                "occurred_at": alert.occurred_at.isoformat(),
                "is_acknowledged": alert.is_acknowledged
            }
            for alert in alerts
        ]
    }

