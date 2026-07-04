from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Protocol


@dataclass
class Candidate:
    source_path: Path
    language: str
    entrypoint: str
    metadata: dict[str, Any] = field(default_factory=dict)


@dataclass
class CompileReport:
    status: str
    command: list[str] = field(default_factory=list)
    stdout: str = ""
    stderr: str = ""
    error_class: str | None = None
    artifacts: dict[str, str] = field(default_factory=dict)


@dataclass
class CorrectnessReport:
    status: str
    tests_run: int = 0
    tests_failed: int = 0
    failures: list[dict[str, Any]] = field(default_factory=list)
    anti_cheating: dict[str, Any] = field(default_factory=dict)


@dataclass
class BenchmarkReport:
    status: str
    samples_ms: list[float] = field(default_factory=list)
    baseline_ms: float | None = None
    p50_ms: float | None = None
    p95_ms: float | None = None
    notes: str = ""


@dataclass
class ProfileReport:
    status: str
    metrics: dict[str, Any] = field(default_factory=dict)
    raw_artifacts: dict[str, str] = field(default_factory=dict)


class BackendAdapter(Protocol):
    name: str

    def compile(self, candidate: Candidate, spec: dict[str, Any], target: dict[str, Any]) -> CompileReport: ...

    def run_correctness(self, candidate: Candidate, spec: dict[str, Any], target: dict[str, Any]) -> CorrectnessReport: ...

    def benchmark(self, candidate: Candidate, spec: dict[str, Any], target: dict[str, Any]) -> BenchmarkReport: ...

    def profile(self, candidate: Candidate, spec: dict[str, Any], target: dict[str, Any]) -> ProfileReport: ...
