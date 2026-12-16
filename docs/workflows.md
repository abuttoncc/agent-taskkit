# 长期任务与垂直领域：哪些东西应该分开？

假设你在跟进一个季度的产品验收。周五已经发出周报，下周二补来了两份结果。即使换了助手，你仍然需要知道上周统计了哪些项目、哪一版已经发出、接下来要做什么。TaskKit 把这些信息留在工作区，和客户端、领域方法分开保存。

| 部分 | 放在哪里 | 什么时候需要改 |
| --- | --- | --- |
| 任务状态 | 每项任务的 `task.json`、任务定义、`handoffs/` 和交付文件 | 目标、进度或交付有变时追加记录 |
| 操作入口 | 终端命令，或客户端技能目录下的 `task-harness` | 换 AI 客户端、升级 CLI 或技能时 |
| 领域方法 | 你的 Markdown 规则文件、`verify` 模板或 `finance-research` 技能 | 业务规则、验收标准或分析方法有变时 |

**解耦的具体含义**：终端不依赖聊天记录，技能 ZIP 可以离开 PyPI 单独运行，创建普通任务无需金融工具。不同入口遵循同一套文件格式。它们需要能读写同一个工作区，不会自动同步不同机器上的资料。

## 例一：每周交付，持续一个季度

在一个新目录里记录验收周报。示例数据为虚构数据。

```sh
taskkit init quarter-demo
cd quarter-demo
taskkit new weekly --question "每周跟进 15 个验收项，保留各版周报"
```

把本季度的统计范围、交付文件和验收条件补进 `projects/weekly/request.md`。遇到阻塞，记下如何解除，不只写一句“待办”。

```sh
taskkit checkpoint weekly --status blocked --summary "通过 12 项，剩余 3 项待确认" \
  --blocker "待测试同事补齐验收单" --next "按验收单逐项核对，不把未测试计为失败"
```

下次在同一个工作区，换助手或换终端都可以：

```sh
taskkit resume weekly
taskkit checkpoint weekly --summary "收到 2 份验收单，仍有 1 项未测试" --next "核对通过率后交付周报"
```

下面用终端写一份示例周报，核对后再记录交付。`--deliverable` 相对**任务目录**，不是终端所在的文件夹。

```sh
mkdir -p projects/weekly/deliverables
printf '%s\n' '共 15 项，通过 14 项，未测试 1 项。通过率 93.3%。' > projects/weekly/deliverables/weekly-v1.md
cat projects/weekly/deliverables/weekly-v1.md
taskkit checkpoint weekly --status done --summary "本周验收周报已交付" \
  --deliverable deliverables/weekly-v1.md --review "核对总数 14+1=15，复算 14/15=93.3%"
taskkit history weekly
```

下一周继续这个任务，另存 `weekly-v2.md`，不要改掉已经交出的 v1。若进入另一个季度并且统计范围换了，可以新建一个任务，在任务要求里指向本季度的最后一版。是否续做，取决于交付目标，不取决于日期。

## 例二：团队有自己的审稿或验收标准

把稳定的做法存成一个本地 Markdown 文件，例如 `playbooks.local/review.md`。它可以写明材料来源、哪些数字必须复核、什么情况下停止、交付物如何命名。可参考[产品验收周报](../examples/playbooks/acceptance.md)。

```sh
taskkit new annual-review --playbook playbooks.local/review.md --question "按内部标准审阅年度总结"
```

`--playbook` 只用于通用任务。它把**当时的文本**写入该任务的 `request.md`，不复制整套目录，不运行文件中的命令。以后改进方法，新任务能采用新版，旧任务仍保留原来的要求。只传入你希望随任务一起保存的内容，不要包含密钥、账号或不宜共享的资料。

## 例三：财报研究和 API 回归

有些工作除了文字规则，还需要计算或逐项核验。此时使用专门模板：

```sh
taskkit new earnings --template research --scene earnings --question "逐季度比较收入与利润率，保留来源"
taskkit new quotes-api --template verify --scene api --question "复查行情接口的必填字段和缺失值"
```

- [金融研究](../skills/finance-research/references/research.md)：按要求填写来源、指标和验收清单，再用 `taskkit research calculate` 与 `taskkit research check` 生成记录。CLI 已含脚本。若让 AI 助手执行，安装技能时加 `--with-finance`。需要自备数据和权限。
- [API 验证](../skills/task-harness/references/verify.md)：先写明范围、清单和停止条件，再冻结基线，单独采集观测并对账。TaskKit 不替你调用目标 API。

这两种任务仍用 `list`、`checkpoint`、`resume` 和 `history`。记录完毕不等于被验证对象合格。核对报告可以如实保留 FAIL 或 PARTIAL。详见[命令速查](cli.md)。
