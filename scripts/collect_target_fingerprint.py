#!/usr/bin/env python3
from __future__ import annotations
import sys
from pathlib import Path as _Path
sys.path.insert(0, str(_Path(__file__).resolve().parents[1]))

import argparse
import os
import platform
import shutil
import subprocess
from pathlib import Path

from operator_kb.utils import write_json, stable_hash


def run(cmd: list[str]) -> str:
    exe = shutil.which(cmd[0])
    if not exe:
        return "MISSING_TOOL"
    try:
        return subprocess.run([exe] + cmd[1:], text=True, capture_output=True, timeout=15).stdout.strip()
    except Exception as e:
        return f"ERROR: {e}"


def main() -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--backend", default="nvidia-cuda")
    p.add_argument("--output", required=True)
    args = p.parse_args()
    data = {
        "vendor": "nvidia" if "nvidia" in args.backend else "unknown",
        "backend": args.backend,
        "chip": "NEEDS_PARSE_FROM_DEVICE_QUERY",
        "arch": "NEEDS_PROBE",
        "device_query": {
            "nvidia_smi_L": run(["nvidia-smi", "-L"]),
            "nvidia_smi_query": run(["nvidia-smi", "--query-gpu=name,uuid,memory.total,driver_version", "--format=csv,noheader"]),
        },
        "toolchain": {
            "python": platform.python_version(),
            "platform": platform.platform(),
            "nvcc": run(["nvcc", "--version"]),
            "ncu": run(["ncu", "--version"]),
            "visible_devices": os.environ.get("CUDA_VISIBLE_DEVICES", ""),
        },
        "measurement": {"clock_mode": "NEEDS_RECORDING", "power_limit": "NEEDS_RECORDING", "exclusive_device": "NEEDS_CONFIRMATION", "warmup": 50, "repeats": 100},
    }
    data["target_id"] = "target." + stable_hash(data)
    write_json(args.output, data)
    print(f"Wrote {args.output}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
