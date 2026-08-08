from fastapi import FastAPI
from prometheus_fastapi_instrumentator import Instrumentator

from app.database import Base, engine
from app.routers import devices, compliance

Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="NetSentry",
    description="Network compliance-as-code and auto-remediation platform",
    version="1.0.0",
)

app.include_router(devices.router)
app.include_router(compliance.router)

Instrumentator().instrument(app).expose(app)  # exposes /metrics for Prometheus


@app.get("/health", tags=["health"])
def health():
    return {"status": "ok"}
