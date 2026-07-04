from __future__ import annotations

from typing import Any

from operator_kb.harness.contracts import BenchmarkReport, Candidate, CompileReport, CorrectnessReport, ProfileReport


class AscendAdapter:
    """Placeholder adapter for AscendC and Triton-Ascend.

    Add CANN, acl, msProf, and remote worker integration here when a real environment is available.
    """

    name = "ascend"

    def compile(self, candidate: Candidate, spec: dict[str, Any], target: dict[str, Any]) -> CompileReport:
        return CompileReport(status="unimplemented", stderr="Ascend compile adapter requires a CANN/Triton-Ascend environment.")

    def run_correctness(self, candidate: Candidate, spec: dict[str, Any], target: dict[str, Any]) -> CorrectnessReport:
        return CorrectnessReport(status="unimplemented")

    def benchmark(self, candidate: Candidate, spec: dict[str, Any], target: dict[str, Any]) -> BenchmarkReport:
        return BenchmarkReport(status="unimplemented")

    def profile(self, candidate: Candidate, spec: dict[str, Any], target: dict[str, Any]) -> ProfileReport:
        return ProfileReport(status="unimplemented", metrics={"hint": "Integrate msProf report parsing."})
