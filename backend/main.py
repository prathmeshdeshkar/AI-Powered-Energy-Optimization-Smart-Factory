from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from routes.machines import router as machines_router
from routes.energy import router as energy_router

app = FastAPI(
    title="Smart Factory Energy Optimization API",
    description="AI-powered factory energy monitoring and optimization",
    version="1.0.0"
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

@app.get("/")
def home():
    return {
        "message": "Smart Factory Energy API is running!",
        "status": "success"
    }