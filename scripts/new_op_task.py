#!/usr/bin/env python3
from __future__ import annotations
import sys
from pathlib import Path as _Path
sys.path.insert(0, str(_Path(__file__).resolve().parents[1]))

import argparse
import shutil
from pathlib import Path

from operator_kb.retrieval import find_contract
from operator_kb.utils import write_json


def main() -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--op", required=True)
    p.add_argument("--backend", required=True)
    p.add_argument("--target")
    p.add_argument("--out", required=True)
    p.add_argument("--root", default=str(Path(__file__).resolve().parents[1]))
    args = p.parse_args()
    root = Path(args.root)
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    contract = find_contract(root, args.op)
    if not contract:
        raise SystemExit(f"No contract found for op {args.op}")
    contract.pop("_path", None)
    write_json(out / "opspec.json", contract)
    if args.target:
        shutil.copy2(args.target, out / "target.json")
    (out / "candidates").mkdir(exist_ok=True)
    (out / "reports").mkdir(exist_ok=True)
    (out / "PLAN.md").write_text("# Plan\n\n- Phase: SPEC\n- Next: retrieve generation context.\n", encoding="utf-8")
    (out / "AGENT_TASK.md").write_text(f"""# Operator task: {args.op} on {args.backend}

Follow the repository `AGENTS.md` / `CLAUDE.md` rules.

## Current phase

SPEC

## Required commands

```bash
python scripts/make_context_packet.py --op {args.op} --backend {args.backend} --stage generation --output {out}/context_generation.md
```

## Workspace rules

- Edit only files under `{out}` unless explicitly asked.
- Do not edit `opspec.json` after candidate generation unless the human confirms the contract was wrong.
- Put candidate code under `{out}/candidates/`.
- Put evidence under `{out}/reports/`.
""", encoding="utf-8")
    print(f"Created task at {out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
