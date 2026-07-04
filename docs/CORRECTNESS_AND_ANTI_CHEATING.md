# Correctness and anti-cheating harness

Correctness is the first production gate. A fast incorrect kernel is a failed artifact.

## Correctness dimensions

The correctness suite should cover:

| Dimension | Required cases |
|---|---|
| Shape | minimum, zero/empty if allowed, prime dimensions, tile-1/tile/tile+1, long rows, tall matrices |
| Dtype | fp32, fp16, bf16 and integer types where relevant |
| Layout | contiguous, transposed, non-contiguous, storage offset and alignment variants when supported |
| Values | zeros, constants, large values, small values, NaN/Inf when semantics define them |
| Numerical tolerance | dtype-specific `atol`, `rtol`, and special rules for reductions |
| Determinism | repeated execution with same inputs |
| Memory safety | guard buffers, out-of-bounds detection and timeout |
| Gradients | backward and gradcheck when the operator contract requires them |

## Anti-cheating checks

The harness should reject candidates that:

- call PyTorch, NumPy, cuBLAS, cuDNN, CANN, or another library when the OpSpec forbids composition;
- hardcode outputs for visible shapes or seeds;
- skip computation for specific sizes;
- modify reference code, input generation, tolerances, or benchmark timing;
- read uninitialized memory that happens to match a visible test;
- pass only contiguous tensors when the OpSpec requires strided tensors;
- use CPU fallback in a GPU/NPU kernel task.

## Hidden tests

Visible tests help the agent debug. Hidden tests prevent overfitting. Keep hidden shapes, seeds, and edge cases outside the agent context.

## Correctness report format

A correctness report should include:

```json
{
  "status": "pass|fail",
  "op_id": "op.softmax.rowwise.v1",
  "candidate_id": "...",
  "target_id": "...",
  "tests_run": 128,
  "tests_failed": 0,
  "max_abs_error": 0.0,
  "max_rel_error": 0.0,
  "failed_cases": [],
  "anti_cheating": {
    "framework_fallback": "pass",
    "hardcoded_shape_scan": "pass"
  }
}
```

## Correctness-to-knowledge writeback

When a correctness failure reveals a reusable trap, store it as a `failure_signature` record. Include the failing shape, dtype, layout, error, suspected cause, and fix.
