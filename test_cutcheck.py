import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from cutcheck import validate

ROOT = Path(__file__).resolve().parent
EXAMPLE = ROOT / "examples" / "night-walk.json"


class CutSheetTests(unittest.TestCase):
    def setUp(self):
        self.plan = json.loads(EXAMPLE.read_text(encoding="utf-8"))

    def test_example_via_cli(self):
        result = subprocess.run([sys.executable, str(ROOT / "cutcheck.py"), str(EXAMPLE)], capture_output=True)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn(b"15000 ms", result.stdout)

    def test_gap(self):
        self.plan["shots"][1]["start_ms"] += 1
        self.assertTrue(any("gap" in e for e in validate(self.plan)))

    def test_overlap(self):
        self.plan["shots"][1]["start_ms"] -= 1
        self.assertTrue(any("overlap" in e for e in validate(self.plan)))

    def test_unknown_asset(self):
        self.plan["shots"][0]["asset"] = "absent"
        self.assertTrue(any("unknown asset" in e for e in validate(self.plan)))

    def test_source_bounds(self):
        self.plan["shots"][0].update(source_in_ms=7000, source_out_ms=11000)
        self.assertTrue(any("exceeds video length" in e for e in validate(self.plan)))

    def test_runtime_mismatch(self):
        self.plan["duration_ms"] += 1
        self.assertTrue(any("timeline ends" in e for e in validate(self.plan)))

    def test_known_duration_without_trim(self):
        self.plan["assets"]["platform"]["duration_ms"] = 3999
        self.assertIn("shot 1: shot exceeds video length (3999 ms)", validate(self.plan))

    def test_verified_trim_at_boundary(self):
        self.plan["shots"][0].update(source_in_ms=5000, source_out_ms=9000)
        self.assertEqual(validate(self.plan), [])

    def test_unknown_video_duration(self):
        del self.plan["assets"]["platform"]["duration_ms"]
        self.assertEqual(validate(self.plan), [])

    def test_invalid_trims(self):
        shot = self.plan["shots"][0]
        shot["source_in_ms"] = 0
        self.assertIn("shot 1: invalid source range", validate(self.plan))
        shot["source_out_ms"] = 3999
        self.assertIn("shot 1: source and timeline duration differ", validate(self.plan))
        shot.update(asset="street", source_out_ms=4000)
        self.assertIn("shot 1: source range requires a video asset", validate(self.plan))

    def test_invalid_shot_fields(self):
        shot = self.plan["shots"][0]
        for key, value in [("start_ms", False), ("start_ms", -1), ("end_ms", 4000.0),
                           ("end_ms", 0), ("visual", " "), ("audio", None), ("asset", [])]:
            with self.subTest(key=key, value=value):
                original = shot[key]
                shot[key] = value
                self.assertTrue(validate(self.plan))
                shot[key] = original

    def test_invalid_containers_and_metadata(self):
        for key, value in [("title", " "), ("checks", [""]), ("checks", None),
                           ("duration_ms", True), ("shots", []), ("shots", [None]),
                           ("assets", {}), ("assets", {"platform": 1})]:
            with self.subTest(key=key, value=value):
                self.assertTrue(validate({**self.plan, key: value}))
        self.assertTrue(validate([]))

    def test_still_cannot_have_duration(self):
        self.plan["assets"]["street"]["duration_ms"] = 4000
        self.assertIn("invalid asset duration: street", validate(self.plan))

    def test_worked_example(self):
        doc = ROOT / "skills/cutsheet/references/format.md"
        example = doc.read_text(encoding="utf-8").split("```json\n")[1].split("```")[0]
        self.assertEqual(validate(json.loads(example)), [])


class CommandTests(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.work = Path(directory.name)
        self.path = self.work / "剪辑 单.json"
        self.script = ROOT / "cutcheck.py"

    def invoke(self, *options):
        return subprocess.run([sys.executable, str(self.script), *options, str(self.path)],
                              cwd=self.work, capture_output=True)

    def test_standalone_install(self):
        installed = self.work / ".agents/skills/cutsheet"
        shutil.copytree(ROOT / "skills/cutsheet", installed)
        self.script = installed / "scripts/cutcheck.py"
        shutil.copyfile(ROOT / "examples/night-walk-12s.json", self.path)
        result = self.invoke()
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout.strip(), b"OK: 3 shots, 12000 ms")

    def test_invalid_plan_has_no_markdown(self):
        self.path.write_bytes(b'{}')
        result = self.invoke("--markdown")
        self.assertEqual(result.returncode, 1)
        self.assertIn(b"ERROR: title", result.stderr)
        self.assertEqual(result.stdout, b"")

    def test_input_errors(self):
        for content in (None, b'{', b'\xff', b'{"a":1,"a":2}', b'{"a":NaN}'):
            with self.subTest(content=content):
                if content is not None:
                    self.path.write_bytes(content)
                result = self.invoke()
                self.assertEqual(result.returncode, 2)
                self.assertIn(b"ERROR:", result.stderr)
                self.assertNotIn(b"Traceback", result.stderr)

    def test_export_utf8_bom_and_plain_text(self):
        plan = json.loads(EXAMPLE.read_text(encoding="utf-8"))
        plan["shots"][0].update(visual="左|右\n<字幕>", source_in_ms=100, source_out_ms=4100)
        self.path.write_text(json.dumps(plan, ensure_ascii=False), encoding="utf-8-sig")
        original = self.path.read_bytes()
        result = self.invoke("--markdown")
        self.assertEqual(result.returncode, 0, result.stderr)
        output = result.stdout.decode("utf-8")
        self.assertIn("左\\|右<br>&lt;字幕&gt;", output)
        self.assertIn("100–4100", output)
        self.assertIn(plan["checks"][0], output)
        self.assertEqual(self.path.read_bytes(), original)

    def test_export_chinese_file_matches_preview(self):
        shutil.copyfile(EXAMPLE, self.path)
        dest = self.work / "中文 剪辑单.md"
        args = ["--markdown", "--lang", "zh"]
        result = self.invoke(*args, "--output", str(dest))
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout, b"")
        self.assertEqual(dest.read_bytes(), self.invoke(*args).stdout)
        text = dest.read_text(encoding="utf-8")
        self.assertIn("源片取段（毫秒）", text)
        self.assertIn("## 待确认", text)

    def test_export_never_overwrites_existing_file(self):
        shutil.copyfile(EXAMPLE, self.path)
        dest = self.work / "original.md"
        dest.write_bytes(b"keep this")
        for target in [dest, self.path]:
            original = target.read_bytes()
            result = self.invoke("--markdown", "-o", str(target))
            self.assertEqual(result.returncode, 2)
            self.assertIn(b"already exists", result.stderr)
            self.assertEqual(target.read_bytes(), original)

    def test_invalid_plan_does_not_create_export(self):
        self.path.write_bytes(b"{}")
        dest = self.work / "unused.md"
        self.assertEqual(self.invoke("--markdown", "-o", str(dest)).returncode, 1)
        self.assertFalse(dest.exists())

    def test_export_flags_need_markdown(self):
        shutil.copyfile(EXAMPLE, self.path)
        for args in (["--lang", "zh"], ["-o", "test.md"]):
            self.assertEqual(self.invoke(*args).returncode, 2)
