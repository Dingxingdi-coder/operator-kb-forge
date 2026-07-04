# AGENTS.md — Operator KB Forge

This repository contains an executable knowledge base for automatic deep-learning operator generation and optimization.

## Mandatory workflow

1. Read `README.md`, `docs/AGENT_WORKFLOW.md`, and the current task's `AGENT_TASK.md` before editing code.
2. Convert every request into an `OpSpec` before writing a kernel.
3. Query the knowledge base with `scripts/query_kb.py` or `scripts/make_context_packet.py` before generating or modifying a candidate.
4. Follow the state machine: `SPEC -> DRAFT -> COMPILE -> CORRECTNESS -> PERF -> AUTOTUNE -> RANK -> WRITEBACK`.
5. Do not perform performance optimization before the candidate passes correctness.
6. Do not claim speedup unless a benchmark report exists in the task directory.
7. Do not edit reference implementations, hidden tests, harness code, or benchmark timing code to make a candidate pass.
8. If real hardware is unavailable, mark performance and correctness claims as `UNVERIFIED`.
9. Write all generated knowledge to `kb/quarantine/` first. Do not write directly to `kb/registry/`.
10. Keep changes small and auditable. Prefer minimal diffs during repair loops.

## Useful commands

```bash
python scripts/validate_records.py
python scripts/query_kb.py --op softmax --backend triton --stage generation
python scripts/make_context_packet.py --op softmax --backend triton --stage perf --output context.md
python scripts/diagnose_profile.py --profile examples/profile_reports/ncu_softmax_memory_bound.json
python scripts/new_op_task.py --op softmax --backend triton --out tasks/softmax_local
```

## Done means

A kernel generation task is done only when the task directory contains:

- `opspec.json`
- candidate source code
- compile report
- correctness report
- benchmark report, if a real target is available
- profile report for performance claims
- `DECISION.md` explaining KEEP, DISCARD, or FAIL

When in doubt, preserve evidence and state uncertainty.
