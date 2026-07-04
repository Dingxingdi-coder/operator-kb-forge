# Architecture

This document describes the repository architecture for an agent-agnostic, backend-agnostic operator knowledge base.

## Summary

The system separates the **control plane** from the **coding agent**. The control plane owns schema validation, retrieval, compilation, correctness, profiling, ranking, and writeback. The coding agent only proposes plans, edits candidate code, diagnoses failures, and explains tradeoffs. This separation prevents the agent from changing acceptance criteria during a long task.

```mermaid
flowchart TD
  A[PyTorch reference / math / existing kernel] --> B[OpSpec]
  B --> C[Stage-aware retrieval]
  C --> D[Agent planner]
  D --> E[Candidate generator]
  E --> F[Compile adapter]
  F -->|fail| G[Compile repair memory]
  G --> D
  F -->|pass| H[Correctness hard gate]
  H -->|fail| I[Semantic failure memory]
  I --> D
  H -->|pass| J[Benchmark + profile]
  J --> K[Symptom-to-skill diagnosis]
  K --> D
  J --> L[Pareto ranking]
  L --> M[Quarantine writeback]
  M --> N[Promotion CI]
  N --> O[Registry]
```

## Key abstraction: evidence capsule

An evidence capsule is the smallest reusable knowledge unit. It has:

- `trigger`: when to consider the capsule.
- `action`: what change to make or what rule to apply.
- `evidence`: compile, correctness, benchmark, and profile support.
- `guards`: shape, dtype, layout, backend, chip, and toolchain constraints.
- `invalid_when`: known failure conditions.
- `lineage`: source file, task run, parent candidate, and decision.

The agent never receives the full knowledge base. The retrieval layer converts several relevant records into a compact context packet.

## Main components

### OpSpec layer

`OpSpec` describes the operator contract. It includes function signature, shape rules, dtype rules, layout rules, numerical tolerance, aliasing, gradient behavior, and test matrix. An OpSpec is intentionally independent of CUDA, AscendC, or any other backend.

### Target layer

`TargetFingerprint` describes the backend and environment. It includes vendor, backend, chip name, architecture, driver/runtime versions, compiler versions, profiler versions, memory limits, and measurement configuration. The target fingerprint prevents a tuning record from being reused across incompatible environments.

### Retrieval layer

Retrieval is hybrid:

1. Hard filters: backend, stage, operator family, dtype, layout, shape bucket, toolchain.
2. Lexical retrieval: token overlap and lightweight BM25-style scoring over descriptions, triggers, and errors.
3. Structured re-ranking: evidence strength, target match, recency, success rate, failure rate, and goal.

The implementation in `operator_kb/retrieval.py` is deliberately dependency-light. It can later be replaced with LanceDB, SQLite FTS, Elasticsearch, pgvector, Neo4j, or a custom MCP service.

### Harness layer

`operator_kb/harness/contracts.py` defines a `BackendAdapter` protocol:

```python
compile(source, spec, target) -> CompileReport
run_correctness(binary, spec, target) -> CorrectnessReport
benchmark(binary, spec, target) -> BenchmarkReport
profile(binary, spec, target) -> ProfileReport
```

Concrete adapters can wrap CUDA, Triton, CuTe, HIP, AscendC, Triton-Ascend, Pallas, NKI, XLA, or TVM. The current repository includes stubs and command builders, not vendor-specific runtime assumptions.

### Writeback layer

All new records enter `kb/quarantine/`. Promotion requires:

1. Schema validation.
2. Reference correctness pass.
3. Anti-cheating checks.
4. Repeated benchmark samples.
5. Profile attribution.
6. Target and toolchain fingerprint.
7. Human or CI approval.

## State machine

| Phase | Allowed agent action | Required evidence before exit |
|---|---|---|
| `SPEC` | Complete or refine OpSpec | Valid schema and reference oracle |
| `DRAFT` | Generate conservative candidate | Source code and candidate manifest |
| `COMPILE` | Repair syntax/API/resource errors | Compile report with success |
| `CORRECTNESS` | Repair indexing, masks, dtype, semantics | Correctness report with test matrix |
| `PERF` | Apply profile-driven structural rewrites | Benchmark and profile report |
| `AUTOTUNE` | Search knobs with fixed semantics | Tuning record and repeated timing |
| `RANK` | Select Pareto candidate | Ranking report |
| `WRITEBACK` | Write quarantine records | Decision record |

## Why this design is backend independent

The knowledge base stores backend-specific facts under typed targets and constraints, but the workflow itself uses portable concepts: contract, candidate, compile, correctness, benchmark, profile, rank, writeback. A new backend only needs an adapter and a constraint pack. The agent workflow does not change.
