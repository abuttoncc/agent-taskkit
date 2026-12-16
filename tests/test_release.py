"""Exercise the public release command with the same interpreter as the tests."""
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from zipfile import ZipFile


ROOT = Path(__file__).resolve().parents[1]


class ReleaseTest(unittest.TestCase):
    def test_packages_match_their_catalogs_and_sources(self):
        with tempfile.TemporaryDirectory() as temporary:
            output = Path(temporary)
            subprocess.run(
                [sys.executable, "-B", str(ROOT / "scripts/build_release.py"), "--out", str(output)],
                cwd=ROOT, check=True, stdout=subprocess.PIPE,
            )
            for name in ("task-harness", "finance-research"):
                with self.subTest(skill=name):
                    source = ROOT / "skills" / name
                    catalog = json.loads((source / "catalog.json").read_text(encoding="utf-8"))
                    self.assertEqual(catalog["license"], "MIT")
                    version = catalog["version"]
                    path = output / f"{name}-{version}.zip"
                    digest = hashlib.sha256(path.read_bytes()).hexdigest()
                    checksum = path.with_suffix(".zip.sha256").read_text(encoding="utf-8")
                    self.assertEqual(checksum.strip(), f"{digest}  {path.name}")
                    with ZipFile(path) as archive:
                        self.assertIsNone(archive.testzip())
                        self.assertEqual(archive.read(f"{name}/LICENSE"), (ROOT / "LICENSE").read_bytes())
                        expected = {
                            f"{name}/{p.relative_to(source).as_posix()}": p.read_bytes()
                            for p in source.rglob("*") if p.is_file() and "__pycache__" not in p.parts
                        }
                        self.assertCountEqual(archive.namelist(), expected.keys())
                        for entry, data in expected.items():
                            self.assertEqual(archive.read(entry), data)

    def test_handoff_demo_keeps_both_editions(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary) / "demo workspace"
            command = [sys.executable, "-B", "-X", "utf8", str(ROOT / "examples/handoff_demo.py"),
                       "--root", str(root)]
            subprocess.run(command, check=True, stdout=subprocess.PIPE)
            task = root / "projects/weekly"
            for number, rate in [(1, "80.0%"), (2, "93.3%")]:
                report = f"deliverables/weekly-v{number}.md"
                self.assertIn(rate, (task / report).read_text(encoding="utf-8"))
                snapshot = task / f"handoffs/{number:06d}.json"
                self.assertEqual(json.loads(snapshot.read_text(encoding="utf-8"))["deliverables"], [report])
            # A second run must not silently overwrite an existing workspace.
            self.assertNotEqual(subprocess.run(command, capture_output=True).returncode, 0)
