# First experiment plan

This plan evaluates whether the knowledge base helps a Coding Agent generate correct and fast kernels while spending fewer turns, less time, and fewer tokens.

## Hypothesis

A stage-aware evidence knowledge base reduces wrong turns compared with a plain prompt baseline. It should improve:

- compile pass rate
- correctness pass rate
- time to first correct candidate
- time to first candidate faster than baseline
- number of repeated failure signatures
- token cost per successful KEEP record

## Experimental groups

| Group | Description |
|---|---|
| `P0` | Plain prompt with OpSpec only. |
| `R1` | OpSpec + document snippets. |
| `E2` | Full ECM retrieval: contracts, constraints, failures, skills, profiles and tabu memory. |
| `E3` | ECM + writeback from prior tasks. |

## Initial task set

| Family | Tasks | Metrics |
|---|---|---|
| elementwise | vector add, bias+gelu | correctness, memory bandwidth |
| reduction | sum, max, argmax | masks, edge shapes |
| softmax | row softmax, masked softmax | fusion, bandwidth |
| norm | layernorm, rmsnorm | reductions and dtype accumulation |
| matmul | fp16 matmul, matmul+bias | tensor core use and autotune |

## Baselines

Use at least:

1. PyTorch eager.
2. `torch.compile` / TorchInductor when available.
3. Existing Triton tutorial or vendor sample where applicable.
4. Expert kernel if available.

## Required measurements

For each run, record:

- agent name and version
- model name and version, if available
- wall time
- token usage, if available
- candidates generated
- compile attempts
- correctness attempts
- benchmark attempts
- profile attempts
- final decision
- speedup against each baseline
- p50/p95 latency
- test matrix coverage
- failure signatures observed

## Success criteria

For the first milestone, `E2` should show:

- lower median time to first correct candidate than `P0`
- fewer repeated compile/correctness failures than `P0`
- no increase in false-correct candidates
- at least equal best-candidate performance under the same search budget

For the second milestone, `E3` should outperform `E2` on later tasks from the same operator family, showing that writeback is useful.

## Anti-cheating checks

- hidden shapes and seeds
- non-contiguous tensors where the OpSpec allows them
- guard buffers for out-of-bounds writes
- static analysis for framework fallback calls
- repeated benchmark under randomized order
- clean rebuild after candidate selection

## Cost accounting

Cost is part of the objective. A candidate that is 2% faster but costs 5x more search time may not be preferable for routine operator coverage. Store cost metrics in profile and trajectory records.
