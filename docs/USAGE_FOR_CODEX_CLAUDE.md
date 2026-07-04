# Use with Codex or Claude Code

The repository exposes the same files and commands to all Coding Agents. It does not require private APIs from a particular agent.

## Codex

Codex should read `AGENTS.md`. The repository includes task-level instructions in each generated task directory. Use the following workflow:

```bash
python scripts/new_op_task.py --op softmax --backend triton --out tasks/softmax_h20_001
python scripts/make_context_packet.py --op softmax --backend triton --stage generation --output tasks/softmax_h20_001/context.md
```

Then ask Codex to work inside `tasks/softmax_h20_001/` and follow `AGENT_TASK.md`.

## Claude Code

Claude Code should read `CLAUDE.md` and `.claude/skills/operator-kb/SKILL.md`. Use the same commands as Codex. For long tasks, ask Claude to keep `PLAN.md` and `DECISION.md` current.

## Other agents

For any other agent, provide these files:

- `README.md`
- `docs/AGENT_WORKFLOW.md`
- task-local `AGENT_TASK.md`
- generated `context.md`
- relevant OpSpec

The agent should only need shell access to `scripts/*.py` and task-local candidate files.
