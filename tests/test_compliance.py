from app.tasks import diff_config, run_single_device_check
from app.device_client import MockDeviceClient


def test_diff_config_no_drift():
    golden = {"max_bandwidth_mbps": 1000, "redundancy_path": "primary"}
    live = {"max_bandwidth_mbps": 1000, "redundancy_path": "primary"}
    assert diff_config(golden, live) == {}


def test_diff_config_detects_drift():
    golden = {"max_bandwidth_mbps": 1000, "redundancy_path": "primary"}
    live = {"max_bandwidth_mbps": 900, "redundancy_path": "primary"}
    drift = diff_config(golden, live)
    assert "max_bandwidth_mbps" in drift
    assert drift["max_bandwidth_mbps"] == {"expected": 1000, "actual": 900}


def test_run_single_device_check_returns_valid_status():
    device = {
        "name": "test-router",
        "host": "10.0.0.1",
        "vendor": "cisco_ios",
        "golden_config": {"max_bandwidth_mbps": 1000, "redundancy_path": "primary"},
    }
    client = MockDeviceClient()
    check = run_single_device_check(device, client)
    assert check.device_name == "test-router"
    assert check.status in ("compliant", "drift_detected", "remediated")
    assert check.duration_ms >= 0
