import datetime as dt
from typing import Optional, Any

from pydantic import BaseModel


class ComplianceCheckOut(BaseModel):
    id: int
    device_name: str
    status: str
    drift_details: Optional[Any] = None
    remediated: bool
    duration_ms: float
    created_at: dt.datetime

    class Config:
        from_attributes = True


class ScanTriggerResponse(BaseModel):
    task_id: str
    message: str


class DeviceOut(BaseModel):
    name: str
    host: str
    vendor: str
