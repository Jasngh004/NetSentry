import time
from typing import Dict, Any

from app.celery_app import celery_app
from app.config import settings
from app.database import SessionLocal
from app.device_client import get_device_client, load_inventory
from app.models import ComplianceCheck


def diff_config(golden: Dict[str, Any], live: Dict[str, Any]) -> Dict[str, Any]:
    """Simple field-level diff between golden config and live device state."""
    drift = {}
    for key, expected in golden.items():
        actual = live.get(key)
        if actual != expected:
            drift[key] = {"expected": expected, "actual": actual}
    return drift


def run_single_device_check(device: Dict[str, Any], client) -> ComplianceCheck:
    start = time.perf_counter()
    golden = device["golden_config"]

    live_state = client.get_running_state(device)
    drift = diff_config(golden, live_state)

    remediated = False
    if drift and settings.auto_remediate:
        client.push_remediation(device, golden)
        remediated = True

    status = "compliant" if not drift else ("remediated" if remediated else "drift_detected")
    duration_ms = (time.perf_counter() - start) * 1000

    return ComplianceCheck(
        device_name=device["name"],
        status=status,
        drift_details=drift or None,
        remediated=remediated,
        duration_ms=duration_ms,
    )


@celery_app.task(name="app.tasks.run_compliance_scan")
def run_compliance_scan() -> Dict[str, Any]:
    """Audits every device in inventory, records results, remediates drift if enabled."""
    client = get_device_client()
    devices = load_inventory()

    db = SessionLocal()
    results = []
    try:
        for device in devices:
            check = run_single_device_check(device, client)
            db.add(check)
            results.append({"device": check.device_name, "status": check.status})
        db.commit()
    finally:
        db.close()

    return {"scanned": len(devices), "results": results}
