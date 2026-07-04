from __future__ import annotations

import hashlib
import json
import re
from pathlib import Path
from typing import Any, Iterable


def read_json(path: str | Path) -> dict[str, Any]:
    with Path(path).open("r", encoding="utf-8") as f:
        return json.load(f)


def write_json(path: str | Path, obj: Any) -> None:
    p = Path(path)
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(obj, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def stable_hash(obj: Any) -> str:
    data = json.dumps(obj, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
    return hashlib.sha256(data.encode("utf-8")).hexdigest()[:16]


def tokenize(text: str) -> list[str]:
    return re.findall(r"[A-Za-z0-9_\-\.]+|[\u4e00-\u9fff]+", text.lower())


def flatten_text(obj: Any) -> str:
    if obj is None:
        return ""
    if isinstance(obj, (str, int, float, bool)):
        return str(obj)
    if isinstance(obj, dict):
        return " ".join(flatten_text(v) for v in obj.values())
    if isinstance(obj, Iterable):
        return " ".join(flatten_text(v) for v in obj)
    return str(obj)


def parse_shape_sig(shape: str | None) -> list[int] | None:
    if not shape:
        return None
    parts = re.split(r"[x, ]+", shape.strip())
    vals = []
    for p in parts:
        if not p:
            continue
        try:
            vals.append(int(p))
        except ValueError:
            return None
    return vals


def shape_bucket(shape: list[int] | None) -> str:
    if not shape:
        return "unknown"
    if len(shape) == 1:
        n = shape[0]
        return "1d_small" if n <= 1024 else "1d_large"
    if len(shape) == 2:
        m, n = shape
        if m <= 32 and n <= 1024:
            return "M_small_N_mid"
        if n <= 4096:
            return "N_fits_block"
        return "large_2d"
    if len(shape) == 3:
        return "matmul_MNK"
    return f"rank{len(shape)}"
