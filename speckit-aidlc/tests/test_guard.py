from __future__ import annotations

import importlib.util
import json
import os
import shutil
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch


PACKAGE = Path(__file__).resolve().parents[1]
SCRIPTS = PACKAGE / "extension" / "scripts"
sys.path.insert(0, str(SCRIPTS))
spec = importlib.util.spec_from_file_location("aidlc_guard_test", SCRIPTS / "guard.py")
assert spec is not None and spec.loader is not None
guard = importlib.util.module_from_spec(spec)
spec.loader.exec_module(guard)
import policy_index


class GuardUnitTests(unittest.TestCase):
    def test_sections_ignore_fences_and_reject_duplicates(self) -> None:
        text = "# Title\r\n## Requirements *(mandatory)*\r\n```\r\n## Not a heading\r\n```\r\n## Success Criteria\r\nDone\r\n"
        parsed = guard.sections(text)
        self.assertIn("requirements", parsed)
        self.assertNotIn("not a heading", parsed)
        self.assertEqual(guard.sha256(guard.normalized(text)), guard.sha256(text.replace("\r\n", "\n")))
        with self.assertRaisesRegex(guard.GuardError, "duplicate"):
            guard.sections("## Requirements\nA\n## Requirements *(mandatory)*\nB\n")

    def test_brief_requires_complete_valid_and_safe_capture(self) -> None:
        base = {
            "AIDLC_STDOUT_TRUNCATED": "false", "AIDLC_STDERR_TRUNCATED": "false",
            "AIDLC_TIMED_OUT": "false", "AIDLC_INTERRUPTED": "false", "AIDLC_EXIT_CODE": "0",
            "AIDLC_CAPTURE": 'AIDLC_STORY_BRIEF_BEGIN\n{"include":true,"reason":"user impact","approach":"journeys","questions":[]}\nAIDLC_STORY_BRIEF_END',
        }
        with patch.dict(os.environ, base, clear=True):
            self.assertTrue(guard.parse_brief()["include"])
            os.environ["AIDLC_STDOUT_TRUNCATED"] = "true"
            with self.assertRaisesRegex(guard.GuardError, "incomplete"):
                guard.parse_brief()
            os.environ["AIDLC_STDOUT_TRUNCATED"] = "false"
            os.environ["AIDLC_CAPTURE"] = os.environ["AIDLC_CAPTURE"].replace("journeys", "\\u001b[31m")
            with self.assertRaisesRegex(guard.GuardError, "control"):
                guard.parse_brief()

    def test_project_fingerprint_excludes_only_spec_and_run_state(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            feature = root / "specs" / "001-test"
            feature.mkdir(parents=True)
            spec_file = feature / "spec.md"
            spec_file.write_text("before", encoding="utf-8")
            run = root / ".specify" / "workflows" / "runs" / "one"
            run.mkdir(parents=True)
            (run / "state.json").write_text("before", encoding="utf-8")
            source = root / "app.py"
            source.write_text("before", encoding="utf-8")
            with patch.object(guard, "ROOT", root):
                initial = guard.project_fingerprint(spec_file)
                spec_file.write_text("after", encoding="utf-8")
                (run / "state.json").write_text("after", encoding="utf-8")
                self.assertEqual(initial, guard.project_fingerprint(spec_file))
                source.write_text("after", encoding="utf-8")
                self.assertNotEqual(initial, guard.project_fingerprint(spec_file))
                source.write_text("before", encoding="utf-8")
                plan = feature / "plan.md"
                plan.write_text("existing", encoding="utf-8")
                with_plan = guard.project_fingerprint(spec_file)
                self.assertNotEqual(initial, with_plan)
                plan.write_text("modified", encoding="utf-8")
                self.assertNotEqual(with_plan, guard.project_fingerprint(spec_file))
                plan.unlink()
                self.assertNotEqual(with_plan, guard.project_fingerprint(spec_file))
                scoped = guard.project_fingerprint(spec_file, allow_checklists=True)
                checklist = feature / "checklists" / "requirements.md"
                checklist.parent.mkdir()
                checklist.write_text("review", encoding="utf-8")
                self.assertEqual(scoped, guard.project_fingerprint(spec_file, allow_checklists=True))
                self.assertNotEqual(initial, guard.project_fingerprint(spec_file))
                (checklist.parent / "unexpected.py").write_text("code", encoding="utf-8")
                self.assertNotEqual(scoped, guard.project_fingerprint(spec_file, allow_checklists=True))

    def test_route_requires_valid_complete_capture(self) -> None:
        base = {
            "AIDLC_STDOUT_TRUNCATED": "false", "AIDLC_STDERR_TRUNCATED": "false",
            "AIDLC_TIMED_OUT": "false", "AIDLC_INTERRUPTED": "false", "AIDLC_EXIT_CODE": "0",
            "AIDLC_CAPTURE": (
                'AIDLC_ROUTE_BRIEF_BEGIN\n{"plan_depth":"standard","reason":"scope",'
                '"continuation":"Plan separately","questions":[]}\nAIDLC_ROUTE_BRIEF_END'
            ),
        }
        with patch.dict(os.environ, base, clear=True):
            self.assertIn("Plan depth: standard", guard.parse_route()["summary"])
            os.environ["AIDLC_CAPTURE"] = os.environ["AIDLC_CAPTURE"].replace("standard", "invalid")
            with self.assertRaisesRegex(guard.GuardError, "invalid Plan depth"):
                guard.parse_route()
            os.environ["AIDLC_STDOUT_TRUNCATED"] = "true"
            with self.assertRaisesRegex(guard.GuardError, "incomplete"):
                guard.parse_route()

    def test_requirements_cannot_delete_existing_checklists(self) -> None:
        with patch.dict(os.environ, {"AIDLC_BEFORE_CHECKLISTS": '["requirements.md","security.md"]'}, clear=True):
            with self.assertRaisesRegex(guard.GuardError, "security.md"):
                guard.assert_checklists_preserved({"checklist_files": ["requirements.md"]})
            guard.assert_checklists_preserved({"checklist_files": ["requirements.md", "security.md", "new.md"]})

    def test_requirements_reject_empty_sections_and_leftover_template_prompts(self) -> None:
        text = """# Feature Specification: Example
## Requirements
- FR-001: The user can add two numbers.
## Success Criteria
- SC-001: The user sees the sum within ten seconds.
## Context and Constraints
- Cloud Strategy: multi-cloud
- Hosting Model: managed
- resiliency-baseline observability-baseline security-baseline multi-tenancy-isolation platform-cluster
## Assumptions
- None.
## Clarifications
- None.
"""
        parsed = guard.sections(text)
        self.assertEqual(guard.validate_requirements(parsed), [])
        parsed["assumptions"] = "## Assumptions\n<!-- No answer -->\n"
        with self.assertRaisesRegex(guard.GuardError, "section is empty: assumptions"):
            guard.validate_requirements(parsed)
        parsed = guard.sections(text.replace("- FR-001: The user can add two numbers.", "- FR-001: [key interaction]"))
        with self.assertRaisesRegex(guard.GuardError, "template placeholder"):
            guard.validate_requirements(parsed)

    def test_workspace_detection_includes_static_and_infrastructure_sources(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            ignored = root / ".specify" / "scripts"
            ignored.mkdir(parents=True)
            (ignored / "setup.py").write_text("pass\n", encoding="utf-8")
            with patch.object(guard, "ROOT", root):
                self.assertFalse(guard.brownfield())
                page = root / "index.html"
                page.write_text("<main></main>", encoding="utf-8")
                self.assertTrue(guard.brownfield())
                page.unlink()
                (root / "main.tf").write_text('resource "x" "y" {}\n', encoding="utf-8")
                self.assertTrue(guard.brownfield())


class PolicyIndexTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        self.addCleanup(self.temp.cleanup)

    def policy(self, name: str, dependencies: list[str] | None = None) -> None:
        metadata = {
            "aidlc_policy": {
                "id": name, "activation": "source", "triggers": ["consult-companion-opt-in"],
                "phases": ["inception", "plan"], "dependencies": dependencies or [],
                "opt_in": f"{name}.opt-in.md",
            }
        }
        (self.root / f"{name}.md").write_text(
            "---\n" + json.dumps(metadata) + "\n---\n# Policy\n", encoding="utf-8"
        )
        (self.root / f"{name}.opt-in.md").write_text("# Activation\n", encoding="utf-8")

    def test_drift_and_missing_companion_block(self) -> None:
        self.policy("alpha")
        (self.root / "policy-index.yml").write_text(policy_index.index_text(self.root), encoding="utf-8")
        self.assertEqual(len(policy_index.check_index(self.root, require_baselines=False)["policies"]), 1)
        (self.root / "alpha.opt-in.md").write_text("changed\n", encoding="utf-8")
        with self.assertRaisesRegex(policy_index.PolicyError, "stale"):
            policy_index.check_index(self.root, require_baselines=False)
        (self.root / "alpha.opt-in.md").unlink()
        with self.assertRaisesRegex(policy_index.PolicyError, "missing"):
            policy_index.build_index(self.root)

    def test_unresolved_and_cyclic_dependencies_block(self) -> None:
        self.policy("alpha", ["beta"])
        with self.assertRaisesRegex(policy_index.PolicyError, "unresolved"):
            policy_index.build_index(self.root)
        self.policy("beta", ["alpha"])
        with self.assertRaisesRegex(policy_index.PolicyError, "cyclic"):
            policy_index.build_index(self.root)

    def test_duplicate_ids_and_unmapped_opt_ins_block(self) -> None:
        self.policy("alpha")
        shutil.copy2(self.root / "alpha.md", self.root / "duplicate.md")
        with self.assertRaisesRegex(policy_index.PolicyError, "duplicate"):
            policy_index.build_index(self.root)
        (self.root / "duplicate.md").unlink()
        (self.root / "unmapped.opt-in.md").write_text("unused\n", encoding="utf-8")
        with self.assertRaisesRegex(policy_index.PolicyError, "unmapped"):
            policy_index.build_index(self.root)

    def test_support_file_drift_and_broken_local_links_block(self) -> None:
        self.policy("alpha")
        support = self.root / "support.md"
        support.write_text("[Policy](alpha.md)\n", encoding="utf-8")
        (self.root / "policy-index.yml").write_text(policy_index.index_text(self.root), encoding="utf-8")
        self.assertEqual(len(policy_index.check_index(self.root, require_baselines=False)["support_files"]), 1)
        support.write_text("[Missing](missing.md)\n", encoding="utf-8")
        with self.assertRaisesRegex(policy_index.PolicyError, "unresolved local policy link"):
            policy_index.check_index(self.root, require_baselines=False)
        support.write_text("[Policy](alpha.md)\nChanged.\n", encoding="utf-8")
        with self.assertRaisesRegex(policy_index.PolicyError, "stale"):
            policy_index.check_index(self.root, require_baselines=False)

    def test_missing_or_downgraded_platform_baseline_blocks(self) -> None:
        for name in policy_index.REQUIRED_BASELINES:
            self.policy(name)
            path = self.root / f"{name}.md"
            if name != "security-baseline":
                path.write_text(
                    path.read_text(encoding="utf-8").replace('"activation": "source"', '"activation": "mandatory"'),
                    encoding="utf-8",
                )
        (self.root / "policy-index.yml").write_text(policy_index.index_text(self.root), encoding="utf-8")
        with self.assertRaisesRegex(policy_index.PolicyError, "security-baseline"):
            policy_index.check_index(self.root)
        path = self.root / "security-baseline.md"
        path.write_text(
            path.read_text(encoding="utf-8").replace('"activation": "source"', '"activation": "mandatory"'),
            encoding="utf-8",
        )
        (self.root / "policy-index.yml").write_text(policy_index.index_text(self.root), encoding="utf-8")
        self.assertEqual(len(policy_index.check_index(self.root)["policies"]), 5)


if __name__ == "__main__":
    unittest.main()
