# Schema reference

The repository stores knowledge as JSON. JSON makes records easy for Coding Agents, CI jobs, and backend tools to read.

## `OpSpec`

Path: `schemas/opspec.schema.json`

Purpose: define the mathematical and API contract of an operator.

Important fields:

| Field | Meaning |
|---|---|
| `op_id` | Stable ID for the operator contract. |
| `operator_family` | Family such as `softmax`, `matmul`, `layernorm`. |
| `inputs` | Named tensors with shape, dtype and layout constraints. |
| `outputs` | Output tensors and shape relationships. |
| `semantics` | Human-readable mathematical behavior. |
| `tolerance` | dtype-specific `atol` and `rtol`. |
| `test_matrix` | Required shape, dtype, layout and edge tests. |
| `allowed_composition` | Whether library calls or framework fallbacks are allowed. |

## `KnowledgeRecord`

Path: `schemas/knowledge_record.schema.json`

Purpose: represent constraints, skills, failures, templates, profiles, and trajectories.

Important fields:

| Field | Meaning |
|---|---|
| `record_id` | Stable ID. |
| `record_type` | `constraint`, `optimization_skill`, `failure_signature`, `template`, `profile_record`, `trajectory_record`, or `stop_capsule`. |
| `stage` | Retrieval stage. |
| `trigger` | Structured conditions. |
| `guards` | Applicability constraints. |
| `invalid_when` | Known invalid conditions. |
| `action` | Recommended action or rule. |
| `evidence` | Source and validation evidence. |
| `lineage` | Source and promotion state. |

## `TargetFingerprint`

Path: `schemas/target_fingerprint.schema.json`

Purpose: prevent invalid reuse of tuning records across incompatible hardware and software.

Important fields:

| Field | Meaning |
|---|---|
| `vendor` | `nvidia`, `huawei`, `amd`, `intel`, `google`, `aws`, or other. |
| `backend` | `cuda`, `triton`, `cute`, `hip`, `ascendc`, `triton-ascend`, `pallas`, `nki`, etc. |
| `chip` | GPU/NPU/TPU model. |
| `arch` | Architecture or compute capability when known. |
| `toolchain` | Compiler, runtime, driver and profiler versions. |
| `measurement` | Clock, power, device isolation and benchmark policy. |

## `AgentContextPacket`

Path: `schemas/agent_context_packet.schema.json`

Purpose: define the compact retrieval result given to the agent.

The context packet includes:

- task summary
- phase
- contract summary
- relevant hard constraints
- top skills
- top failures
- candidate examples
- do-not rules
- required evidence before phase exit

## Validation

Run:

```bash
python scripts/validate_records.py
```

The validator checks JSON syntax and required fields. It does not replace real execution.
