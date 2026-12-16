# TaskKit 命令速查

`python -m pip install agent-taskkit` 安装命令行和随包提供的模板。`taskkit`、`agent-taskkit`、`python -m agent_taskkit` 是同一套入口。遇到命令重名或终端找不到脚本，优先用最后一种方式。Python 3.9+，无第三方运行依赖。

## 工作区和任务

| 命令 | 用途 |
| --- | --- |
| `taskkit init` | 初始化当前目录，保留已有项目规则。可指定新目录，如 `taskkit init my-work`，不会替终端切换目录。 |
| `taskkit init --tasks-dir work/tasks` | 初次设置自定义任务目录。不会移动已经存在的任务。 |
| `taskkit new weekly -q "每周更新项目进展"` | 新建草稿；任务名用小写英文字母、数字和短横线。再由人或助手补全任务要求。 |
| `taskkit list` | 读取所有任务的状态、摘要或下一步。 |
| `taskkit resume weekly` | 只读：查看任务位置、最近一次交接、下一步及最近一版交付。不会自动启动助手。 |
| `taskkit history weekly` | 按顺序查看任务的历史交接，区别于检查当前文件。 |
| `taskkit doctor` | 检查工作区结构、记录和已有交付的文件指纹。没有交接的普通草稿也会提示。 |
| `taskkit templates` | 列出通用、团队、API 验证和研究模板。 |

可以用 `--root /path/to/work` 指定工作区；省略时，除 `init` 外从当前目录向上找最近的 `.task-harness.json`。在已有的非空目录里第一次建任务前，先明确执行 `init`。`--json` 输出结构化结果，适合脚本。各命令支持 `--help`。

## 交接

```sh
taskkit checkpoint weekly --summary "已完成初稿" --next "核对数字"
taskkit checkpoint weekly --status blocked --summary "缺少附件" --blocker "收到原表后解除" --next "按原表核对"
taskkit checkpoint weekly --status done --summary "已交付核对稿" --deliverable deliverables/v1.md --review "逐项核对表格和正文"
```

- `--status` 默认为 `active`。`-s` 是 `--summary`，`-n` 是 `--next`。只有一个任务时可省略任务名。交互终端可直接运行 `taskkit checkpoint` 按提示输入；脚本和 JSON 模式下请显式传值。
- `done` 要有实际存在的非空交付文件和检查说明。`-d` 或 `--deliverable` 可重复传入，路径相对任务目录。交付过的文件另存新版本；原版确实找不回来时，才用 `--overwritten` 和 `--reason` 留下丢失记录。
- 标记“外部事实：有”的任务需把可核验链接写入 `sources.md`。团队任务需要 `outputs/workflow.md`；验证和研究任务还需要 `--report`。查看[执行手册](../skills/task-harness/references/operations.md)。
- 状态码：0 表示命令正常完成；1 表示检查发现需关注的问题或结果并非 PASS；2 表示输入、路径或执行出错。`list` 与 `history` 是总览，检查工作区请用 `doctor`。

## 领域和团队模板

```sh
taskkit new audit --playbook review.md -q "按审稿标准逐条复核"
taskkit new launch --template team -q "查证多方资料并写清依据"
taskkit new earnings --template research --scene earnings -q "跟踪季度财报"
taskkit new api-check --template verify --scene api -q "复查接口字段"
```

`--playbook` 路径相对当前终端目录，仅通用任务可用。研究场景可选 `company`、`earnings`、`peers`。下列命令需先准备好[金融研究材料](../skills/finance-research/references/research.md)或[验证清单和观测](../skills/task-harness/references/verify.md)；输出文件必须是新的，复跑请换文件名。

```sh
taskkit research calculate earnings --input inputs/metrics.json --out outputs/calculations-01.json
taskkit research check earnings --out outputs/research-review-01.json
taskkit research replay earnings --report outputs/research-review-01.json
taskkit verify freeze api-check
taskkit verify check api-check
taskkit verify compare api-check --observations outputs/run-01-observations.json --out outputs/run-01-comparison.json
taskkit verify replay api-check --report outputs/run-01-comparison.json
```

## 客户端接入和更新

```sh
taskkit install codex
taskkit install claude
taskkit install all --with-finance
python -m pip install --upgrade agent-taskkit
taskkit install all --with-finance --update
```

按需选客户端，`all` 仅指 Codex 和 Claude Code。`--with-finance` 额外安装金融技能。重复安装相同副本会报告 `unchanged`；更新只替换原安装器管理且未被手动改动的副本。CLI 和技能可独立使用、分别更新。详见[安装指南](../skills/task-harness/INSTALL.md#更新)。
