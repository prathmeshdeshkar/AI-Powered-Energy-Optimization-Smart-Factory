from database import engine, Base
from models import (
    Machine,
    EnergyReading,
    EnergyAlert,
    MachineDowntime,
    MachineSensorReading,
)

# Create all tables defined in models.py
Base.metadata.create_all(bind=engine)

print("MySQL tables created successfully!")