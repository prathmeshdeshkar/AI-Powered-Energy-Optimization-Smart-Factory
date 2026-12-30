from contextlib import asynccontextmanager
from routes.anomalies import router as anomalies_router
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from routes.machines import router as machines_router
from routes.energy import router as energy_router
from routes.recommendations import router as recommendations_router
from mqtt_subscriber import start_mqtt_subscriber
from routes.downtime import router as downtime_router
from routes.failure_predictions import (
    router as failure_predictions_router
)
@asynccontextmanager
async def lifespan(app: FastAPI):
    mqtt_client = start_mqtt_subscriber()

    yield

    mqtt_client.loop_stop()
    mqtt_client.disconnect()


app = FastAPI(
    title="Smart Factory Energy Optimization API",
    description="AI-powered factory energy monitoring and optimization",
    version="1.0.0",
    lifespan=lifespan
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(
    machines_router,
    prefix="/machines",
    tags=["Machines"]
)

app.include_router(
    energy_router,
    prefix="/energy",
    tags=["Energy"]
)

app.include_router(
    downtime_router,
    prefix="/downtime",
    tags=["Downtime"]
)

app.include_router(
    recommendations_router,
    prefix="/recommendations",
    tags=["Recommendations"]
)

app.include_router(
    anomalies_router,
    prefix="/anomalies",
    tags=["Anomalies"]
)

app.include_router(failure_predictions_router)

@app.get("/")
def home():
    return {
        "message": "Smart Factory Energy API is running!",
        "status": "success"
    }