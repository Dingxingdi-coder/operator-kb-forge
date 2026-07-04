#!/usr/bin/env python3
from __future__ import annotations
import sys
from pathlib import Path as _Path
sys.path.insert(0, str(_Path(__file__).resolve().parents[1]))

import argparse
import json
import urllib.request
from pathlib import Path


def main() -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--manifest", required=True)
    args = p.parse_args()
    manifest = json.loads(Path(args.manifest).read_text(encoding="utf-8"))
    base = Path(args.manifest).resolve().parents[2]
    for item in manifest["materials"]:
        url = item["url"]
        out = base / item["target_path"]
        out.parent.mkdir(parents=True, exist_ok=True)
        if out.exists() and out.stat().st_size > 0:
            print(f"SKIP {out}")
            continue
        try:
            print(f"GET {url}")
            with urllib.request.urlopen(url, timeout=30) as resp:
                data = resp.read()
            out.write_bytes(data)
            print(f"  -> {out} ({len(data)} bytes)")
        except Exception as e:
            print(f"FAIL {url}: {e}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
