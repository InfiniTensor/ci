import json
import subprocess

import pytest

from ci_resource import DeviceLeaseManager, GpuInfo, ResourcePool


def card(used, util):
    return {
        "vram Total Memory (MiB)": "65520",
        "vram Total Used Memory (MiB)": str(used),
        "HCU use (%)": str(util),
    }


def test_hygon_lease_uses_idle_physical_id(monkeypatch, tmp_path):
    cards = {
        "card0": card(100, 0),
        "card1": card(2, 10),
        "card2": card(2, "N/A"),
        "card5": card(2, 0.5),
        "card6": card(-1, 0),
        "metadata": {},
    }

    def probe(cmd, **kwargs):
        assert cmd == ["hy-smi", "--showmeminfo", "vram", "--showuse", "--json"]
        assert kwargs["check"] and kwargs["timeout"] > 0
        return subprocess.CompletedProcess(cmd, 0, json.dumps(cards))

    monkeypatch.setattr(subprocess, "run", probe)
    assert ResourcePool("hygon").detect_gpus() == [
        GpuInfo(0, 100, 65520, 0),
        GpuInfo(1, 2, 65520, 10),
        GpuInfo(5, 2, 65520, 0.5),
    ]
    first = DeviceLeaseManager("hygon", lock_dir=tmp_path)
    second = DeviceLeaseManager("hygon", lock_dir=tmp_path)
    with first.acquire(1) as lease:
        assert lease.device_ids == [5]
        assert second.acquire(1) is None
    with second.acquire(1) as lease:
        assert lease.device_ids == [5]


@pytest.mark.parametrize("result", [
    "invalid", "[]", '{"card0": {}}', FileNotFoundError(),
    subprocess.TimeoutExpired("hy-smi", 10),
    subprocess.CalledProcessError(1, "hy-smi"),
])
def test_hygon_bad_probe_never_reports_idle_devices(monkeypatch, result):
    def probe(cmd, **kwargs):
        if isinstance(result, Exception):
            raise result
        return subprocess.CompletedProcess(cmd, 0, result)

    monkeypatch.setattr(subprocess, "run", probe)
    assert ResourcePool("hygon").detect_gpus() == []
