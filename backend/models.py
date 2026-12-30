
from sqlalchemy import (
    Column,
    Integer,
    String,
    Float,
    DateTime,
    ForeignKey,
    Boolean
)
from sqlalchemy.sql import func
from database import Base



class Machine(Base):
    __tablename__ = "machines"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), nullable=False)
    department = Column(String(100))
    status = Column(String(30), default="Running")


class EnergyReading(Base):
    __tablename__ = "energy_readings"

    id = Column(Integer, primary_key=True, index=True)
    machine_id = Column(Integer, ForeignKey("machines.id"))
    voltage = Column(Float)
    current = Column(Float)
    power_kw = Column(Float)
    energy_kwh = Column(Float)
    timestamp = Column(DateTime, default=func.now(), nullable=False)


class EnergyAlert(Base):
    __tablename__ = "energy_alerts"

    id = Column(Integer, primary_key=True, index=True)

    machine_id = Column(
        Integer,
        ForeignKey("machines.id"),
        nullable=False
    )

    reading_id = Column(
        Integer,
        ForeignKey("energy_readings.id"),
        unique=True,
        nullable=False
    )

    alert_type = Column(String(100), nullable=False)
    severity = Column(String(30), default="Warning")
    message = Column(String(255), nullable=False)

    occurred_at = Column(DateTime, nullable=False)

    is_acknowledged = Column(Boolean, default=False)

    created_at = Column(DateTime, server_default=func.now())

class MachineDowntime(Base):
    __tablename__ = "machine_downtime"

    id = Column(Integer, primary_key=True, index=True)

    machine_id = Column(
        Integer,
        ForeignKey("machines.id"),
        nullable=False
    )

    start_time = Column(DateTime, nullable=False)

    end_time = Column(DateTime, nullable=True)

    duration_minutes = Column(Float, nullable=True)

    reason = Column(String(255), nullable=True)

    created_at = Column(DateTime, server_default=func.now())


class MachineSensorReading(Base):
    __tablename__ = "machine_sensor_readings"

    id = Column(Integer, primary_key=True, index=True)

    machine_id = Column(
        Integer,
        ForeignKey("machines.id"),
        nullable=False
    )

    machine_type = Column(String(1), nullable=False)

    air_temperature = Column(Float, nullable=False)

    process_temperature = Column(Float, nullable=False)

    rotational_speed = Column(Float, nullable=False)

    torque = Column(Float, nullable=False)

    tool_wear = Column(Float, nullable=False)

    timestamp = Column(
        DateTime,
        nullable=False,
        default=func.now()
    )
