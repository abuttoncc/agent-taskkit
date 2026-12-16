# TaskKit 安装指南

项目叫 **TaskKit**，核心技能的目录名是 **`task-harness`**。安装一次后，可以在多个项目中使用。安装器只写入指定的技能目录，不会在当前项目里创建任务，也不会启用会话提醒。

需要 Python 3.9 或更新版本，不需要安装第三方 Python 包。使用自然语言操作时，助手还要能读取技能、读写工作区文件和执行本地命令。

## 通过 PyPI 安装

在自己的 Python 环境中运行：

```sh
python -m pip install agent-taskkit
taskkit --version
```

只用终端管理长期任务，不需要安装到任何 AI 客户端。需要让助手使用时，再选一条命令：

| 目的 | 命令 |
| --- | --- |
| Codex | `taskkit install codex` |
| Claude Code | `taskkit install claude` |
| 两个客户端都用 | `taskkit install all` |
| 两个客户端都加装金融研究技能 | `taskkit install all --with-finance` |

也可以给单个客户端加 `--with-finance`。安装器会列出写入的位置，不读取工作区。若命令不存在或重名，用 `python -m agent_taskkit` 代替 `taskkit`。Windows 中可用 `py -3` 代替 `python`。如果装了多个 Python，请使用安装时的同一个解释器。

随后在自己的项目目录执行 `taskkit init`，或让助手按下文的步骤确认技能可见。已有 ZIP 安装无需迁移任务。CLI 和独立技能可以分开使用：[命令速查](https://github.com/abuttoncc/agent-taskkit/blob/main/docs/cli.md)。

## 让助手从 GitHub 安装

把下面的指令发给你使用的助手：

```text
请从 https://github.com/abuttoncc/agent-taskkit 的 main 分支安装 task-harness。
先读 skills/task-harness/INSTALL.md，用自带安装器装到当前客户端的用户级技能目录。
如果已有安装，先核对原来的安装方式，保留个人改动。不要改项目文件或启用 hooks。
从目标目录运行 scripts/harness.py list，报告实际路径、版本和模板名称。
```

已有 [Release](https://github.com/abuttoncc/agent-taskkit/releases) 的 ZIP 时，也可以把附件或本地路径交给助手，指定从这个文件安装。解压时保留整个技能目录，不只复制 `SKILL.md`。核对来源和同版校验文件，避免将绝对路径、越界路径或符号链接解压到目标目录之外。

## 不装 CLI，直接使用源码或 ZIP

以下说明对应主分支的 0.6.0。历史发布包请按包内说明使用，例如 v0.5.1 没有团队模板。选择一种来源：

- **Git 仓库**：下面的命令取主分支。也可以[下载主分支源码](https://github.com/abuttoncc/agent-taskkit/archive/refs/heads/main.zip)，解压后进入仓库根目录，跳过克隆和切换目录两步。要复现特定版本，可在克隆时加 `--branch` 并指定[已发布的标签](https://github.com/abuttoncc/agent-taskkit/tags)。
- **单个技能包**：从 [Releases](https://github.com/abuttoncc/agent-taskkit/releases) 下载名为 `task-harness-版本号.zip` 的附件并解压。后续把 `SRC` 指向包含 `SKILL.md` 和 `catalog.json` 的 `task-harness` 目录，不需要再克隆。

### macOS / Linux

```sh
git clone --depth 1 https://github.com/abuttoncc/agent-taskkit.git
cd agent-taskkit
SRC="$PWD/skills/task-harness"
SKILLS="$HOME/.agents/skills"
```

上面是 [Codex 用户级目录](https://learn.chatgpt.com/docs/build-skills)。如果你用 [Claude Code](https://code.claude.com/docs/en/skills)，改用 `SKILLS="$HOME/.claude/skills"`。其他客户端请按其文档设置 `SKILLS`，不要装进项目的任务目录。

```sh
python3 "$SRC/scripts/install.py" install --source "$SRC" --dest "$SKILLS/task-harness"
python3 "$SKILLS/task-harness/scripts/harness.py" list
```

### Windows PowerShell

在仓库根目录执行。Claude Code 用户把 `.agents` 改成 `.claude`。如果你的 Python 命令是 `python`，用它替换 `py -3`。

```powershell
$SourceDir = Join-Path $PWD "skills/task-harness"
$SkillsDir = Join-Path $HOME ".agents/skills"
$TargetDir = Join-Path $SkillsDir "task-harness"
py -3 "$SourceDir/scripts/install.py" install --source "$SourceDir" --dest "$TargetDir"
py -3 "$TargetDir/scripts/harness.py" list
```

## 确认能用

1. **检查安装位置**：`list` 应列出 `task-harness` 的版本和模板。运行的是安装目录里的脚本，不能只在源码目录里测试。
2. **检查助手能否找到它**：在平常工作的文件夹里开新对话，问“你能找到 task-harness 吗？它有哪些模板？先不要创建任务。”如果脚本能运行、客户端却看不到技能，检查目录是否多嵌套了一层，确认 `task-harness/SKILL.md` 在正确位置，再重新加载客户端。
3. **开始工作**：第一次在已有项目中使用时，可以说“请用 task-harness 初始化当前工作区，保留已有规则和文件。先不建任务。” 有任务后，在同一工作区说“继续上次的任务，先读最新交接”。

普通问答无需建档。想在结束会话时收到提醒，可另外配置[会话钩子](references/operations.md)，默认关闭。能读到技能并不意味着客户端在每次对话中都会自动调用它。

## 可选：金融研究

只做通用任务、团队协作或 API 验证，装核心包即可。需要研究公司、分析财报或比较同业时，再装 `finance-research`。它负责记录来源、计算和复核，不提供行情或研报数据。

在仓库根目录执行，沿用上面已选好的 `SKILLS`。如果使用 ZIP，把 `FINANCE` 改为金融包的解压目录。

```sh
FINANCE="$PWD/skills/finance-research"
python3 "$SKILLS/task-harness/scripts/install.py" install \
  --source "$FINANCE" --dest "$SKILLS/finance-research"
```

两个技能应当并排放置。安装后请助手确认它能找到这两个技能。金融任务由 `finance-research` 创建，仍使用 `task-harness` 查看任务、记录交接。

## 更新

PyPI 用户先执行 `python -m pip install --upgrade agent-taskkit`。如果还装了客户端技能，再对原来的安装命令加 `--update`，例如 `taskkit install codex --update`。金融研究技能的更新需保留 `--with-finance`。CLI 的升级不会主动写入客户端目录。

如果原来通过平台管理的插件安装，请沿用平台的更新方式。通过本仓库安装器安装的技能可按下面的办法更新：

1. 取得新版源码或解压新版 ZIP，把 `SRC` 指向**新包**，`SKILLS` 指向**原来安装的父目录**。
2. 用新版安装器执行更新，之后检查版本：

```sh
python3 "$SRC/scripts/install.py" update --source "$SRC" --dest "$SKILLS/task-harness"
python3 "$SKILLS/task-harness/scripts/harness.py" list
```

金融包同理，使用核心包的安装器，将来源和目标换成金融包的目录。安装器会核对 `.installed.json`；缺少安装记录、或已经手动修改技能时，会停止更新。先备份改动并确认原来的安装方式，不要直接覆盖。任务、资料和个人偏好保留在各自的工作区。

## 卸载

用 PyPI 安装的命令行可以通过 `python -m pip uninstall agent-taskkit` 移除。该操作不会删除客户端技能和工作资料。

若设置过会话钩子，先从客户端配置中移除对应的 TaskKit 条目。再移走用户级目录里的 `task-harness` 和可选的 `finance-research`，重新加载客户端。不要删工作区里的任务和交付文件。
