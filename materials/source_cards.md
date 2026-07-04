# Source cards

This file records sources used to seed the repository. Use the URLs to refresh materials and verify licenses.

| Source | URL | Local status | Use |
|---|---|---|---|
| Triton tutorials | https://github.com/triton-lang/triton/tree/main/python/tutorials | downloaded selected files | CUDA/Triton patterns for vector add, softmax, matmul, layernorm |
| NVIDIA CUDA Samples | https://github.com/NVIDIA/cuda-samples | manifest only for selected files | CUDA baseline samples |
| CUTLASS / CuTe | https://github.com/NVIDIA/cutlass | downloaded selected CuTe layout doc | CuTe layout and tiling concepts |
| Nsight Compute CLI docs | https://docs.nvidia.com/nsight-compute/NsightComputeCli/index.html | manifest/reference only | Profiling command design |
| AscendOpGenAgent | https://github.com/Just-it/AscendOpGenAgent | README downloaded | Ascend agent workflow and AutoResearch inspiration |
| AutoSci | https://github.com/skyllwt/AutoSci | manifest/reference only | Memory-centric long-horizon agent design |
| Open Code Review | https://github.com/alibaba/open-code-review | manifest/reference only | Structured agent review workflow |
```

## Refresh command

```bash
python scripts/download_seed_materials.py --manifest materials/manifests/seed_materials.json
```
