# Initial materials

This document lists the seed materials included in this repository and the materials that should be downloaded when a networked environment is available.

## Downloaded into this repository

| Path | Source | Purpose |
|---|---|---|
| `materials/raw/triton/01-vector-add.py` | Triton tutorial | Basic launch and pointer arithmetic. |
| `materials/raw/triton/02-fused-softmax.py` | Triton tutorial | Row-wise fused softmax pattern. |
| `materials/raw/triton/03-matrix-multiplication.py` | Triton tutorial | Blocked matmul, grouped ordering and autotune. |
| `materials/raw/triton/05-layer-norm.py` | Triton tutorial | LayerNorm reduction and backward pattern. |
| `materials/raw/cutlass/cutlass_cute_01_layout.md` | CUTLASS/CuTe docs | Layout algebra and thread/data layout concepts. |
| `materials/raw/ascend/AscendOpGenAgent_README.md` | AscendOpGenAgent | Ascend operator generation workflow reference. |
| `materials/project_research/` | Uploaded project sources | Local research sources used to design this repository. |

## Manifest-only materials

Some materials are listed in `materials/manifests/seed_materials.json` but not downloaded in this execution environment. Download them with:

```bash
python scripts/download_seed_materials.py --manifest materials/manifests/seed_materials.json
```

If a file fails because of content-type or network restrictions, use the URL in the manifest and save it under the specified `target_path`.

## Recommended NVIDIA seed set

The first H20 knowledge base should include:

- CUDA Samples: `vectorAdd`, `matrixMul`, `reduction`, `transpose`.
- Triton tutorials: vector add, fused softmax, matmul, layer norm, persistent matmul and fused attention.
- CUTLASS/CuTe docs and examples: layout, tensor, copy, MMA, Hopper/SM90 examples.
- Nsight Compute CLI and profiling guide.
- PyTorch `torch.compile` and Triton integration references.

## Recommended cross-backend seed set

- AscendOpGenAgent and Triton-Ascend examples.
- MultiKernelBench tasks for CUDA, AscendC and Pallas.
- Open Code Review as an example of structured agent review workflow.
- AutoSci as an example of memory-centric long-horizon agent organization.

## Licensing note

The manifest records source URLs and license hints. Verify licenses before copying large external repositories into a production knowledge base. Prefer storing source URLs and content hashes for third-party material unless redistribution is clearly permitted.
