# CLAUDE.md — Operator KB Forge

Use this repository as an execution-bound knowledge base for operator generation and optimization.

## Operating rules

- Treat `docs/AGENT_WORKFLOW.md` as the primary workflow.
- Use `.claude/skills/operator-kb/SKILL.md` for task-specific retrieval and writeback behavior.
- Keep the agent in the current phase. Do not skip correctness to optimize speed.
- Never edit reference, hidden tests, timing harness, or scripts that decide pass/fail.
- Use `scripts/make_context_packet.py` to create the compact context packet for the current phase.
- Store hypotheses in `kb/quarantine/`, not in `kb/registry/`.
- If a required fact is missing, write `NEEDS_EVIDENCE` rather than inventing it.

## Phase commands

```bash
python scripts/query_kb.py --op <op> --backend <backend> --stage <generation|compile|correctness|perf|autotune>
python scripts/validate_records.py
python scripts/diagnose_profile.py --profile <profile.json>
python scripts/record_result.py --task-dir <task> --decision KEEP|DISCARD|FAIL
```
