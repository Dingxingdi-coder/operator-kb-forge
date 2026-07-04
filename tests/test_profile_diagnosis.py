from operator_kb.profile_diagnosis import diagnose_profile


def test_profile_memory_bound():
    profile = {"metrics": {"dram_utilization_pct": 90, "sm_utilization_pct": 30}}
    symptoms = diagnose_profile(profile)
    assert any(s["symptom"] == "memory_bound" for s in symptoms)
