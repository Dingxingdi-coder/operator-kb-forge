from pathlib import Path

from operator_kb.retrieval import Query, build_context_packet, retrieve


def test_retrieve_softmax():
    root = Path(__file__).resolve().parents[1]
    hits = retrieve(root, Query(op="softmax", backend="triton", stage="generation", dtype="fp16", shape="4096x4096"))
    assert hits
    assert any("softmax" in rec.record_id for _, rec in hits)


def test_context_packet():
    root = Path(__file__).resolve().parents[1]
    packet = build_context_packet(root, Query(op="softmax", backend="triton", stage="generation"))
    assert packet["contract"]["operator_family"] == "softmax"
    assert packet["records"]
