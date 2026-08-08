from fastapi import APIRouter

from app.device_client import load_inventory
from app.schemas import DeviceOut

router = APIRouter(prefix="/devices", tags=["devices"])


@router.get("", response_model=list[DeviceOut])
def list_devices():
    return [
        {"name": d["name"], "host": d["host"], "vendor": d["vendor"]}
        for d in load_inventory()
    ]
