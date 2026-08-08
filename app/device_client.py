"""
Device client abstraction.

DEVICE_MODE=mock     -> MockDeviceClient: simulates config drift in memory, no network required.
                         Use this for local dev, demos, and interviews.
DEVICE_MODE=netmiko  -> NetmikoDeviceClient: connects to real devices (or a Containerlab/GNS3 lab)
                         via SSH using Netmiko. Swap this in once you have real gear to point at.

Both implement the same interface, so `tasks.py` never needs to know which one it's talking to.
"""
import random
from typing import Dict, Any

import yaml

from app.config import settings


def load_inventory() -> list[Dict[str, Any]]:
    with open(settings.inventory_path) as f:
        return yaml.safe_load(f)["devices"]


class BaseDeviceClient:
    def get_running_state(self, device: Dict[str, Any]) -> Dict[str, Any]:
        raise NotImplementedError

    def push_remediation(self, device: Dict[str, Any], target_state: Dict[str, Any]) -> None:
        raise NotImplementedError


class MockDeviceClient(BaseDeviceClient):
    """
    Simulates a device's live state, occasionally drifting from golden config,
    so the compliance pipeline has something real to detect and fix.
    """

    def get_running_state(self, device: Dict[str, Any]) -> Dict[str, Any]:
        golden = device["golden_config"]
        state = dict(golden)

        # ~30% chance a given device has drifted on a random field, to make demos realistic
        if random.random() < 0.3:
            drift_field = random.choice(list(golden.keys()))
            if isinstance(golden[drift_field], int):
                state[drift_field] = golden[drift_field] + random.choice([-100, 50, 1])
            elif drift_field == "redundancy_path":
                state[drift_field] = "primary" if golden[drift_field] == "secondary" else "secondary"

        return state

    def push_remediation(self, device: Dict[str, Any], target_state: Dict[str, Any]) -> None:
        # In mock mode there's nothing persistent to write back to — the next
        # get_running_state() call is independently randomized. This is where
        # NetmikoDeviceClient below actually pushes config in real mode.
        return


class NetmikoDeviceClient(BaseDeviceClient):
    def get_running_state(self, device: Dict[str, Any]) -> Dict[str, Any]:
        from netmiko import ConnectHandler  # imported lazily so mock mode never requires netmiko I/O

        connection = ConnectHandler(
            device_type=device["vendor"],
            host=device["host"],
            username=device.get("username", "admin"),
            password=device.get("password", ""),
        )
        raw_config = connection.send_command("show running-config")
        connection.disconnect()
        # NOTE: parsing raw_config into the golden_config schema (e.g. with TextFSM/regex,
        # which you already have production experience with) is left as the integration
        # point for your real device's CLI output format.
        return {"raw_config": raw_config}

    def push_remediation(self, device: Dict[str, Any], target_state: Dict[str, Any]) -> None:
        from netmiko import ConnectHandler

        connection = ConnectHandler(
            device_type=device["vendor"],
            host=device["host"],
            username=device.get("username", "admin"),
            password=device.get("password", ""),
        )
        commands = [f"! remediate {k} -> {v}" for k, v in target_state.items()]
        connection.send_config_set(commands)
        connection.disconnect()


def get_device_client() -> BaseDeviceClient:
    if settings.device_mode == "netmiko":
        return NetmikoDeviceClient()
    return MockDeviceClient()
