# TaskKit

**Pick up yesterday's work in a fresh session.** TaskKit keeps task briefs, handoffs and delivery records in your project directory. Start in Codex, continue in Claude Code or inspect the same history from a terminal.

[中文](README.md) · [PyPI](https://pypi.org/project/agent-taskkit/) · [GitHub releases](https://github.com/abuttoncc/agent-taskkit/releases) · [MIT](LICENSE)

## Install

Python 3.9 or newer. No third-party runtime dependencies. The distribution is `agent-taskkit`, the command is `taskkit`, and the core skill is `task-harness`.

```sh
python -m pip install agent-taskkit
taskkit --version
```

You can stop here for CLI use. For an AI client, choose one:

| Command | Installs |
| --- | --- |
| `taskkit install codex` | Core skill in `~/.agents/skills` |
| `taskkit install claude` | Core skill in `~/.claude/skills` |
| `taskkit install all` | Core skill in both locations |
| `taskkit install all --with-finance` | Core and financial research skills in both locations |

Open a new chat in your working directory and ask the agent to find `task-harness`. Standalone skill ZIPs on GitHub work without the CLI. If another program owns the name `taskkit`, use `python -m agent_taskkit` instead.

## Try a handoff without an AI client

```sh
taskkit init weekly-demo
cd weekly-demo
taskkit new weekly --question "Track acceptance results across weekly reports"
taskkit checkpoint weekly --summary "12 of 15 checks passed" --next "Review the remaining three"
taskkit list
taskkit resume weekly
taskkit history weekly
```

Fill out the brief in `projects/weekly/request.md`. Checkpoints append numbered records to `handoffs/`. Run `taskkit resume weekly` from the same workspace in another session to see the goal, last delivery, progress, and next step.

To see two actual deliveries with synthetic data, run `python3 examples/handoff_demo.py` from a source checkout. It does not call a model.

## Now try two chats

**First chat** in an empty folder:

> Use task-harness to create a task called weekly. 12 of 15 checks passed. Write a short report with the pass rate to one decimal place. Deliver it as deliverables/weekly-v1.md, check the numbers and save a done checkpoint.

**Second chat** in the same folder:

> Use task-harness to resume weekly. Read the handoff and tell me the original total and pass rate. We now have 14 passes. Keep the total and deliver weekly-v2.md alongside the original. Verify that v1 is unchanged and record the delivery.

Both reports should remain in `projects/weekly/deliverables/`. The percentage goes from 80.0% to 93.3%.

## Separate your work from the agent and the domain

- **Long-running projects**: the workspace is the source of truth. The CLI and installed skills read the same files, independent of chat history. There is no background scheduler or cloud sync.
- **Your own rules**: `taskkit new audit --playbook review.md` copies a local Markdown checklist into the new brief. Editing that source file later will not change the task.
- **Domain workflows**: use `taskkit new results --template research --scene earnings` to create a financial review, or `--template verify --scene api` for API verification. Financial data is not included.
- **Upgrades**: run `python -m pip install --upgrade agent-taskkit`, then rerun the install command for your client with `--update`. Task files stay in place. The installer refuses to overwrite local edits.

File fingerprints can reveal changes to older deliveries, not restore them or validate your conclusions. The skill templates and guides are primarily in Chinese.

[CLI reference](docs/cli.md) · [Workflow examples](docs/workflows.md) · [Tests and packaging](CONTRIBUTING.md) · [Issues](https://github.com/abuttoncc/agent-taskkit/issues)
