# Backend porting guide

This guide explains how to port the knowledge base from NVIDIA H20 to another backend such as Ascend NPU, AMD GPU, Intel GPU, TPU/Pallas, or AWS Trainium/NKI.

## Porting principle

Port the control plane, not the low-level kernel code. The reusable assets are OpSpec, correctness harness, state machine, retrieval policy, writeback schema, ranking, and CI. Backend-specific assets are constraints, templates, profiler parsers, compiler error signatures, and tuning knob ranges.

## Porting checklist

1. Create a target schema file in `kb/targets/`.
2. Add backend constraints in `kb/constraints/`.
3. Implement or wrap a `BackendAdapter`.
4. Add compile error signatures in `kb/failures/`.
5. Add minimal templates in `kb/templates/<backend>/`.
6. Add profiler symptom mapping in `kb/skills/`.
7. Run smoke tasks: elementwise, reduction, softmax.
8. Add dynamic shape and non-contiguous tests.
9. Write first bad-to-good trajectories into quarantine.
10. Promote only after repeat validation.

## Backend adapter contract

A backend adapter must implement:

```python
class BackendAdapter(Protocol):
    def compile(self, candidate, spec, target): ...
    def run_correctness(self, compiled, spec, target): ...
    def benchmark(self, compiled, spec, target): ...
    def profile(self, compiled, spec, target): ...
```

The adapter returns structured reports. It must not return raw logs as the only signal.

## Ascend NPU port

For Ascend, store separate knowledge for host-side tiling and device kernel code. Many failures involve UB/L1/L0 movement, alignment, tiling, AI Core parallelism, CANN version differences, and msProf interpretation. Start with Triton-Ascend or a constrained DSL if direct AscendC generation is unstable.

Recommended seed assets:

- AscendOpGenAgent README and AutoResearch state machine.
- Triton-Ascend documentation and examples.
- CANN AscendC operator samples.
- msProf profile examples.
- MultiKernelBench or NPUKernelBench tasks.

## AMD GPU port

For AMD, keep `triton` and `hip` knowledge separate even when source looks similar. Record wavefront size, MFMA availability, LDS constraints, ROCm version, and Triton AMD backend version. Do not reuse NVIDIA `num_warps` or shared-memory assumptions without a measurement.

## Intel GPU port

For Intel, add explicit constraints for subgroup, GRF, SLM, and XPU-specific Triton behavior. Store compiler failure signatures aggressively because model priors are weaker than CUDA/Triton priors.

## TPU/Pallas port

For TPU/Pallas, prefer high-level Pallas custom kernels or XLA/StableHLO lowering records. Store shape polymorphism, sharding, program IDs, memory spaces, and XProf symptoms. Do not ask the agent to infer TPU memory hierarchy from CUDA examples.

## Trainium/NKI port

For Trainium, separate NKI language constraints from kernel optimization skills. Store slow-fast pairs and profile symptoms as trajectory records.

## What should remain unchanged

- `OpSpec` schema
- correctness hard gate
- phase state machine
- quarantine writeback
- ranking formula
- cost accounting
- anti-cheating rules
- documentation structure
