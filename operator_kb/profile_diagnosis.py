from __future__ import annotations

from typing import Any


def diagnose_profile(profile: dict[str, Any]) -> list[dict[str, Any]]:
    """Convert normalized profile metrics into bottleneck symptoms.

    The function accepts a deliberately simple JSON profile. Real backend adapters can map NCU,
    msProf, rocprof, XProf, or other counters into these normalized fields.
    """
    m = profile.get("metrics", profile)
    symptoms: list[dict[str, Any]] = []

    if m.get("dram_utilization_pct", 0) >= 70 and m.get("sm_utilization_pct", 100) < 60:
        symptoms.append({"symptom": "memory_bound", "reason": "DRAM utilization is high while compute utilization is lower.", "skills": ["skill.softmax.row_fit_sram.triton.v1", "skill.shared_memory.bank_conflict_padding.v1"]})

    if m.get("global_load_efficiency_pct", 100) < 70 or m.get("global_store_efficiency_pct", 100) < 70:
        symptoms.append({"symptom": "uncoalesced_memory", "reason": "Global memory efficiency is low.", "skills": ["skill.shared_memory.bank_conflict_padding.v1"]})

    if m.get("occupancy_pct", 100) < 35 and (m.get("registers_per_thread", 0) >= 96 or m.get("local_memory_bytes", 0) > 0):
        symptoms.append({"symptom": "low_occupancy_high_registers", "reason": "Occupancy is low and register/local memory use is high.", "skills": ["skill.profile.low_occupancy_high_registers.v1"]})

    if m.get("shared_bank_conflicts", 0) > 0:
        symptoms.append({"symptom": "shared_bank_conflict", "reason": "Shared-memory bank conflicts were reported.", "skills": ["skill.shared_memory.bank_conflict_padding.v1"]})

    if m.get("tensor_core_utilization_pct", 100) < 20 and m.get("operator_family") == "matmul":
        symptoms.append({"symptom": "tensor_core_underuse", "reason": "Matmul profile reports low tensor core utilization.", "skills": ["skill.matmul.grouped_ordering.triton.v1"]})

    if not symptoms:
        symptoms.append({"symptom": "no_strong_signal", "reason": "No threshold-based diagnosis fired. Inspect profile manually or collect more metrics.", "skills": []})
    return symptoms
