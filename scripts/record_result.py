#!/usr/bin/env python3
from __future__ import annotations
import sys
from pathlib import Path as _Path
sys.path.insert(0, str(_Path(__file__).resolve().parents[1]))

import argparse
from datetime import datetime, timezone
from pathlib import Path

from operator_kb.utils import read_json, stable_hash, write_json


def main() -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--task-dir", required=True)
    p.add_argument("--decision", choices=["KEEP", "DISCARD", "FAIL"], required=True)
    p.add_argument("--root", default=str(Path(__file__).resolve().parents[1]))
    args = p.parse_args()
    task = Path(args.task_dir)
    root = Path(args.root)
    spec = read_json(task / "opspec.json") if (task / "opspec.json").exists() else {}
    payload = {
        "record_id": "trajectory." + stable_hash({"task": str(task), "decision": args.decision, "time": datetime.now(timezone.utc).isoformat()}),
        "record_type": "trajectory_record",
        "stage": ["writeback"],
        "summary": f"Task {task.name} decision {args.decision}",
        "trigger": {"operator_family": spec.get("operator_family"), "task": str(task)},
        "guards": {"promotion_requires": ["schema", "correctness", "benchmark_repro", "profile_attribution"]},
        "invalid_when": ["evidence files missing", "target fingerprint missing for performance claims"],
        "action": {"decision": args.decision, "task_dir": str(task)},
        "evidence": {"status": "quarantine", "reports_dir": str(task / "reports")},
        "lineage": {"source": "agent_task", "promotion_state": "quarantine", "created_at": datetime.now(timezone.utc).isoformat()},
        "tags": ["trajectory", args.decision.lower()],
    }
    out = root / "kb" / "quarantine" / f"{payload['record_id']}.json"
    write_json(out, payload)
    (task / "DECISION.md").write_text(f"# Decision\n\nDecision: {args.decision}\n\nQuarantine record: `{out}`\n", encoding="utf-8")
    print(f"Wrote {out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
