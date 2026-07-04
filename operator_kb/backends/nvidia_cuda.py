from __future__ import annotations

import shutil
import subprocess
from pathlib import Path
from typing import Any

from operator_kb.harness.contracts import BenchmarkReport, Candidate, CompileReport, CorrectnessReport, ProfileReport


class NvidiaCudaAdapter:
    """Command builder for NVIDIA CUDA/Triton tasks.

    The adapter is safe to import without CUDA. It only runs external tools if its methods are
    called in an environment where the tools exist.
    """

    name = "nvidia-cuda"

    def compile(self, candidate: Candidate, spec: dict[str, Any], target: dict[str, Any]) -> CompileReport:
        if candidate.language == "cuda":
            nvcc = shutil.which("nvcc")
            if not nvcc:
                return CompileReport(status="missing_tool", error_class="nvcc_not_found", stderr="nvcc not found")
            out = candidate.source_path.with_suffix(".so")
            cmd = [nvcc, "-O3", "--shared", "-Xcompiler", "-fPIC", str(candidate.source_path), "-o", str(out)]
            proc = subprocess.run(cmd, text=True, capture_output=True, timeout=120)
            return CompileReport(status="pass" if proc.returncode == 0 else "fail", command=cmd, stdout=proc.stdout, stderr=proc.stderr, artifacts={"binary": str(out)} if proc.returncode == 0 else {})
        if candidate.language == "triton":
            # Triton JIT compilation normally happens at runtime. A task-local smoke test should import and call the wrapper.
            return CompileReport(status="deferred", command=["python", str(candidate.source_path)], stdout="Triton compile is deferred to runtime smoke test.")
        return CompileReport(status="unsupported", error_class="unsupported_language", stderr=f"Unsupported language {candidate.language}")

    def run_correctness(self, candidate: Candidate, spec: dict[str, Any], target: dict[str, Any]) -> CorrectnessReport:
        return CorrectnessReport(status="unimplemented", failures=[{"reason": "Provide a task-local correctness runner."}])

    def benchmark(self, candidate: Candidate, spec: dict[str, Any], target: dict[str, Any]) -> BenchmarkReport:
        return BenchmarkReport(status="unimplemented", notes="Provide a task-local benchmark runner with warmup, sync, repeats, and baseline.")

    def profile(self, candidate: Candidate, spec: dict[str, Any], target: dict[str, Any]) -> ProfileReport:
        ncu = shutil.which("ncu")
        if not ncu:
            return ProfileReport(status="missing_tool", metrics={"error": "ncu not found"})
        return ProfileReport(status="unimplemented", metrics={"hint": "Wrap task benchmark with ncu --set full or a selected metric set."})
