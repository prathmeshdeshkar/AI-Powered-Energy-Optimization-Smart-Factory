
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field

from database import SessionLocal
from models import Machine, MachineSensorReading

from services.failure_prediction_service import (
    predict_machine_failure,
)


router = APIRouter(
    prefix="/failure-predictions",
    tags=["Failure Predictions"],
)


class FailurePredictionRequest(BaseModel):
    machine_type: str = Field(pattern="^[LMH]$")

    air_temperature: float = Field(gt=0)
    process_temperature: float = Field(gt=0)

    rotational_speed: float = Field(gt=0)
    torque: float = Field(gt=0)
    tool_wear: float = Field(ge=0)


@router.post("/predict")
def predict_failure(data: FailurePredictionRequest):
    try:
        result = predict_machine_failure({
            "Type": data.machine_type,
            "Air temperature [K]": data.air_temperature,
            "Process temperature [K]": data.process_temperature,
            "Rotational speed [rpm]": data.rotational_speed,
            "Torque [Nm]": data.torque,
            "Tool wear [min]": data.tool_wear,
        })

        return result

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=str(error),
        )


@router.get("/latest")
def get_latest_failure_predictions():
    db = SessionLocal()

    try:
        machines = db.query(Machine).order_by(Machine.id).all()

        results = []

        for machine in machines:
            reading = (
                db.query(MachineSensorReading)
                .filter(
                    MachineSensorReading.machine_id == machine.id
                )
                .order_by(MachineSensorReading.timestamp.desc(),
                          MachineSensorReading.id.desc())
                .first()
            )

            if reading is None:
                results.append({
                    "machine_id": machine.id,
                    "machine_name": machine.name,
                    "status": machine.status,
                    "prediction_available": False,
                    "message": "No sensor readings available",
                })
                continue

            sensor_data = {
                "Type": reading.machine_type,
                "Air temperature [K]": reading.air_temperature,
                "Process temperature [K]": reading.process_temperature,
                "Rotational speed [rpm]": reading.rotational_speed,
                "Torque [Nm]": reading.torque,
                "Tool wear [min]": reading.tool_wear,
            }

            prediction = predict_machine_failure(sensor_data)

            results.append({
                "machine_id": machine.id,
                "machine_name": machine.name,
                "status": machine.status,
                "prediction_available": True,
                "sensor_reading": {
                    "machine_type": reading.machine_type,
                    "air_temperature": reading.air_temperature,
                    "process_temperature": reading.process_temperature,
                    "rotational_speed": reading.rotational_speed,
                    "torque": reading.torque,
                    "tool_wear": reading.tool_wear,
                    "timestamp": reading.timestamp,
                },
                "prediction": prediction,
            })

        return {
            "total_machines": len(machines),
            "predictions": results,
        }

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=str(error),
        )

    finally:
        db.close()
