from __future__ import annotations

import json
from pathlib import Path
from typing import Any

REQUIRED_BY_KIND = {
    "knowledge": ["record_id", "record_type", "stage", "summary", "trigger", "guards", "action", "evidence", "lineage"],
    "opspec": ["op_id", "operator_family", "version", "inputs", "outputs", "semantics", "tolerance", "test_matrix"],
    "target": ["target_id", "vendor", "backend", "chip", "toolchain", "measurement"],
}


def classify_json(path: Path, data: dict[str, Any]) -> str | None:
    if "record_id" in data and "record_type" in data:
        return "knowledge"
    if "op_id" in data and "operator_family" in data:
        return "opspec"
    if "target_id" in data and "vendor" in data:
        return "target"
    return None


def validate_file(path: Path) -> list[str]:
    errors: list[str] = []
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except Exception as e:
        return [f"{path}: invalid JSON: {e}"]
    if not isinstance(data, dict):
        return [f"{path}: top-level JSON value must be object"]
    kind = classify_json(path, data)
    if not kind:
        return []
    for field in REQUIRED_BY_KIND[kind]:
        if field not in data:
            errors.append(f"{path}: missing required field `{field}` for {kind}")
    return errors


def validate_repo(root: str | Path) -> list[str]:
    root = Path(root)
    errors: list[str] = []
    for path in list((root / "kb").glob("**/*.json")) + list((root / "examples").glob("**/*.json")):
        errors.extend(validate_file(path))
    return errors
