from fastapi import APIRouter, Depends
from sqlalchemy import desc
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import ComplianceCheck
from app.schemas import ComplianceCheckOut, ScanTriggerResponse
from app.tasks import run_compliance_scan

router = APIRouter(prefix="/compliance", tags=["compliance"])


@router.post("/scan", response_model=ScanTriggerResponse)
def trigger_scan():
    async_result = run_compliance_scan.delay()
    return {"task_id": async_result.id, "message": "Compliance scan queued"}


@router.post("/scan-sync", response_model=ScanTriggerResponse)
def trigger_scan_sync():
    """Runs the scan inline (no Celery worker needed) — handy for local testing/demos."""
    result = run_compliance_scan.apply()
    return {"task_id": result.id or "sync", "message": f"Scan complete: {result.result}"}


@router.get("/results", response_model=list[ComplianceCheckOut])
def get_results(limit: int = 20, db: Session = Depends(get_db)):
    return (
        db.query(ComplianceCheck)
        .order_by(desc(ComplianceCheck.created_at))
        .limit(limit)
        .all()
    )
