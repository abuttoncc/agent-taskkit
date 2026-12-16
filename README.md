# TaskKit

**换个对话，接着做昨天的事。** TaskKit 把任务目标、进度、下一步和交付记录放在你的项目目录里。今天用 Codex 起草周报，下周换 Claude Code 继续，或直接从终端查看历史，都读同一份文件。

[English](README.en.md) · [PyPI](https://pypi.org/project/agent-taskkit/) · [安装指南](skills/task-harness/INSTALL.md) · [命令速查](docs/cli.md) · [长期任务与垂直领域](docs/workflows.md) · [MIT](LICENSE)

比如，昨天发出去的验收周报写着「15 项中通过 12 项」。今天又有两项通过，你可以直接说：

> 接着改昨天的周报。现在通过了 14 项，总数不变。另存第二版，第一版留着。

助手从同一工作区读回第一版，把通过率从 **80.0%** 更新到 **93.3%**，再交付第二版。如果第一版已经被覆盖，TaskKit 能在检查交接时指出具体文件。

## 安装

需要 **Python 3.9+**，不依赖第三方运行库。PyPI 包名是 `agent-taskkit`，终端命令是 `taskkit`，助手里显示的技能名是 `task-harness`。

```sh
python -m pip install agent-taskkit
taskkit --version
```

只用命令行，装到这里就够了。要让助手也能用，在下面选一条执行：

| 使用的客户端 | 安装命令 |
| --- | --- |
| Codex | `taskkit install codex` |
| Claude Code | `taskkit install claude` |
| 两者都用 | `taskkit install all` |
| 两者都用，并加装金融研究技能 | `taskkit install all --with-finance` |

不想敲命令？把下面这段发给能读写本地文件、执行命令的助手：

```text
请从 PyPI 安装 agent-taskkit，根据当前客户端选择 taskkit install codex 或 taskkit install claude。
确认你能找到 task-harness，告诉我版本和安装位置。保留已有任务和个人改动。
```

也可以从 [GitHub Releases](https://github.com/abuttoncc/agent-taskkit/releases) 直接安装技能 ZIP，不需要 CLI。已有旧版请看[更新方法](skills/task-harness/INSTALL.md#更新)。

## 试一次跨会话交接

在一个空文件夹里打开助手。下面用的是示例数据，不需要附件。

**第一次对话：交付第一版**

```text
用 task-harness 建一个叫 weekly 的任务，以后在这里更新验收周报。
本周共验收 15 项，通过 12 项。写一段周报，算出通过率并保留一位小数。
交付为 deliverables/weekly-v1.md，核对数字后记录这次交付。
```

**在同一个文件夹里新开对话：继续原任务**

```text
用 task-harness 继续 weekly，先读上次交接，告诉我上一版的总项数和通过率。
现在通过了 14 项，总数不变。另存为 deliverables/weekly-v2.md，
检查第一版有没有变化，再记录这次交付。
```

打开 `projects/weekly/`，你能看到任务要求 `request.md`、`handoffs/` 里的两次交接和 `deliverables/` 里的两版周报。

<details>
<summary>不用 AI 助手，直接在终端试一次</summary>

```sh
taskkit init weekly-demo
cd weekly-demo
taskkit new weekly --question "跟进每周验收结果"
taskkit checkpoint weekly --summary "15 项中已通过 12 项" --next "复核剩余 3 项"
taskkit resume weekly
taskkit history weekly
```

这段命令只记录进度，不生成报告。想完整演示两次交付，在源码仓库根目录运行 `python3 examples/handoff_demo.py`。脚本使用独立进程和虚构数据，不调用模型。

</details>

## 工作记录、客户端和领域方法彼此解耦

| 哪一部分变了 | 哪些东西可以继续用 |
| --- | --- |
| **换 AI 客户端** | 把新助手指向同一个工作区。任务文件不属于任何一个聊天窗口，也可以直接用 `taskkit resume weekly` 读取。 |
| **任务延续几个月** | 每个阶段追加一次交接。用 `taskkit list` 看待办，`taskkit history weekly` 查过去每次交付和下一步。 |
| **换成垂直领域的工作** | 用 `--playbook` 把自己的审稿要求、验收标准等写入新任务。金融研究另有专门的来源、计算和复核流程。 |
| **升级工具** | 安装目录里只有工具和模板，任务与个人资料留在工作区。升级不会迁移或重写它们。 |

例如，你可以在工作区写一份 `review.md`，或直接使用[验收周报方法示例](examples/playbooks/acceptance.md)：

```sh
taskkit new product-review --question "按验收标准复查本周交付" --playbook review.md
taskkit new earnings --template research --scene earnings --question "逐季跟进公司财报"
```

[查看长期跟踪示例](docs/workflows.md) · [金融研究](skills/finance-research/SKILL.md) · [API 验证](skills/task-harness/references/api.md) · [团队分工](skills/task-harness/references/team.md)

## 哪些事不会自动发生？

- **不会在后台自行工作**：长期任务靠每次保存的交接继续。换机器时要带上完整工作区，TaskKit 不同步聊天记录或文件。
- **不会锁定或还原文件**：交付时记录文件指纹，检查时能发现改动。重要资料仍需备份。
- **不会替你确认结论**：记录完整、数字可复算和业务结论正确是不同的事。金融研究需要自备数据。

[工作区约定](skills/task-harness/references/workspace.md) · [可选会话提醒](skills/task-harness/references/operations.md) · [测试与打包](CONTRIBUTING.md) · [反馈问题](https://github.com/abuttoncc/agent-taskkit/issues)
