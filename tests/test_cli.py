"""End-to-end CLI, legacy workspace and standalone skill compatibility."""
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[1]


class TestCLI(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.home = Path(tmp.name).resolve()
        self.work = self.home / "工作 区"
        self.work.mkdir()
        self.env = dict(os.environ, HOME=str(self.home), USERPROFILE=str(self.home),
                        PYTHONPATH=str(ROOT / "src"), PYTHONUTF8="1")
        for key in ("TASK_HARNESS_HOME", "CODEX_SESSION_ID", "CODEX_THREAD_ID", "CLAUDE_SESSION_ID"):
            self.env.pop(key, None)

    def cli(self, *args, cwd=None, code=0):
        proc = subprocess.run([sys.executable, "-B", "-m", "agent_taskkit", *args, "--json"],
                              env=self.env, cwd=cwd or self.work, encoding="utf-8",
                              stdin=subprocess.DEVNULL, capture_output=True)
        self.assertEqual(proc.returncode, code, proc.stdout + proc.stderr)
        return json.loads(proc.stdout)

    def test_long_running_task_and_delivery_integrity(self):
        self.cli("init", "--tasks-dir", "work/briefs")
        task = Path(self.cli("new", "weekly", "-q", "跟踪验收进度")["task"])
        self.assertEqual(task, self.work / "work/briefs/weekly")
        self.assertEqual(self.cli("resume", "weekly")["state"], "NO_HANDOFF")
        report = task / "v1.md"
        report.write_text("12 / 15", encoding="utf-8")
        self.cli("checkpoint", "--status", "done", "-s", "验收 12 项", "-d", "v1.md",
                 "--review", "对照工单复算通过率")
        self.cli("checkpoint", "weekly", "-s", "收到两项新结果", "-n", "核实后写第二版", cwd=task)
        row = self.cli("--root", str(self.work), "resume", "weekly", cwd=self.home)
        self.assertEqual(row["next_step"], "核实后写第二版")
        self.assertEqual(row["deliverables"], ["v1.md"])
        self.assertEqual(row["last_delivery"], "000001")
        self.assertEqual(len(self.cli("history", "weekly")["history"]), 2)
        self.assertEqual(self.cli("list")["tasks"][0]["topic"], "weekly")
        self.assertFalse(self.cli("doctor")["errors"])
        report.write_text("14 / 15", encoding="utf-8")
        self.assertEqual(self.cli("resume", "weekly", code=1)["state"], "NEEDS_ATTENTION")
        self.assertTrue(self.cli("doctor", code=1)["errors"])
        self.cli("checkpoint", "weekly", "-s", "new", "-n", "later", code=2)
        self.assertEqual(len(self.cli("history", "weekly")["history"]), 2)

    def test_domains_and_templates(self):
        self.cli("init")
        method = self.home / "审稿规则.md"
        method.write_text("逐项对照原始引文。", encoding="utf-8")
        task = Path(self.cli("new", "editorial", "--playbook", str(method))["task"])
        method.unlink()
        brief = (task / "request.md").read_text(encoding="utf-8")
        self.assertIn("逐项对照原始引文。", brief)
        self.assertNotIn(str(self.home), brief)
        self.cli("new", "missing", "--playbook", str(method), code=2)
        self.assertFalse((self.work / "projects/missing").exists())
        self.cli("new", "review", "--template", "team")
        self.cli("new", "web", "--template", "verify", "--scene", "api")
        self.cli("new", "fund", "--template", "research", "--scene", "earnings")
        self.assertEqual({r["template"] for r in self.cli("list")["tasks"]},
                         {"general", "team", "verify", "research"})
        self.cli("checkpoint", "-s", "ambiguous", "-n", "never", code=2)
        self.cli("research", "check", "editorial", "--out", "outputs/x.json", code=2)
        self.assertEqual(self.cli("resume", "fund")["template"], "research")

    def test_install_and_independent_client_handoffs(self):
        self.assertEqual(len(self.cli("install", "all", "--with-finance")["skills"]), 4)
        codex = self.home / ".agents/skills/task-harness"
        claude = self.home / ".claude/skills/task-harness"
        self.assertEqual(self.cli("install", "codex")["skills"][0]["action"], "unchanged")

        def standalone(skill, *args):
            return json.loads(subprocess.check_output(
                [sys.executable, "-B", str(skill / "scripts/harness.py"), *args, "--root", str(self.work)],
                cwd=self.work, env=self.env,
            ))

        standalone(codex, "new", "--topic", "shared", "--question", "复查")
        standalone(codex, "checkpoint", "--topic", "shared", "--status", "active",
                   "--summary", "已收材料", "--next", "复算")
        self.assertEqual(self.cli("resume", "shared")["next_step"], "复算")
        self.cli("checkpoint", "shared", "-s", "已复算", "-n", "提交")
        self.assertEqual(standalone(claude, "handoff", "--topic", "shared")["summary"], "已复算")
        (codex / "SKILL.md").write_text("my edits", encoding="utf-8")
        self.cli("install", "codex", "--update", code=2)
        self.assertEqual((codex / "SKILL.md").read_text(encoding="utf-8"), "my edits")

    def test_missing_arguments_and_existing_project(self):
        (self.work / "AGENTS.md").write_text("Existing instructions.", encoding="utf-8")
        self.cli("new", "draft", code=2)
        self.cli("init")
        self.assertEqual((self.work / "AGENTS.md").read_text(encoding="utf-8"), "Existing instructions.")
        self.cli("new", "draft")
        self.cli("checkpoint", "draft", code=2)
        self.cli("checkpoint", "draft", "--summary", "empty next step", code=2)
        self.cli("checkpoint", "draft", "--status", "blocked", "-s", "waiting", "-n", "check", code=2)
        self.assertEqual(self.cli("history", "draft")["history"], [])

    def test_conflicting_second_client_leaves_first_alone(self):
        existing = self.home / ".claude/skills/task-harness"
        existing.mkdir(parents=True)
        (existing / "SKILL.md").write_text("manual install", encoding="utf-8")
        self.cli("install", "all", "--update", code=2)
        self.assertFalse((self.home / ".agents/skills/task-harness").exists())

    def test_domain_report_with_handoff_and_replay(self):
        subprocess.run([sys.executable, "-B", str(ROOT / "examples/research_demo.py"),
                        "--root", str(self.work)], check=True, capture_output=True, env=self.env)
        report = "outputs/research-review-01.json"
        result = self.cli("research", "replay", "example-finance", "--report", report)
        self.assertEqual(result["assessment"], "PASS")
        row = self.cli("checkpoint", "example-finance", "--status", "done",
                       "-s", "合成数据示例", "-d", "deliverables/report-v1.md",
                       "--review", "已复算示例增长率和利润率", "--report", report)
        self.assertEqual(row["assessment"], "PASS")
        self.assertEqual(self.cli("resume", "example-finance")["recorded_status"], "done")
