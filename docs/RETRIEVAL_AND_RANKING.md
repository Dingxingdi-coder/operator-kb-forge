# Retrieval and ranking design

This document explains how the knowledge base retrieves context and ranks candidate kernels.

## Retrieval inputs

Every retrieval query should include these fields when available:

- operator family;
- backend;
- stage;
- dtype;
- layout;
- shape or shape bucket;
- target fingerprint;
- current error signature or profile symptom;
- optimization goal, such as `compile_fast`, `correct`, `run_fast`, `low_mem`, or `stable`.

## Retrieval stages

Retrieval runs in four steps.

### 1. Hard filter

The hard filter removes records that cannot apply. For example, a Triton-only skill should not appear in an AscendC compile repair packet. A profile record measured on one toolchain should not become a performance proof for another toolchain.

### 2. Lexical and semantic recall

The current implementation uses lightweight token scoring. Production deployments can replace this layer with BM25, dense embeddings, a graph database, or MCP-backed search.

### 3. Structured re-ranking

The re-ranker should prefer records with:

- matching backend and target;
- matching operator family;
- matching dtype and layout;
- matching shape bucket;
- measured evidence over seed evidence;
- recent toolchain compatibility;
- lower failure rate;
- successful promotion state.

### 4. Context packing

The context packer converts records into a concise Markdown packet. It includes summaries, actions, invalid conditions, do-not rules, and phase exit criteria. It does not include entire profiler logs or full external documents.

## Candidate ranking

Correctness is a hard gate. Only correct candidates can enter ranking.

A practical ranking function is:

```text
score = workload_weighted_log_speedup
      - shape_variance_penalty
      - compile_time_penalty
      - complexity_penalty
      - target_specificity_penalty
```

The ranking report should also maintain a Pareto set instead of only one winner. A slightly slower kernel may be preferable if it supports more shapes, compiles faster, or uses simpler code.

## Required fields in a ranking report

- candidate ID and source hash;
- OpSpec ID;
- target fingerprint;
- baseline IDs;
- shape/dtype/layout set;
- correctness report path;
- latency samples and p50/p95;
- profile report path;
- compile time;
- code complexity notes;
- decision and reason.

## Stop criteria

Stop or branch when:

- no candidate passes correctness after the configured repair budget;
- the same failure signature appears repeatedly;
- profile symptoms do not change after multiple edits;
- the candidate is near a configured roofline or baseline headroom;
- benchmark variance is too high for a reliable decision.
