# TaskKit

**Pick up yesterday’s work in a new chat.** TaskKit is a local skill for agents such as Codex and Claude Code. It keeps a task brief, handoffs, and the files you delivered in your project directory. Your next session can read those files instead of asking you to paste the old conversation.

[中文](README.md) · [Example](examples/handoff_demo.py) · [Download source](https://github.com/abuttoncc/agent-taskkit/archive/refs/heads/main.zip) · [Releases](https://github.com/abuttoncc/agent-taskkit/releases) · [MIT](LICENSE)

Say you delivered a weekly report yesterday. Two more checks passed overnight. In a fresh chat, you can ask:

> Continue the weekly report. We now have 14 passes. Keep the original total and save a second edition without changing the first.

The agent can find yesterday’s 12 out of 15, update the pass rate from **80.0% to 93.3%**, and keep both editions. TaskKit checks previously delivered files against their saved fingerprints and flags changes.

## Install

You need **Python 3.9+** and an agent that can read local skills, write files, and run commands. No extra Python packages or background service are required. The skill is called **`task-harness`**. These instructions cover 0.5.4 on the main branch. Older releases such as v0.5.1 do not include the team template.

Paste this into your agent:

```text
Install task-harness from the main branch of https://github.com/abuttoncc/agent-taskkit.
Read skills/task-harness/INSTALL.md first. Use the bundled installer and this client's
user-level skills directory. Run the installed harness.py list and show me the path,
version, and available templates.
```

<details>
<summary>Manual install on macOS or Linux</summary>

For Codex, use the commands below. For Claude Code, set `SKILLS="$HOME/.claude/skills"` instead.

```sh
git clone --depth 1 https://github.com/abuttoncc/agent-taskkit.git
cd agent-taskkit
SKILLS="$HOME/.agents/skills"
python3 skills/task-harness/scripts/install.py install \
  --source skills/task-harness --dest "$SKILLS/task-harness"
python3 "$SKILLS/task-harness/scripts/harness.py" list
```

Check that `general`, `team` and `verify` appear. Open a fresh chat and confirm that the agent can find `task-harness`. To update an installation made with this installer, use the new source and replace the `install` subcommand with `update`. The installer refuses to overwrite local edits.

</details>

## Try two sessions

Start in an empty directory. The numbers below are fictional. You don’t need any other files.

**First chat**

```text
Use task-harness to create a task called weekly. We'll keep updating the same report.
12 of 15 checks passed. Write a short report with the pass rate to one decimal place.
Deliver it as deliverables/weekly-v1.md. Check the numbers and save a done checkpoint.
```

**New chat, same directory**

```text
Use task-harness to resume weekly. Read the handoff and tell me the previous total
and pass rate. We now have 14 passes. Keep the total. Deliver weekly-v2.md alongside
v1, check that v1 is unchanged, and record the new delivery.
```

Look in `projects/weekly/` for the brief in `request.md`, two snapshots in `handoffs/` and both reports in `deliverables/`.

**Just want to see the file workflow?** From the repository root, run `python3 examples/handoff_demo.py`. This uses separate processes and sample data, not a model. Add `--root ./weekly-demo` to keep the files in a new or empty directory. The skill instructions, templates and demo output are primarily in Chinese.

## What else can I do?

- Ask the agent to list unfinished tasks and their next steps. Before leaving a task halfway through, ask for a checkpoint. TaskKit cannot recover progress that was never saved.
- Use `verify` to compare API responses with a specification, or `team` to document a multi-source review. Parallel execution depends on your agent.
- Install the optional [finance-research](skills/finance-research/SKILL.md) skill alongside the core skill to track sources and calculations. Bring your own data.

A checkpoint can detect changes to a delivered file. It cannot lock or restore the file, verify your conclusions, or replace backups.

[Installation details](skills/task-harness/INSTALL.md) · [CLI reference](skills/task-harness/references/operations.md) · [Tests and packaging](CONTRIBUTING.md) · [Report an issue](https://github.com/abuttoncc/agent-taskkit/issues)
