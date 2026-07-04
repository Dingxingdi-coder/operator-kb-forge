# NVIDIA H20 bootstrap guide

This guide explains how to cold-start the knowledge base on NVIDIA H20 while preserving backend independence.

## Scope

This guide covers local repository setup, target fingerprinting, initial knowledge ingestion, and the first experiment loop for CUDA/Triton kernels on H20. It does not claim specific H20 performance numbers. The repository treats hardware properties as measurements to collect with `collect_target_fingerprint.py`, `nvidia-smi`, CUDA runtime APIs, and profiler reports.

## Step 1: Create the environment

Install a CUDA/PyTorch/Triton stack that supports the local H20 environment. Then install this repository:

```bash
git clone <this-repo>
cd operator-kb-forge
python -m venv .venv
source .venv/bin/activate
pip install -e .
```

## Step 2: Collect target fingerprint

Run:

```bash
python scripts/collect_target_fingerprint.py \
  --backend nvidia-cuda \
  --output kb/targets/local_h20.json
```

The script records whatever it can find without failing when a tool is absent. On a real system, enrich the output with:

- GPU name and UUID
- driver and CUDA runtime versions
- compiler version
- Triton version
- Nsight Compute version
- clock and power configuration
- visible devices
- MIG configuration, if applicable

## Step 3: Build the initial H20 knowledge set

Use the seed material manifest:

```bash
python scripts/download_seed_materials.py --manifest materials/manifests/seed_materials.json
```

Then validate the knowledge base:

```bash
python scripts/validate_records.py
```

## Step 4: Select first operator set

Start with operators that have clear correctness oracles and representative deep-learning value:

| Operator | Why start here | Primary backend |
|---|---|---|
| vector add / elementwise | validates harness and launch mechanics | CUDA, Triton |
| reduction sum/max | exposes mask and reduction correctness | CUDA, Triton |
| softmax | bandwidth-bound fusion and row-fit SRAM pattern | Triton |
| layernorm / rmsnorm | reduction + elementwise fusion | Triton, CUDA |
| matmul | autotune, tensor core, layout, L2 reuse | Triton, CuTe |

## Step 5: Run a single task

```bash
python scripts/new_op_task.py --op softmax --backend triton --target kb/targets/local_h20.json --out tasks/softmax_h20_001
python scripts/make_context_packet.py --op softmax --backend triton --stage generation --output tasks/softmax_h20_001/context.md
```

Give `tasks/softmax_h20_001/AGENT_TASK.md` and `context.md` to the Coding Agent.

## Step 6: Measure cost

Track not only correctness and latency, but also search cost:

- wall-clock time
- number of agent turns
- token count, if available
- number of candidates
- compile attempts
- correctness attempts
- benchmark/profile attempts
- duplicate or repeated failure signatures

The goal is not only to find a fast kernel. The goal is to find a fast kernel with fewer wrong turns.

## Step 7: Promote verified H20 records

After a task succeeds, keep records in `kb/quarantine/` until they pass repeat validation. Then promote stable records into:

- `kb/registry/profiles/`
- `kb/registry/skills/`
- `kb/registry/failures/`
- `kb/registry/tuning/`

## H20-specific caution

Do not treat a tuning record as portable because it came from a Hopper-class GPU. H20, H100, H200, and other Hopper-family devices may differ in memory capacity, enabled compute, bandwidth, clocks, firmware, driver, and deployment restrictions. Always key performance records by target fingerprint, not by architecture family alone.
