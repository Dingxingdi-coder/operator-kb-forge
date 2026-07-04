# Design rationale and expected effect

This document explains why the repository uses Evidence Capsule Memory (ECM) instead of a conventional document RAG system.

## Design objective

The knowledge base should help a Coding Agent produce a correct and fast kernel with fewer wrong turns. A wrong turn is any action that consumes time, tokens, compile attempts, correctness attempts, benchmark attempts, or profile attempts without improving the final candidate. Common wrong turns include repeated API mistakes, unmasked tails, invalid layout assumptions, premature tiling search, using the wrong profiler signal, and reusing tuning records from an incompatible target.

## Why a normal RAG library is insufficient

A normal RAG system stores documents and retrieves relevant paragraphs. That helps with API recall but fails in four common cases:

1. The retrieved paragraph is true but not applicable to the current shape, dtype, backend, or toolchain.
2. The retrieved code is fast for one target but illegal or slow for another target.
3. The retrieved optimization advice is useful only after correctness passes.
4. The retrieved performance claim lacks the environment and measurement protocol that made it true.

ECM solves these problems by storing applicability guards, invalid conditions, evidence, and lineage with every record.

## Novel parts of the method

### Stage-typed context packets

The agent receives a different context packet in each phase. The generation packet contains OpSpec, legal templates, and hard constraints. The compile packet contains error signatures and minimal repair examples. The correctness packet contains fuzz cases and numerical traps. The performance packet contains profile symptoms and optimization skills. This reduces prompt size and prevents the model from applying a performance trick before it has a correct candidate.

### Causal skills rather than final kernels

A final optimized kernel is hard to transfer. A causal skill transfers better. ECM stores:

- the trigger condition;
- the bad pattern or bottleneck;
- the edit that fixed it;
- the before/after measurement;
- the shape, dtype, backend, chip, and toolchain guard;
- the known counterexamples.

This makes the record usable by Codex, Claude Code, or any other agent because the record explains the action, not just the result.

### Quarantine-first self-evolution

Every new record starts in quarantine. This prevents the knowledge base from learning false lessons from one noisy benchmark, one weak correctness test, or one hallucinated summary. Promotion requires schema validation, correctness, repeat benchmark, profile attribution, target fingerprint, and review.

### Cost-aware stop capsules

ECM stores stop rules. A stop capsule tells the agent when to stop a search branch because headroom is low, repeated failures are identical, or a profile symptom did not change after multiple edits. This directly targets the user's requirement: same quality with less time and fewer tokens.

## Expected effects

The expected benefits should appear in measurable counters:

| Metric | Expected change | Reason |
|---|---:|---|
| Compile attempts to first runnable candidate | lower | compile error signatures and backend constraints prevent repeated API mistakes |
| Correctness attempts to first passing candidate | lower | OpSpec-driven fuzz matrix and failure records highlight masks, dtype accumulation, and layout traps |
| Performance attempts before useful profile | lower | performance phase starts only after correctness, and profile diagnosis returns limited action options |
| Repeated failure signatures | much lower | task-local tabu list and long-term failure records block repeated paths |
| Token usage per successful task | lower | context packets are stage-specific and concise |
| Time to first KEEP record | lower after warm-up | prior trajectories and tuning records become reusable |

The first task in a new backend may cost more than a plain prompt because the system records evidence. Later tasks in the same operator family should amortize that cost.

## Failure modes and mitigations

| Failure mode | Mitigation |
|---|---|
| Stale tuning record reused on a new driver | target fingerprint and toolchain guard |
| Agent learns a false speedup from noisy timing | repeat benchmark and quarantine promotion |
| Agent overfits visible tests | hidden seeds, shape fuzzing, anti-cheating checks |
| Knowledge retrieval returns irrelevant records | hard filters and invalid_when clauses |
| Profile output overwhelms context | symptom-to-skill summarization |
| Long task drifts from original goal | state machine and PLAN/DECISION files |

## Why this is backend independent

The portable part is the evidence model. A backend contributes constraints, templates, adapters, profiler parsers, and tuning records. The workflow remains the same. H20 is only the first target because CUDA/Triton seed material is abundant. Ascend, AMD, Intel, TPU/Pallas, and NKI can reuse the control plane and add backend-specific knowledge.

## Why this is agent independent

The agent interface is Markdown and JSON. Codex can read `AGENTS.md`. Claude Code can read `CLAUDE.md` and `SKILL.md`. Other agents can read `AGENT_TASK.md` and `context.md`. The state machine, validation, and retrieval live in scripts, not in a proprietary agent feature.
