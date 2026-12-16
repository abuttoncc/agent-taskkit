# TaskKit

**换个对话，接着做昨天的事。** TaskKit 是给 Codex、Claude Code 等 AI 助手用的技能。它把任务目标、进度、下一步和交付文件记在你的项目目录里。新对话里，助手读完交接记录就知道上次做到了哪一步，不用你再贴一遍聊天记录。

[English](README.en.md) · [安装指南](skills/task-harness/INSTALL.md) · [运行示例](examples/handoff_demo.py) · [下载主分支 ZIP](https://github.com/abuttoncc/agent-taskkit/archive/refs/heads/main.zip) · [MIT](LICENSE)

比如，昨天发出去的验收周报写着「15 项中通过 12 项」。今天又有两项通过，你可以直接说：

> 接着改昨天的周报。现在通过了 14 项，总数不变。另存第二版，第一版留着。

助手从同一个工作区找到第一版，把通过率从 **80.0%** 更新到 **93.3%**，再交付第二版。要是第一版已经被覆盖，TaskKit 会在检查交接时指出具体文件。

## 安装

需要能读写本地文件、运行命令的 AI 助手，以及 **Python 3.9+**。无需额外 Python 依赖或后台服务。项目名是 TaskKit，装好后找 **`task-harness`**。

**把下面这段话发给助手：**

```text
请从 https://github.com/abuttoncc/agent-taskkit 的 main 分支安装 task-harness。
先读 skills/task-harness/INSTALL.md，用自带安装器装到当前客户端的用户级技能目录。
装好后运行已安装的 harness.py list，告诉我安装位置、版本和可用模板。
```

<details>
<summary>也可以自己用终端安装（macOS / Linux）</summary>

下面以 Codex 为例。Claude Code 用户把 `SKILLS` 那一行改成 `SKILLS="$HOME/.claude/skills"`。

```sh
git clone --depth 1 https://github.com/abuttoncc/agent-taskkit.git
cd agent-taskkit
SKILLS="$HOME/.agents/skills"
python3 skills/task-harness/scripts/install.py install \
  --source skills/task-harness --dest "$SKILLS/task-harness"
python3 "$SKILLS/task-harness/scripts/harness.py" list
```

看到 `general`、`team`、`verify` 三个模板，说明脚本可以运行。新开对话后，确认助手能找到 `task-harness`。已有旧版请看[更新方法](skills/task-harness/INSTALL.md#更新)，不要直接覆盖。

</details>

## 第一次用：把一份周报分两次做完

在一个空文件夹里打开助手。下面用的是示例数据，不需要准备附件。

**第一次对话：交付第一版**

```text
用 task-harness 建一个叫 weekly 的任务，以后在这个任务里更新验收周报。
本周共验收 15 项，通过 12 项。写一段周报，算出通过率并保留一位小数。
交付为 deliverables/weekly-v1.md，核对数字后记录这次交付。
```

**在同一个文件夹里新开对话：继续原任务**

```text
用 task-harness 继续 weekly。先读上次交接，告诉我上一版的总项数和通过率。
现在通过了 14 项，总数不变。另存为 deliverables/weekly-v2.md，
检查第一版有没有变化，再记录这次交付。
```

打开 `projects/weekly/`，两版周报都应该还在。`request.md` 记着原始要求，`handoffs/` 里的两次交接分别对应两版文件。

**想先试试，不安装技能？** 在仓库根目录运行：

```sh
python3 examples/handoff_demo.py
```

脚本用独立进程模拟两次交付，不调用模型。默认用临时目录；加 `--root ./weekly-demo` 可把结果保存在一个新的或空的目录里。

## 还能怎么用？

| 你想做的事 | 可以这样说 |
| --- | --- |
| 继续没做完的工作 | “列出这个工作区还没做完的任务，告诉我各自卡在哪、下一步做什么。” |
| [核对 API](skills/task-harness/references/api.md) | “用 verify 模板对照接口文档，逐项记录哪些字段实际返回了，哪些还没验证。” |
| [查证外部信息](skills/task-harness/references/external.md) | “查一下现行规则，把每条结论对应的原文链接和查询日期留下来。” |
| [分工核对](skills/task-harness/references/team.md) | “用 team 模板交叉核对这份方案，写清不同意见和最后采用的依据。” 能否并行取决于客户端。 |
| [做金融研究](skills/finance-research/SKILL.md) | “比较两家公司的年报，保留数据来源和计算过程。” 需另装 `finance-research`，自备数据来源。 |

## 哪些事不会自动发生？

- **不会从旧聊天里找回没保存的进度。** 中途要停时，告诉助手“记录一下做到哪了、还缺什么、下次先做什么”。换电脑时，任务目录和材料也要一起带走。
- **不会锁住文件。** 交付时记录文件指纹，检查时能发现改动，但不能还原旧文件。重要资料仍需备份。
- **不会代替你判断内容对错。** 记录完整、文件没变，和报告的结论正确是两件事。

[发布记录](https://github.com/abuttoncc/agent-taskkit/releases) · [工作区约定](skills/task-harness/references/workspace.md) · [命令与可选会话提醒](skills/task-harness/references/operations.md) · [测试与打包](CONTRIBUTING.md) · [反馈问题](https://github.com/abuttoncc/agent-taskkit/issues)
