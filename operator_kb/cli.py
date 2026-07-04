from __future__ import annotations

import argparse
from pathlib import Path

from .profile_diagnosis import diagnose_profile
from .retrieval import Query, build_context_packet, packet_to_markdown, retrieve
from .utils import read_json, write_json
from .validation import validate_repo


def repo_root() -> Path:
    return Path(__file__).resolve().parents[1]


def query_main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--root", default=str(repo_root()))
    p.add_argument("--op", required=True)
    p.add_argument("--backend")
    p.add_argument("--stage", default="generation")
    p.add_argument("--dtype")
    p.add_argument("--layout")
    p.add_argument("--shape")
    p.add_argument("--topk", type=int, default=8)
    args = p.parse_args(argv)
    q = Query(op=args.op, backend=args.backend, stage=args.stage, dtype=args.dtype, layout=args.layout, shape=args.shape, topk=args.topk)
    for score, rec in retrieve(args.root, q):
        print(f"{score:.4f}\t{rec.record_type}\t{rec.record_id}\t{rec.path}")
        print(f"  {rec.data.get('summary','')}")
    return 0


def context_main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--root", default=str(repo_root()))
    p.add_argument("--op", required=True)
    p.add_argument("--backend")
    p.add_argument("--stage", default="generation")
    p.add_argument("--dtype")
    p.add_argument("--layout")
    p.add_argument("--shape")
    p.add_argument("--output")
    p.add_argument("--json-output")
    args = p.parse_args(argv)
    q = Query(op=args.op, backend=args.backend, stage=args.stage, dtype=args.dtype, layout=args.layout, shape=args.shape)
    packet = build_context_packet(args.root, q)
    md = packet_to_markdown(packet)
    if args.json_output:
        write_json(args.json_output, packet)
    if args.output:
        Path(args.output).parent.mkdir(parents=True, exist_ok=True)
        Path(args.output).write_text(md, encoding="utf-8")
    else:
        print(md)
    return 0


def validate_main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--root", default=str(repo_root()))
    args = p.parse_args(argv)
    errors = validate_repo(args.root)
    if errors:
        for e in errors:
            print(e)
        return 1
    print("OK: records validated")
    return 0


def diagnose_main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--profile", required=True)
    args = p.parse_args(argv)
    for item in diagnose_profile(read_json(args.profile)):
        print(f"{item['symptom']}: {item['reason']}")
        if item.get("skills"):
            print("  skills: " + ", ".join(item["skills"]))
    return 0
