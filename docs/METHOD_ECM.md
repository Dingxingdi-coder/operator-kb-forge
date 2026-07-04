# Evidence Capsule Memory method

Evidence Capsule Memory (ECM) is the knowledge method implemented by this repository.

## Problem

A normal RAG knowledge base helps a Coding Agent recall APIs and examples. It does not reliably reduce wrong turns in kernel optimization because most wrong turns are not caused by missing prose. They are caused by missing execution evidence, invalid shape assumptions, benchmark noise, backend-specific constraints, and stale optimization heuristics.

## ECM design

ECM stores each reusable lesson as a capsule:

```json
{
  "kind": "optimization_skill",
  "id": "skill.softmax.row_fit_sram.triton.v1",
  "trigger": {
    "operator_family": "softmax",
    "stage": "perf",
    "symptoms": ["memory_bound", "one_row_per_program"],
    "shape_bucket": "M_large_N_fits_sram"
  },
  "action": {
    "summary": "Fuse max, exp, sum, and normalize in one row kernel.",
    "edit_pattern": "Use tl.max/tl.sum over BLOCK_N and mask columns >= N."
  },
  "guards": {
    "backends": ["triton"],
    "dtypes": ["fp16", "bf16", "fp32"]
  },
  "invalid_when": ["row does not fit in SRAM", "requires exact fp64 accumulation"],
  "evidence": {
    "status": "seed",
    "source_refs": ["triton_tutorial_02_fused_softmax"]
  }
}
```

## Capsule types

| Type | Purpose |
|---|---|
| `contract` | Defines semantics and test obligations. |
| `constraint` | Defines backend and hardware rules. |
| `template` | Provides a legal starting structure. |
| `failure_signature` | Maps compile/runtime/correctness errors to fixes. |
| `optimization_skill` | Maps bottleneck symptoms to edits and tuning knobs. |
| `profile_record` | Stores real hardware profile and benchmark evidence. |
| `trajectory_record` | Stores bad-to-good or good-to-better diffs. |
| `stop_capsule` | Stops search when headroom is low or repeated attempts fail. |

## What is new in ECM

ECM adds three mechanisms on top of common RAG.

### 1. Stage-typed retrieval

Every query includes `stage`. This prevents the agent from receiving performance tricks during initial correctness repair or verbose API docs during profile diagnosis.

### 2. Causal bad-to-good records

A successful optimized kernel is not enough. ECM stores the failed predecessor, the diff, the profile change, and the validity guard. This record is more useful to a Coding Agent than the final code alone because it shows what action caused the improvement.

### 3. Quarantine-first self-evolution

LLM-generated summaries and performance claims never enter the main registry directly. They enter quarantine with a confidence level. CI or human review promotes them after reproducible evidence exists.

## Retrieval policy by phase

| Stage | Retrieve | Do not retrieve |
|---|---|---|
| `generation` | OpSpec, templates, same-family exemplars, hard constraints | Long profiler logs, aggressive tuning records |
| `compile` | Error signatures, API legality, minimal working examples | Unrelated optimization papers |
| `correctness` | Test matrix, numerical traps, mask/index failures | Latency-only records |
| `perf` | Profile symptom skills, measured trajectories, roofline notes | Raw full NCU logs |
| `autotune` | Knob ranges, prior best configs, invalid configs | General documentation |
| `writeback` | Promotion checklist and evidence schema | New unsupported claims |

## Token and time reduction strategy

ECM reduces cost through four controls:

1. `tabu` failure signatures prevent repeated attempts.
2. Stage-typed retrieval keeps context small.
3. Stop capsules prevent search when the candidate is already near baseline limits or when repeated profile symptoms do not change.
4. Structured profile diagnosis converts thousands of profiler counters into a small set of actions.

## Backend and agent independence

ECM records store backend fields as metadata. A softmax optimization skill can have a portable concept field and backend-specific implementations. Codex, Claude Code, Cursor, Gemini CLI, or a custom agent all receive the same Markdown/JSON context packet.
