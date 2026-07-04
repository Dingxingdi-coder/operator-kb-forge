# Agent workflow

This document tells a Coding Agent how to use the knowledge base.

## Workflow summary

Start every task by creating or reading an OpSpec. Do not write kernel code until the contract is explicit. Then work through the state machine one phase at a time.

```text
SPEC -> DRAFT -> COMPILE -> CORRECTNESS -> PERF -> AUTOTUNE -> RANK -> WRITEBACK
```

## Step 1: Create or load an OpSpec

Use an existing contract from `kb/contracts/ops/` or create a task-local `opspec.json`.

```bash
python scripts/new_op_task.py --op softmax --backend triton --out tasks/softmax_h20_001
```

The OpSpec must define:

- inputs and outputs
- shape relationships
- dtype and accumulation rules
- layout and stride requirements
- broadcast and alias behavior
- tolerance and deterministic behavior
- test matrix
- allowed composition or library calls

## Step 2: Retrieve phase context

Generate a compact context packet:

```bash
python scripts/make_context_packet.py \
  --op softmax \
  --backend triton \
  --stage generation \
  --dtype fp16 \
  --shape 4096x4096 \
  --output tasks/softmax_h20_001/context_generation.md
```

Read the context packet before editing.

## Step 3: Generate a conservative candidate

In the first candidate, prefer correctness over speed. Avoid aggressive tiling, approximate math, multi-stage reductions, or shape-specialized dispatch unless the OpSpec requires them.

## Step 4: Compile and repair

After compile failure, do not rewrite the entire candidate. Classify the error and make the smallest useful edit. Use `kb/failures/` and stage `compile` retrieval.

## Step 5: Pass correctness hard gate

Correctness is a hard gate. A candidate must pass the full test matrix before any performance claim.

Test edge cases include:

- tile boundary: `tile-1`, `tile`, `tile+1`
- prime dimensions
- non-contiguous tensors
- broadcast shapes
- NaN/Inf, if the OpSpec requires them
- deterministic repeatability
- hidden seeds and anti-cheating checks

## Step 6: Optimize using profile symptoms

After correctness passes, profile the candidate. Convert raw profile data into symptoms:

- memory-bound
- uncoalesced global load/store
- low occupancy from register pressure
- shared-memory bank conflicts
- tensor core underuse
- launch overhead
- synchronization stalls

Use `scripts/diagnose_profile.py` to map symptoms to skills.

## Step 7: Autotune knobs

Only autotune after the structure is correct. Search knobs such as block sizes, `num_warps`, stages, vector width, and split-K. Record both winning and losing configs because invalid configs prevent future wrong turns.

## Step 8: Rank candidates

Rank only correct candidates. Use workload-weighted speedup, p95 stability, compilation cost, complexity, and coverage.

## Step 9: Write back knowledge

Write a decision:

```bash
python scripts/record_result.py --task-dir tasks/softmax_h20_001 --decision KEEP
```

The command creates a quarantine record. A separate promotion step moves validated records to `kb/registry/`.

## Agent anti-cheating rules

Never do the following:

- call PyTorch, NumPy, cuBLAS, CANN, or another library inside a custom kernel wrapper unless the OpSpec explicitly allows composition
- hardcode outputs for visible test data
- narrow shape support without updating guards
- relax tolerance to pass tests
- edit reference code, hidden tests, benchmark timer, or pass/fail scripts
- report performance from a failed correctness run
- treat a single timing sample as a stable benchmark

## Output format for task decisions

`DECISION.md` should include:

```markdown
# Decision

Decision: KEEP | DISCARD | FAIL

## Evidence

- Compile report: path
- Correctness report: path
- Benchmark report: path
- Profile report: path

## What changed

Describe the algorithmic or implementation change.

## Why this decision

Explain correctness, performance, stability, and risks.

## Reusable knowledge

List any skill, failure signature, or tuning record that should enter quarantine.
```
