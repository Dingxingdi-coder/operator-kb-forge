from __future__ import annotations

import math
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from .records import KnowledgeRecord, load_contracts, load_records
from .utils import flatten_text, parse_shape_sig, shape_bucket, tokenize


@dataclass
class Query:
    op: str
    backend: str | None = None
    stage: str = "generation"
    dtype: str | None = None
    layout: str | None = None
    shape: str | None = None
    text: str = ""
    topk: int = 8

    @property
    def shape_values(self) -> list[int] | None:
        return parse_shape_sig(self.shape)

    @property
    def shape_bucket(self) -> str:
        return shape_bucket(self.shape_values)


def _stage_match(record: KnowledgeRecord, stage: str) -> bool:
    return stage in record.stages or "all" in record.stages


def _guard_match(record: KnowledgeRecord, query: Query) -> float:
    guards = record.data.get("guards", {})
    trigger = record.data.get("trigger", {})
    score = 0.0
    total = 0.0

    backends = guards.get("backends") or trigger.get("backends")
    if query.backend:
        total += 1.0
        if not backends:
            score += 0.4
        elif query.backend in backends:
            score += 1.0
        else:
            return -1.0

    dtypes = guards.get("dtypes") or trigger.get("dtypes")
    if query.dtype:
        total += 1.0
        if not dtypes or query.dtype in dtypes:
            score += 1.0

    families = guards.get("operator_families") or trigger.get("operator_family") or trigger.get("operator_families")
    if query.op:
        total += 1.0
        if not families:
            # Generic records can still be useful.
            score += 0.4
        elif isinstance(families, str):
            if query.op == families:
                score += 1.0
            else:
                return -1.0
        elif isinstance(families, list):
            if query.op in families:
                score += 1.0
            else:
                return -1.0

    sb = trigger.get("shape_bucket")
    if query.shape:
        total += 0.5
        if not sb:
            score += 0.2
        elif sb == query.shape_bucket or sb in {"N_fits_block", "large_MN", "large_2d"}:
            score += 0.5

    return score / total if total else 0.5


def _lexical_score(record: KnowledgeRecord, query: Query) -> float:
    qtext = f"{query.op} {query.backend or ''} {query.stage} {query.dtype or ''} {query.layout or ''} {query.shape_bucket} {query.text}"
    qtok = tokenize(qtext)
    if not qtok:
        return 0.0
    rtok = record.tokens
    overlap = sum(1 for t in qtok if t in rtok)
    return overlap / math.sqrt(len(qtok) * (len(rtok) + 1))


def retrieve(root: str | Path, query: Query) -> list[tuple[float, KnowledgeRecord]]:
    records = load_records(root)
    scored: list[tuple[float, KnowledgeRecord]] = []
    for rec in records:
        if not _stage_match(rec, query.stage):
            continue
        guard = _guard_match(rec, query)
        lexical = _lexical_score(rec, query)
        evidence = rec.data.get("evidence", {})
        status = evidence.get("status", "")
        evidence_boost = 0.1 if status in {"measured", "validated"} else 0.03
        score = 0.62 * guard + 0.33 * lexical + evidence_boost
        if score > 0.08:
            scored.append((score, rec))
    scored.sort(key=lambda x: x[0], reverse=True)
    return scored[: query.topk]


def find_contract(root: str | Path, op: str) -> dict[str, Any] | None:
    for c in load_contracts(root):
        if c.get("operator_family") == op or c.get("op_id") == op:
            return c
    return None


def build_context_packet(root: str | Path, query: Query) -> dict[str, Any]:
    contract = find_contract(root, query.op)
    hits = retrieve(root, query)
    do_not = [
        "Do not edit reference implementations, hidden tests, or benchmark timers.",
        "Do not claim performance without a benchmark report.",
        "Do not optimize before correctness passes.",
        "Do not hardcode visible shapes or seeds.",
    ]
    exit_by_stage = {
        "generation": ["Candidate source exists", "Candidate manifest records assumptions"],
        "compile": ["Compile report status is pass"],
        "correctness": ["All required visible and hidden correctness tests pass"],
        "perf": ["Benchmark and profile reports exist", "Candidate remains correct"],
        "autotune": ["Tuning record includes winning and losing configs"],
        "writeback": ["Quarantine record contains evidence and lineage"],
    }
    return {
        "task": {
            "operator_family": query.op,
            "backend": query.backend,
            "stage": query.stage,
            "dtype": query.dtype,
            "layout": query.layout,
            "shape": query.shape,
            "shape_bucket": query.shape_bucket,
        },
        "stage": query.stage,
        "contract": contract,
        "constraints": [r.data.get("summary", "") for _, r in hits if r.record_type == "constraint"],
        "records": [
            {"score": round(score, 4), "path": str(rec.path), "record_id": rec.record_id, "record_type": rec.record_type, "summary": rec.data.get("summary"), "action": rec.data.get("action"), "invalid_when": rec.data.get("invalid_when", [])}
            for score, rec in hits
        ],
        "do_not": do_not,
        "exit_criteria": exit_by_stage.get(query.stage, ["Evidence recorded"]),
    }


def packet_to_markdown(packet: dict[str, Any]) -> str:
    task = packet["task"]
    lines = [
        f"# Agent context packet: {task.get('operator_family')} / {task.get('backend')} / {packet.get('stage')}",
        "",
        "## Task",
        "",
        f"- operator: `{task.get('operator_family')}`",
        f"- backend: `{task.get('backend')}`",
        f"- stage: `{packet.get('stage')}`",
        f"- dtype: `{task.get('dtype')}`",
        f"- layout: `{task.get('layout')}`",
        f"- shape: `{task.get('shape')}`",
        f"- shape bucket: `{task.get('shape_bucket')}`",
        "",
    ]
    contract = packet.get("contract")
    if contract:
        lines += ["## Contract summary", "", f"- op_id: `{contract.get('op_id')}`", f"- semantics: {contract.get('semantics')}"]
        if contract.get("shape_rules"):
            lines.append("- shape rules: " + "; ".join(contract["shape_rules"]))
        if contract.get("dtype_rules"):
            lines.append("- dtype rules: " + "; ".join(contract["dtype_rules"]))
        lines.append("")
    lines += ["## Retrieved records", ""]
    for rec in packet.get("records", []):
        lines += [
            f"### {rec['record_id']} ({rec['record_type']}, score={rec['score']})",
            "",
            rec.get("summary") or "",
            "",
            "Action:",
            "```json",
            __import__("json").dumps(rec.get("action", {}), ensure_ascii=False, indent=2),
            "```",
        ]
        invalid = rec.get("invalid_when") or []
        if invalid:
            lines += ["Invalid when:"] + [f"- {x}" for x in invalid]
        lines.append("")
    lines += ["## Do not", ""] + [f"- {x}" for x in packet.get("do_not", [])]
    lines += ["", "## Exit criteria", ""] + [f"- {x}" for x in packet.get("exit_criteria", [])]
    return "\n".join(lines) + "\n"
