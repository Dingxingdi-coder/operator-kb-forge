---
name: operator-kb
description: Use this skill for deep-learning operator generation, correctness repair, profiling diagnosis, autotuning, and knowledge writeback.
---

# Operator KB skill

Use this skill when the task involves CUDA, Triton, CuTe, HIP, AscendC, Triton-Ascend, Pallas, NKI, MLIR, XLA, or other kernel/operator generation and optimization.

## Required behavior

1. Normalize the task into an OpSpec.
2. Retrieve only phase-relevant knowledge.
3. Generate or edit candidate code inside the task workspace.
4. Preserve evidence: compile logs, correctness reports, benchmark samples, profile reports, and diffs.
5. Write new knowledge only to quarantine unless an external human or CI promotion step approves it.

## Retrieval command

```bash
python scripts/make_context_packet.py --op "$OP" --backend "$BACKEND" --stage "$STAGE" --output context.md
```

## Decision command

```bash
python scripts/record_result.py --task-dir "$TASK_DIR" --decision KEEP|DISCARD|FAIL
```

## Do-not rules

- Do not replace a kernel with a framework/library call unless the OpSpec explicitly allows composition.
- Do not hardcode hidden shapes, seeds, or benchmark values.
- Do not relax tolerances, delete edge cases, or skip non-contiguous tests.
- Do not reuse a skill if its `invalid_when` clause matches the current task.
