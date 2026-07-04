# Writeback and self-evolution

The knowledge base evolves through validated execution evidence, not through unchecked agent summaries.

## Writeback classes

| Decision | Meaning | Destination |
|---|---|---|
| `KEEP` | Candidate passed gates and improved or matched target objective | `kb/quarantine/` first |
| `DISCARD` | Candidate was correct but worse, unstable, too complex, or not worth promoting | failure/diagnostic quarantine |
| `FAIL` | Candidate failed compile, correctness, anti-cheating, or timeout | failure quarantine |

## Quarantine record requirements

Every quarantine record should include:

- `record_id`;
- record type;
- stage;
- summary;
- trigger;
- guards;
- invalid_when;
- action;
- evidence;
- lineage;
- target fingerprint for any performance claim;
- links to task files.

## Promotion gate

Promotion to `kb/registry/` requires:

1. JSON schema validation.
2. Re-run of correctness tests.
3. Hidden test pass.
4. Anti-cheating pass.
5. Repeated benchmark with variance check.
6. Profile attribution that supports the claimed reason.
7. Toolchain and target compatibility check.
8. Human or CI approval.

## Negative knowledge is valuable

Do not delete failed attempts. Convert repeated failures into negative knowledge:

- compile error signatures;
- invalid autotune configs;
- shape-specific traps;
- profile symptoms that did not improve after an edit;
- stop capsules.

Negative knowledge reduces future token and wall-clock cost.

## Versioning rules

Performance records must include:

- source hash;
- binary hash if available;
- OpSpec version;
- compiler version;
- runtime and driver versions;
- profiler version;
- device UUID or equivalent;
- benchmark command and sample count;
- clock and power configuration when available.

A record without these fields can still be useful as a hypothesis, but it must not be used as proof.
