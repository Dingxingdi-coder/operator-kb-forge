# Operator Knowledge Base Forge

Operator Knowledge Base Forge 是一个面向 Coding Agent 的算子生成与优化知识库仓库。它的目标不是保存“更多文档”，而是把算子语义、后端约束、候选代码、编译/验证/profile 结果、失败轨迹和优化经验统一成可检索、可验证、可回滚的工程记忆系统。

本仓库面向两类读者：

- 算子平台工程师：需要把 Codex、Claude Code 或其他 Coding Agent 接入真实编译、正确性验证和性能调优闭环。
- 后端 bring-up 工程师：需要先在 NVIDIA H20 上冷启动，再迁移到 Ascend NPU、AMD GPU、Intel GPU、TPU/Pallas 或其他 AI 加速器。

## 核心方法：Evidence Capsule Memory

本仓库采用 **Evidence Capsule Memory（ECM，证据胶囊记忆）** 方法。每条知识都必须回答四个问题：

1. **适用条件是什么**：算子族、shape bucket、dtype、layout、后端、芯片、工具链版本和阶段。
2. **具体动作是什么**：模板、rewrite diff、调优 knob、诊断规则或禁止规则。
3. **证据是什么**：编译结果、correctness 结果、benchmark 样本、profile 摘要和环境指纹。
4. **何时失效**：反例、失败签名、硬件代际限制、shape/dtype/layout 边界和版本漂移。

ECM 把普通 RAG 文档拆成六类可执行知识：

| 层              | 作用                                                         | 典型文件                    |
| --------------- | ------------------------------------------------------------ | --------------------------- |
| `contracts`   | 定义算子语义、shape、dtype、layout、容差和测试协议           | `kb/contracts/ops/*.json` |
| `constraints` | 定义后端语言、编译器、芯片和 profiler 的硬约束               | `kb/constraints/*.json`   |
| `templates`   | 保存可生成的 CUDA/Triton/CuTe/AscendC 骨架                   | `kb/templates/**`         |
| `skills`      | 保存 “触发条件 → 修改动作 → 证据 → 反例” 的优化胶囊     | `kb/skills/*.json`        |
| `failures`    | 保存编译失败、数值失败、越界、race、反作弊失败和修复方向     | `kb/failures/*.json`      |
| `profiles`    | 保存真实设备 profile、tuning record、latency 和 ranking 依据 | `kb/profiles/**`          |

知识库的使用方式是阶段化的。生成阶段只召回 contract、合法模板和同类 exemplar。编译修复阶段召回 error signature 和最小修复。正确性阶段召回 fuzz 矩阵和 anti-cheating 规则。性能阶段召回 profile 症状对应的优化 skill，而不是把完整 profiler 输出直接塞给模型。

## 仓库结构

```text
.
├── README.md
├── AGENTS.md                         # Codex 和通用 Coding Agent 入口规则
├── CLAUDE.md                         # Claude Code 入口规则
├── docs/                             # 详细设计、使用、迁移和实验文档
├── kb/                               # 可检索知识库内容
├── materials/                        # 初始资料、下载清单和项目调研源文件
├── operator_kb/                      # Python 包：schema、检索、ranking、harness 抽象
├── scripts/                          # 可直接运行的命令行脚本
├── schemas/                          # JSON Schema
├── tasks/                            # 新算子任务工作区模板
├── tests/                            # 不依赖 GPU/NPU 的单元测试
└── examples/                         # 示例 OpSpec、context packet 和 candidate manifest
```

## 快速开始

本仓库的默认命令不要求 CUDA、CANN 或真实加速器。它们用于本地校验知识库、检索上下文和生成 Agent 可用的 context packet。

```bash
python -m venv .venv
source .venv/bin/activate
pip install -e .
python scripts/validate_records.py
python scripts/query_kb.py --op softmax --backend triton --stage perf --dtype fp16 --shape 4096x4096
python scripts/make_context_packet.py --op softmax --backend triton --stage generation --output /tmp/softmax_context.md
```

在真实 H20 环境中，先采集目标指纹：

```bash
python scripts/collect_target_fingerprint.py --backend nvidia-cuda --output kb/targets/local_h20.json
```

然后为一个算子创建任务目录：

```bash
python scripts/new_op_task.py --op softmax --backend triton --target kb/targets/local_h20.json --out tasks/softmax_h20_001
```

把 `tasks/softmax_h20_001/AGENT_TASK.md` 交给 Codex 或 Claude Code。Agent 应只修改任务目录中的候选代码和计划文件，不能修改 harness、reference 或隐藏测试。

## 对 Codex 和 Claude Code 的入口

Codex 读取 `AGENTS.md`。本仓库的 `AGENTS.md` 要求 Agent 在每轮修改前先查询知识库、遵守阶段状态机、把生成/修复/优化分开，并在没有真实 benchmark 证据时不得宣称性能提升。Codex 官方文档说明 `AGENTS.md` 可作为项目指令文件，Codex CLI 可以在本地读取、修改和运行代码。

Claude Code 读取 `CLAUDE.md`，并可使用 `.claude/skills/operator-kb/SKILL.md` 中的技能说明。Claude 入口同样使用同一套 `scripts/*.py`，因此知识库不依赖具体 Coding Agent。

## H20 冷启动资料

`materials/raw/` 中已放入可直接下载的小型初始资料：

- Triton 官方教程：vector add、fused softmax、matrix multiplication、layer norm。
- CUTLASS/CuTe layout 文档。
- AscendOpGenAgent README。

`materials/manifests/seed_materials.json` 给出了更多建议下载项，包括 CUDA Samples、CUTLASS 示例、Nsight Compute 文档、AscendOpGenAgent、AutoSci 和 Open Code Review。部分 GitHub 原始文件在当前环境中无法直接下载，清单中保留了 URL、用途、许可证字段和手动下载命令。

## 预期实验流程

最小可行实验建议从 8 个算子族开始：`elementwise`、`reduction`、`softmax`、`layernorm`、`rmsnorm`、`matmul`、`embedding`、`topk`。每个算子先建立 reference、OpSpec、测试矩阵和 baseline，再让 Agent 按以下阶段运行：

1. `SPEC`：生成或补全 OpSpec。
2. `DRAFT`：写出保守正确的候选。
3. `COMPILE`：修复编译错误。
4. `CORRECTNESS`：通过强正确性门禁。
5. `PERF`：基于 profile 症状调用优化 skill。
6. `AUTOTUNE`：搜索 knob，但只在 correctness 通过后执行。
7. `RANK`：按目标 workload、p95、稳定性、复杂度和证据打分。
8. `WRITEBACK`：合格知识进入 `kb/quarantine/`，经复测后晋升。

## 设计原则

- **正确性硬门禁**：任何性能记录必须绑定完整 correctness suite、seed、shape、dtype、layout 和环境指纹。
- **证据优先**：没有实测证据的条目只能作为 hypothesis，不能进入 `kb/registry/`。
- **后端无关接口**：后端差异由 `BackendAdapter`、`TargetFingerprint` 和约束库表达，不写进 Agent prompt。
- **Agent 无关接口**：Agent 只读 Markdown/JSON context packet，只调用脚本和 CLI，不依赖 Codex、Claude Code 或某个 SaaS 的私有能力。
- **少走弯路**：失败签名、tabu 轨迹、停止胶囊和 speed-of-light headroom 共同限制无效搜索。

## 关键文档

- `docs/ARCHITECTURE.md`：总体架构和状态机。
- `docs/METHOD_ECM.md`：Evidence Capsule Memory 方法。
- `docs/AGENT_WORKFLOW.md`：Coding Agent 的阶段化工作流。
- `docs/H20_BOOTSTRAP.md`：NVIDIA H20 冷启动步骤。
- `docs/BACKEND_PORTING.md`：迁移到 Ascend/AMD/Intel/TPU 的接口。
- `docs/SCHEMAS.md`：主要 schema 与字段解释。
- `docs/INITIAL_MATERIALS.md`：初始资料清单和下载状态。
- `docs/EXPERIMENT_PLAN.md`：建议的第一阶段实验。
