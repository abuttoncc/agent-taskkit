# 参与 TaskKit

修复问题时，请说明在哪一步出现了什么现象、原本期待什么结果。请用虚构数据复现，不要提交自己的工作区、对话记录、密钥或客户资料。

## 从哪里开始

| 位置 | 内容 |
| --- | --- |
| [skills/task-harness](skills/task-harness/) | 核心技能、工作区与交接、安装器、团队任务及 API 验证 |
| [skills/finance-research](skills/finance-research/) | 可选的金融研究技能，使用核心包的工作区与交接功能 |
| [examples](examples/) | 本地示例，使用虚构数据 |
| [tests](tests/) | 命令行、交接、安装更新、打包和场景测试 |

Python 3.9+ 即可，不需要安装依赖。以下命令从仓库根目录运行：

```sh
python3 -B -m unittest discover -s tests
python3 examples/handoff_demo.py
```

想检查两次交付留下的文件时，给示例加 `--root ./workspace/weekly-demo`。目标目录必须为空或尚不存在。另有合成数据金融示例：`python3 examples/research_demo.py --root ./workspace/finance-demo`。

## 修改技能

- 修改模板或参考文件时，同步更新技能目录中的 `catalog.json`、相应的 `SKILL.md` 和 [打包清单](scripts/build_release.py)。清单与目录不一致时，构建会指出差异。不要改成打包整个工作区。
- 两个技能可以单独分发，各自的 `LICENSE` 要与[仓库许可](LICENSE)一致。涉及交接数据结构的更改，请用旧任务验证能否继续读取。
- 若修改用户操作，更新[中文首页](README.md)、[英文首页](README.en.md)和[安装说明](skills/task-harness/INSTALL.md)中涉及的步骤。区分主分支和已发布版本。

## 本地构建与验证

```sh
python3 -B scripts/build_release.py --out dist
```

输出为两个技能 ZIP 及各自的 `.sha256` 文件，版本来自各自的 `catalog.json`。脚本不会覆盖同名文件。重复验证时可换一个新的输出目录。

发布前先从 ZIP 解压并在临时目录安装，运行已安装的 `harness.py list`。用核心包建一个任务并读取交接，检查金融包能在同级目录找到核心包。重点测试修改过的流程，而不只检查脚本退出码。只分发已核过的 ZIP 和校验文件。

## 反馈

[提交问题](https://github.com/abuttoncc/agent-taskkit/issues)时，附上客户端、操作系统、Python 版本、技能版本、最短复现步骤以及去掉敏感信息的错误输出。

## Python 包

`src/agent_taskkit` 是命令行入口。它调用与独立技能相同的脚本，并通过 JSON 取回结果，不另建数据库或复制一份任务逻辑。Python 安装包将两个技能放进 `agent_taskkit/skills/`，客户端副本只在执行 `taskkit install` 时写入。

发布时同步检查 `pyproject.toml` 和两个技能的 `catalog.json` 版本。用干净的源码目录构建 wheel、sdist 和两个独立 ZIP，避免把本地任务或个人配置带进安装包：

```sh
uv build --out-dir dist/python
twine check --strict dist/python/*.whl dist/python/*.tar.gz
python3 -B scripts/build_release.py --out dist/skills
```

在空环境安装 wheel 后，从仓库外运行 `taskkit templates`，用临时用户目录测试两种客户端的交接和旧版升级。检查 wheel 内的技能文件与 ZIP 一致，并确认元数据不包含私人邮箱。构建工具仅在开发时使用。
