# TaskKit · agent-taskkit

**Resume a long-running task in a fresh session, even when you change AI clients.**
TaskKit stores the brief, handoffs and delivery fingerprints in your own project directory.
The CLI works without an agent, a model API key, a database or a background service.
Python 3.9+, standard library only. MIT licensed.

[中文说明](https://github.com/abuttoncc/agent-taskkit#readme) · [English guide](https://github.com/abuttoncc/agent-taskkit/blob/main/README.en.md) · [CLI reference](https://github.com/abuttoncc/agent-taskkit/blob/main/docs/cli.md)

## Try it in a new directory

```sh
python -m pip install agent-taskkit
taskkit init weekly-demo
cd weekly-demo
taskkit new weekly --question "Track acceptance results across weekly reports"
taskkit checkpoint weekly --summary "12 of 15 checks passed" --next "Review the remaining three"
taskkit resume weekly
taskkit history weekly
```

Fill in the task brief in `projects/weekly/request.md`. A later session in the same
workspace can run `taskkit list` and `taskkit resume weekly` without the earlier chat.
To avoid a command name conflict, use `python -m agent_taskkit` instead of `taskkit`.

## Optional AI client integration

```sh
taskkit install codex
taskkit install claude
```

These copy the core skill to the selected client's user-level skills folder.
Use `taskkit install all --with-finance` to install both skills in both clients.
The skill name is `task-harness`. A CLI upgrade does not overwrite installed copies;
run the same install command with `--update` to refresh unmodified managed copies.

## Domain workflows without changing the core

Keep domain rules separate from the client and task history. Use
`taskkit new audit --playbook review.md` to copy a local Markdown checklist into a task brief,
or `taskkit new results --template research --scene earnings` for a financial review.
Supply your own data. The record checker flags changed deliveries; it cannot recover
overwritten files or establish that a conclusion is true.

**中文**：在同一工作区里，长期任务可以跨会话继续。命令行、AI 客户端和领域方法彼此解耦。
你可以替换助手，或把自己的验收标准、审稿规则写进任务，不必迁移历史记录。
[长期任务与垂直领域示例](https://github.com/abuttoncc/agent-taskkit/blob/main/docs/workflows.md)
