#!/usr/bin/env python3
"""Two weekly reports, one task. All data is fictional; no model or network needed."""
import argparse
import json
from pathlib import Path
import subprocess
import sys
import tempfile


CLI = Path(__file__).resolve().parents[1] / "skills/task-harness/scripts/harness.py"


def run(root):
    if root.exists() and any(root.iterdir()):
        raise ValueError("Choose a new or empty directory for the demo.")

    def task(action, *args):
        # Each invocation starts a fresh process; only the workspace carries state.
        result = subprocess.run(
            [sys.executable, "-B", "-X", "utf8", str(CLI), action, "--root", str(root),
             "--topic", "weekly", *args],
            check=True, stdout=subprocess.PIPE,
        )
        return json.loads(result.stdout)

    goal = "用每次提供的验收数字更新周报，保留已交付的各版。"
    folder = Path(task("new", "--question", goal)["task"])
    (folder / "request.md").write_text(f"""# 任务定义

## 目标
{goal}

## 范围与约束
只用示例数据，不推测未通过的原因。

## 材料与方法
按通过项数除以总项数计算通过率，四舍五入到一位小数。
外部事实：无

## 执行与交付
把每版周报另存为 deliverables/weekly-vN.md。

## 完成条件与停止条件
核对项数、通过率和旧版文件，记录交付后停止。
""", encoding="utf-8")
    (folder / "deliverables").mkdir()

    def deliver(version, passed):
        ref = f"deliverables/weekly-v{version}.md"
        line = f"共验收 15 项，通过 {passed} 项，通过率 {passed / 15:.1%}。"
        with (folder / ref).open("x", encoding="utf-8") as output:
            output.write(f"# 验收周报 v{version}\n\n{line}\n")
        saved = (folder / ref).read_text(encoding="utf-8")
        if line not in saved:
            raise RuntimeError(f"Unexpected report contents: {ref}")
        task("checkpoint", "--status", "done", "--summary", f"{ref}：{line}",
             "--deliverable", ref, "--review", "重新读取周报，核对通过项数、总项数和通过率。")
        return line

    print("第一次交付：", deliver(1, 12))
    print("新会话读回：", task("handoff")["summary"])
    print("补充数据后：", deliver(2, 14))
    print("交接检查：", task("handoff")["state"], "（两版交付文件均与记录一致）")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, help="keep the example in a new or empty directory")
    args = parser.parse_args()
    if args.root is None:
        with tempfile.TemporaryDirectory() as tmp:
            run(Path(tmp))
    else:
        try:
            run(args.root.resolve())
        except ValueError as exc:
            parser.error(str(exc))
