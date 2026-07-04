from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Any

from .utils import flatten_text, read_json, tokenize


@dataclass(frozen=True)
class KnowledgeRecord:
    path: Path
    data: dict[str, Any]

    @property
    def record_id(self) -> str:
        return self.data.get("record_id", self.path.stem)

    @property
    def record_type(self) -> str:
        return self.data.get("record_type", "unknown")

    @property
    def stages(self) -> list[str]:
        stage = self.data.get("stage", [])
        return stage if isinstance(stage, list) else [str(stage)]

    @property
    def text(self) -> str:
        return flatten_text(self.data)

    @property
    def tokens(self) -> set[str]:
        return set(tokenize(self.text))


def load_records(root: str | Path) -> list[KnowledgeRecord]:
    root = Path(root)
    records: list[KnowledgeRecord] = []
    for path in root.glob("kb/**/*.json"):
        # Targets and contracts are valid context but not all are KnowledgeRecord records.
        try:
            data = read_json(path)
        except Exception:
            continue
        if "record_id" in data and "record_type" in data:
            records.append(KnowledgeRecord(path=path, data=data))
    return records


def load_contracts(root: str | Path) -> list[dict[str, Any]]:
    root = Path(root)
    out = []
    for path in root.glob("kb/contracts/ops/*.json"):
        try:
            d = read_json(path)
            d["_path"] = str(path)
            out.append(d)
        except Exception:
            continue
    return out
