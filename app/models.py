import datetime as dt

from sqlalchemy import Column, Integer, String, Boolean, DateTime, JSON, Float

from app.database import Base


class ComplianceCheck(Base):
    __tablename__ = "compliance_checks"

    id = Column(Integer, primary_key=True, index=True)
    device_name = Column(String, index=True)
    status = Column(String)  # "compliant" | "drift_detected" | "remediated" | "error"
    drift_details = Column(JSON, nullable=True)
    remediated = Column(Boolean, default=False)
    duration_ms = Column(Float, default=0.0)
    created_at = Column(DateTime, default=dt.datetime.utcnow)
