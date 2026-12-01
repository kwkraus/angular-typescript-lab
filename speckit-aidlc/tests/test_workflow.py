from __future__ import annotations

import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


PACKAGE = Path(__file__).resolve().parents[1]
SPECIFY = shutil.which("specify")


@unittest.skipUnless(SPECIFY, "Spec Kit CLI is not installed")
class NativeWorkflowTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.temp = tempfile.TemporaryDirectory(prefix="aidlc-speckit-")
        cls.addClassCleanup(cls.temp.cleanup)
        cls.root = Path(cls.temp.name)
        cls.base = cls.root / "base"
        cls.base.mkdir()
        cls._command(
            cls.base,
            SPECIFY, "init", "--here", "--integration", "copilot", "--script", "py",
            "--ignore-agent-tools", "--non-interactive",
        )
        template = cls.base / ".specify" / "templates" / "spec-template.md"
        template.write_text(
            template.read_text(encoding="utf-8")
            + "\n## Existing Template Convention\n\nKeep the project-specific convention.\n",
            encoding="utf-8",
        )
        constitution = cls.base / ".specify" / "memory" / "constitution.md"
        constitution.write_text("# Existing Constitution\n\nPreserve this project policy.\n", encoding="utf-8")
        custom_skill = cls.base / ".github" / "skills" / "custom-local" / "SKILL.md"
        custom_skill.parent.mkdir(parents=True)
        custom_skill.write_text("---\nname: custom-local\ndescription: Existing skill\n---\n", encoding="utf-8")

        existing_preset = cls.root / "existing-preset"
        (existing_preset / "templates").mkdir(parents=True)
        (existing_preset / "preset.yml").write_text(
            'schema_version: "1.0"\n'
            'preset:\n  id: "local-standards"\n  name: "Local standards"\n  version: "1.0.0"\n'
            '  description: "Existing project standards"\n'
            'requires:\n  speckit_version: ">=1.3.1"\n'
            'provides:\n  templates:\n    - type: "template"\n      name: "spec-template"\n'
            '      file: "templates/addendum.md"\n      strategy: "append"\n',
            encoding="utf-8",
        )
        (existing_preset / "templates" / "addendum.md").write_text(
            "## Existing Preset Convention\n\nKeep the other preset's convention.\n", encoding="utf-8"
        )
        cls._command(cls.base, SPECIFY, "preset", "add", "--dev", str(existing_preset))

        existing_extension = cls.root / "existing-extension"
        (existing_extension / "commands").mkdir(parents=True)
        (existing_extension / "extension.yml").write_text(
            'schema_version: "1.0"\n'
            'extension:\n  id: "local-tools"\n  name: "Local tools"\n  version: "1.0.0"\n'
            '  description: "Existing project commands"\n'
            'requires:\n  speckit_version: ">=1.3.1"\n'
            'provides:\n  commands:\n    - name: "speckit.local-tools.review"\n'
            '      file: "commands/review.md"\n      description: "Review local conventions"\n',
            encoding="utf-8",
        )
        (existing_extension / "commands" / "review.md").write_text(
            "---\ndescription: Review local conventions\n---\n\nReview this project.\n", encoding="utf-8"
        )
        cls._command(cls.base, SPECIFY, "extension", "add", "--dev", str(existing_extension))

        existing_workflow = cls.root / "existing-workflow"
        existing_workflow.mkdir()
        (existing_workflow / "workflow.yml").write_text(
            (PACKAGE / "workflow" / "workflow.yml").read_text(encoding="utf-8").replace(
                'id: "aidlc-inception"', 'id: "local-inception"', 1
            ),
            encoding="utf-8",
        )
        cls._command(cls.base, SPECIFY, "workflow", "add", "--dev", str(existing_workflow))
        cls.original_template = template.read_bytes()
        cls.original_constitution = constitution.read_bytes()
        cls.original_skill = custom_skill.read_bytes()
        cls.original_workflow = (cls.base / ".specify" / "workflows" / "local-inception" / "workflow.yml").read_bytes()

        cls._command(cls.base, SPECIFY, "extension", "add", "--dev", str(PACKAGE / "extension"))
        cls._command(cls.base, SPECIFY, "preset", "add", "--dev", str(PACKAGE / "preset"))
        cls._command(cls.base, SPECIFY, "workflow", "add", "--dev", str(PACKAGE / "workflow"))
        fake = PACKAGE / "tests" / "fake_copilot.py"
        if os.name == "nt":
            cls.launcher = cls.root / "fake-copilot.cmd"
            cls.launcher.write_text(f'@echo off\n"{sys.executable}" "{fake}" %*\n', encoding="utf-8")
        else:
            cls.launcher = cls.root / "fake-copilot"
            cls.launcher.write_text(
                f'#!/bin/sh\nexec "{sys.executable}" "{fake}" "$@"\n', encoding="utf-8"
            )
            cls.launcher.chmod(0o755)
        cls.counter = 0

    @staticmethod
    def _command(cwd: Path, *args: str, env: dict[str, str] | None = None) -> subprocess.CompletedProcess:
        result = subprocess.run(
            args, cwd=cwd, env=env, stdin=subprocess.DEVNULL, capture_output=True,
            text=True, encoding="utf-8", errors="replace", timeout=120, check=False,
        )
        if result.returncode:
            raise AssertionError(f"Command failed: {args}\n{result.stdout}\n{result.stderr}")
        return result

    def setUp(self) -> None:
        type(self).counter += 1
        self.project = self.root / f"project-{self.counter}"
        shutil.copytree(self.base, self.project)
        self.log = self.root / f"agent-{self.counter}.log"
        self.prompts = self.root / f"prompts-{self.counter}.log"
        self.env = os.environ.copy()
        self.env.update({
            "SPECKIT_INTEGRATION_COPILOT_EXECUTABLE": str(self.launcher),
            "SPECKIT_COPILOT_ALLOW_ALL_TOOLS": "0",
            "AIDLC_TEST_LOG": str(self.log),
            "AIDLC_TEST_PROMPTS": str(self.prompts),
            "PYTHONUTF8": "1",
        })
        self.env.pop("SPECIFY_FEATURE_DIRECTORY", None)
        self.env.pop("SPECIFY_FEATURE_NO_PERSIST", None)
        self.env.pop("AIDLC_TEST_MODE", None)

    def invoke(self, *args: str, mode: str = "") -> dict:
        env = self.env.copy()
        if mode:
            env["AIDLC_TEST_MODE"] = mode
        proc = subprocess.run(
            [SPECIFY, "workflow", *args, "--json"], cwd=self.project, env=env,
            input="", capture_output=True, text=True, encoding="utf-8",
            errors="replace", timeout=120, check=False,
        )
        try:
            return json.loads(proc.stdout)
        except json.JSONDecodeError as exc:
            self.fail(f"workflow did not return JSON: {args}\nstdout={proc.stdout}\nstderr={proc.stderr}\n{exc}")

    def start(self, *extra: str, mode: str = "") -> dict:
        return self.invoke(
            "run", "aidlc-inception", "-i", "description=A calculator for adding numbers",
            "-i", "feature_name=calculator", *extra, mode=mode,
        )

    def resume(self, run_id: str, *inputs: str, mode: str = "") -> dict:
        args = ["resume", run_id]
        for value in inputs:
            args.extend(["-i", value])
        return self.invoke(*args, mode=mode)

    def expect_gate(self, result: dict, step_id: str) -> str:
        self.assertEqual(result["status"], "paused", result)
        self.assertEqual(result.get("gate", {}).get("step_id"), step_id, result)
        return result["run_id"]

    def feature(self) -> Path:
        pointer = json.loads((self.project / ".specify" / "feature.json").read_text(encoding="utf-8"))
        return self.project / Path(pointer["feature_directory"])

    def error_detail(self, run_id: str) -> str:
        state = json.loads((self.project / ".specify" / "workflows" / "runs" / run_id / "state.json").read_text(encoding="utf-8"))
        return json.dumps(state, ensure_ascii=False)

    def finish_greenfield(self, *, mode: str = "") -> tuple[str, str, str]:
        run_id = self.expect_gate(self.start(mode=mode), "review_requirements")
        self.expect_gate(self.resume(run_id, "g02=approve"), "review_story_approach")
        self.expect_gate(self.resume(run_id, "g03=approve"), "review_stories")
        route = self.resume(run_id, "g04=approve")
        self.expect_gate(route, "review_route")
        match = re.search(r"SHA-256 ([0-9a-f]{64})", route["gate"]["message"])
        checklist = re.search(r"checklist SHA-256 ([0-9a-f]{64})", route["gate"]["message"])
        self.assertIsNotNone(match, route)
        self.assertIsNotNone(checklist, route)
        return run_id, match.group(1), checklist.group(1)

    def test_existing_project_customizations_and_preset_composition_survive_install(self) -> None:
        self.assertEqual(
            (self.project / ".specify" / "templates" / "spec-template.md").read_bytes(),
            self.original_template,
        )
        self.assertEqual(
            (self.project / ".specify" / "memory" / "constitution.md").read_bytes(),
            self.original_constitution,
        )
        self.assertEqual(
            (self.project / ".github" / "skills" / "custom-local" / "SKILL.md").read_bytes(),
            self.original_skill,
        )
        self.assertEqual(
            (self.project / ".specify" / "workflows" / "local-inception" / "workflow.yml").read_bytes(),
            self.original_workflow,
        )
        self.assertTrue((self.project / ".specify" / "extensions" / "local-tools" / "extension.yml").is_file())
        self.assertTrue((self.project / ".github" / "skills" / "speckit-local-tools-review" / "SKILL.md").is_file())
        self.assertTrue((self.project / ".specify" / "presets" / "local-standards" / "preset.yml").is_file())
        self.expect_gate(self.start(), "review_requirements")
        spec = (self.feature() / "spec.md").read_text(encoding="utf-8")
        self.assertIn("Keep the project-specific convention.", spec)
        self.assertIn("Keep the other preset's convention.", spec)
        self.assertIn("## Context and Constraints", spec)

    def test_existing_non_python_initialization_can_add_python_scripts(self) -> None:
        project = self.root / f"non-python-{self.counter}"
        project.mkdir()
        self._command(
            project,
            SPECIFY, "init", "--here", "--integration", "copilot", "--script", "ps",
            "--ignore-agent-tools", "--non-interactive",
        )
        template = project / ".specify" / "templates" / "spec-template.md"
        template.write_text(
            template.read_text(encoding="utf-8") + "\n## Existing Convention\n\nPreserve this.\n",
            encoding="utf-8",
        )
        before = template.read_bytes()
        self._command(project, SPECIFY, "integration", "upgrade", "copilot", "--script", "py")
        self.assertEqual(template.read_bytes(), before)
        self.assertTrue((project / ".specify" / "scripts" / "python" / "common.py").is_file())
        self.assertTrue((project / ".specify" / "scripts" / "python" / "create_new_feature.py").is_file())
        self.assertTrue((project / ".specify" / "scripts" / "powershell").is_dir())
        self._command(project, SPECIFY, "extension", "add", "--dev", str(PACKAGE / "extension"))
        self._command(project, SPECIFY, "preset", "add", "--dev", str(PACKAGE / "preset"))
        self._command(project, SPECIFY, "workflow", "add", "--dev", str(PACKAGE / "workflow"))
        self.project = project
        self.expect_gate(self.start(), "review_requirements")

    def test_existing_component_ids_require_preflight_before_install(self) -> None:
        for component in ("extension", "preset"):
            manifest = self.project / ".specify" / f"{component}s" / "aidlc" / f"{component}.yml"
            original = manifest.read_bytes()
            result = subprocess.run(
                [SPECIFY, component, "add", "--dev", str(PACKAGE / component)],
                cwd=self.project, capture_output=True, text=True, encoding="utf-8", check=False,
            )
            self.assertNotEqual(result.returncode, 0, result.stdout)
            self.assertEqual(manifest.read_bytes(), original)

        collision = self.root / f"workflow-collision-{self.counter}"
        collision.mkdir()
        (collision / "workflow.yml").write_text(
            (PACKAGE / "workflow" / "workflow.yml").read_text(encoding="utf-8").replace(
                'name: "AIDLC Inception specification"', 'name: "Replacement workflow"', 1
            ),
            encoding="utf-8",
        )
        self._command(self.project, SPECIFY, "workflow", "add", "--dev", str(collision))
        installed = self.project / ".specify" / "workflows" / "aidlc-inception" / "workflow.yml"
        self.assertIn('name: "Replacement workflow"', installed.read_text(encoding="utf-8"))

    def test_greenfield_gates_handoff_and_no_automatic_plan(self) -> None:
        run_id, digest, checklist_digest = self.finish_greenfield()
        self.assertEqual(self.resume(run_id, "g05=approve")["status"], "completed")
        feature = self.feature()
        self.assertFalse((feature / "plan.md").exists())
        self.assertFalse((feature / "tasks.md").exists())
        self.assertEqual(
            self.log.read_text(encoding="utf-8").splitlines(),
            ["requirements", "story-brief", "stories", "route-brief"],
        )
        feature_arg = str(feature.relative_to(self.project))
        verification = self._command(
            self.project, sys.executable, str(self.project / ".specify" / "extensions" / "aidlc" / "scripts" / "guard.py"),
            "verify-handoff", "--run-id", run_id, "--feature", feature_arg, "--digest", digest,
            "--checklist-digest", checklist_digest, env=self.env,
        )
        self.assertEqual(json.loads(verification.stdout)["spec_sha"], digest)
        (feature / "spec.md").write_text((feature / "spec.md").read_text(encoding="utf-8") + "\nChanged\n", encoding="utf-8")
        mismatch = subprocess.run(
            [sys.executable, str(self.project / ".specify" / "extensions" / "aidlc" / "scripts" / "guard.py"),
             "verify-handoff", "--run-id", run_id, "--feature", feature_arg, "--digest", digest,
             "--checklist-digest", checklist_digest],
            cwd=self.project, env=self.env, capture_output=True, text=True, encoding="utf-8", check=False,
        )
        self.assertNotEqual(mismatch.returncode, 0)
        self.assertIn("no longer matches", mismatch.stderr)

    def test_requirements_checklist_is_reviewed_and_bound_to_handoff(self) -> None:
        run_id, digest, checklist_digest = self.finish_greenfield(mode="create-checklist")
        self.assertEqual(self.resume(run_id, "g05=approve")["status"], "completed")
        feature = self.feature()
        checklist = feature / "checklists" / "requirements.md"
        self.assertIn("Review calculation", checklist.read_text(encoding="utf-8"))
        args = [
            sys.executable, str(self.project / ".specify" / "extensions" / "aidlc" / "scripts" / "guard.py"),
            "verify-handoff", "--run-id", run_id, "--feature", str(feature.relative_to(self.project)),
            "--digest", digest, "--checklist-digest", checklist_digest,
        ]
        self._command(self.project, *args, env=self.env)
        checklist.write_text(checklist.read_text(encoding="utf-8") + "\nUnreviewed.\n", encoding="utf-8")
        result = subprocess.run(
            args, cwd=self.project, env=self.env, capture_output=True, text=True, encoding="utf-8", check=False,
        )
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("checklists no longer match", result.stderr)

    def test_checklist_edit_during_requirements_review_blocks(self) -> None:
        run_id = self.expect_gate(self.start(mode="create-checklist"), "review_requirements")
        checklist = self.feature() / "checklists" / "requirements.md"
        checklist.write_text("changed after review\n", encoding="utf-8")
        self.assertEqual(self.resume(run_id, "g02=approve")["status"], "failed")
        self.assertIn("protected project files", self.error_detail(run_id))

    def test_brownfield_requires_context_review(self) -> None:
        (self.project / "src").mkdir()
        (self.project / "src" / "main.py").write_text("print('existing')\n", encoding="utf-8")
        run_id = self.expect_gate(self.start(), "review_context")
        self.assertEqual(self.log.read_text(encoding="utf-8").splitlines(), ["context"])
        self.expect_gate(self.resume(run_id, "g01=approve"), "review_requirements")
        self.expect_gate(self.resume(run_id, "g02=approve"), "review_story_approach")
        self.expect_gate(self.resume(run_id, "g03=approve"), "review_stories")
        self.expect_gate(self.resume(run_id, "g04=approve"), "review_route")
        self.assertEqual(self.resume(run_id, "g05=approve")["status"], "completed")
        self.assertEqual((self.project / "src" / "main.py").read_text(encoding="utf-8"), "print('existing')\n")

    def test_skipped_story_ceremony_still_populates_native_scenario(self) -> None:
        run_id = self.expect_gate(self.start(), "review_requirements")
        result = self.resume(run_id, "g02=approve", mode="skip-stories")
        self.expect_gate(result, "review_route")
        self.assertIn("Given", (self.feature() / "spec.md").read_text(encoding="utf-8"))
        self.assertEqual(self.resume(run_id, "g05=approve")["status"], "completed")

    def test_rejection_and_revision_reuse_feature_with_fresh_gates(self) -> None:
        run_id = self.expect_gate(self.start(), "review_requirements")
        feature = self.feature()
        self.assertEqual(self.resume(run_id, "g02=reject")["status"], "aborted")
        spec_path = feature / "spec.md"
        spec_path.write_text(spec_path.read_text(encoding="utf-8") + "\n## Reviewer Notes\n\nKeep this content.\n", encoding="utf-8")
        revised = self.start("-i", "feature_mode=existing", "-i", "feedback=add subtraction")
        self.expect_gate(revised, "review_requirements")
        self.assertNotEqual(run_id, revised["run_id"])
        self.assertEqual(feature, self.feature())
        self.assertEqual(len([p for p in (self.project / "specs").iterdir() if p.is_dir()]), 1)
        self.assertIn("Keep this content.", spec_path.read_text(encoding="utf-8"))
        self.assertIn("add subtraction", self.prompts.read_text(encoding="utf-8"))
        self.assertIn("subtract", spec_path.read_text(encoding="utf-8"))

    def test_edit_during_requirements_and_story_review_blocks(self) -> None:
        run_id = self.expect_gate(self.start(), "review_requirements")
        spec_path = self.feature() / "spec.md"
        spec_path.write_text(spec_path.read_text(encoding="utf-8").replace("add two", "multiply two"), encoding="utf-8")
        result = self.resume(run_id, "g02=approve")
        self.assertEqual(result["status"], "failed", result)
        self.assertIn("changed after its review snapshot", self.error_detail(run_id))

    def test_story_authoring_cannot_change_approved_requirements(self) -> None:
        run_id = self.expect_gate(self.start(), "review_requirements")
        self.expect_gate(self.resume(run_id, "g02=approve"), "review_story_approach")
        result = self.resume(run_id, "g03=approve", mode="change-requirements")
        self.assertEqual(result["status"], "failed", result)
        self.assertIn("protected specification sections", self.error_detail(run_id))

    def test_requirements_cannot_change_approved_brownfield_context(self) -> None:
        (self.project / "src").mkdir()
        (self.project / "src" / "main.py").write_text("print('existing')\n", encoding="utf-8")
        run_id = self.expect_gate(self.start(), "review_context")
        result = self.resume(run_id, "g01=approve", mode="modify-context")
        self.assertEqual(result["status"], "failed", result)
        self.assertIn("approved existing-system context changed", self.error_detail(run_id))

    def test_edit_during_story_approach_review_blocks(self) -> None:
        run_id = self.expect_gate(self.start(), "review_requirements")
        self.expect_gate(self.resume(run_id, "g02=approve"), "review_story_approach")
        spec_path = self.feature() / "spec.md"
        spec_path.write_text(spec_path.read_text(encoding="utf-8") + "\nUnreviewed.\n", encoding="utf-8")
        self.assertEqual(self.resume(run_id, "g03=approve")["status"], "failed")
        self.assertIn("changed after its review snapshot", self.error_detail(run_id))

    def test_edit_during_story_review_blocks(self) -> None:
        run_id = self.expect_gate(self.start(), "review_requirements")
        self.expect_gate(self.resume(run_id, "g02=approve"), "review_story_approach")
        self.expect_gate(self.resume(run_id, "g03=approve"), "review_stories")
        spec_path = self.feature() / "spec.md"
        spec_path.write_text(spec_path.read_text(encoding="utf-8") + "\nUnreviewed.\n", encoding="utf-8")
        self.assertEqual(self.resume(run_id, "g04=approve")["status"], "failed")
        self.assertIn("changed after its review snapshot", self.error_detail(run_id))

    def test_gate_pause_edit_at_handoff_blocks(self) -> None:
        run_id, _, _ = self.finish_greenfield()
        spec_path = self.feature() / "spec.md"
        spec_path.write_text(spec_path.read_text(encoding="utf-8") + "\nUnreviewed change.\n", encoding="utf-8")
        self.assertEqual(self.resume(run_id, "g05=approve")["status"], "failed")
        self.assertIn("changed after its review snapshot", self.error_detail(run_id))

    def test_out_of_phase_file_and_preapproval_block(self) -> None:
        result = self.start(mode="create-plan")
        self.assertEqual(result["status"], "failed", result)
        self.assertIn("protected project files", self.error_detail(result["run_id"]))
        second = self.start("-i", "g02=approve")
        self.assertEqual(second["status"], "failed", second)
        self.assertIn("every gate verdict empty", self.error_detail(second["run_id"]))

    def test_existing_plan_is_allowed_but_code_modification_blocks(self) -> None:
        first = self.expect_gate(self.start(), "review_requirements")
        self.assertEqual(self.resume(first, "g02=reject")["status"], "aborted")
        plan = self.feature() / "plan.md"
        plan.write_text("existing plan\n", encoding="utf-8")
        (self.project / "src").mkdir()
        source = self.project / "src" / "main.py"
        source.write_text("print('existing')\n", encoding="utf-8")
        revision = self.expect_gate(self.start("-i", "feature_mode=existing"), "review_context")
        result = self.resume(revision, "g01=approve", mode="modify-code")
        self.assertEqual(result["status"], "failed", result)
        self.assertIn("protected project files", self.error_detail(revision))
        self.assertEqual(plan.read_text(encoding="utf-8"), "existing plan\n")
        self.assertEqual(source.read_text(encoding="utf-8"), "changed outside inception\n")

    def test_stale_policy_index_blocks_before_feature_creation(self) -> None:
        policy = (
            self.project / ".specify" / "extensions" / "aidlc" / "guidance" / "standards"
            / "tfo-standards" / "06-security-architecture" / "baseline" / "security-baseline.opt-in.md"
        )
        policy.write_text(policy.read_text(encoding="utf-8") + "\nChanged after indexing.\n", encoding="utf-8")
        result = self.start()
        self.assertEqual(result["status"], "failed", result)
        self.assertIn("policy index is missing or stale", self.error_detail(result["run_id"]))
        self.assertFalse((self.project / "specs").exists())

    def test_incomplete_story_capture_cannot_reach_gate(self) -> None:
        run_id = self.expect_gate(self.start(), "review_requirements")
        result = self.resume(run_id, "g02=approve", mode="truncated-brief")
        self.assertEqual(result["status"], "failed", result)
        self.assertIn("capture is incomplete", self.error_detail(run_id))

    def test_incomplete_route_capture_cannot_reach_gate(self) -> None:
        run_id = self.expect_gate(self.start(), "review_requirements")
        self.expect_gate(self.resume(run_id, "g02=approve"), "review_story_approach")
        self.expect_gate(self.resume(run_id, "g03=approve"), "review_stories")
        result = self.resume(run_id, "g04=approve", mode="truncated-route")
        self.assertEqual(result["status"], "failed", result)
        self.assertIn("route assessment capture is incomplete", self.error_detail(run_id))

    def test_route_questions_pause_without_approval_option(self) -> None:
        run_id = self.expect_gate(self.start(), "review_requirements")
        self.expect_gate(self.resume(run_id, "g02=approve"), "review_story_approach")
        self.expect_gate(self.resume(run_id, "g03=approve"), "review_stories")
        result = self.resume(run_id, "g04=approve", mode="route-questions")
        self.expect_gate(result, "clarify_route")
        self.assertEqual(result["gate"]["options"], ["reject"])
        self.assertIn("Who will review the later plan?", result["gate"]["message"])

    def test_handoff_rejects_incomplete_or_missing_origin(self) -> None:
        run_id, digest, checklist_digest = self.finish_greenfield()
        feature_arg = str(self.feature().relative_to(self.project))
        script = self.project / ".specify" / "extensions" / "aidlc" / "scripts" / "guard.py"
        for origin, expected in ((run_id, "not complete"), ("missing-run", "cannot verify")):
            with self.subTest(origin=origin):
                result = subprocess.run(
                    [sys.executable, str(script), "verify-handoff", "--run-id", origin,
                     "--feature", feature_arg, "--digest", digest, "--checklist-digest", checklist_digest],
                    cwd=self.project, env=self.env, capture_output=True, text=True, encoding="utf-8",
                    check=False,
                )
                self.assertNotEqual(result.returncode, 0)
                self.assertIn(expected, result.stderr)

    def test_unresolved_requirements_pause_without_approval_option(self) -> None:
        result = self.start(mode="unresolved-requirements")
        self.expect_gate(result, "clarify_requirements")
        self.assertEqual(result["gate"]["options"], ["reject"])

    def test_story_questions_pause_without_approval_option(self) -> None:
        run_id = self.expect_gate(self.start(), "review_requirements")
        result = self.resume(run_id, "g02=approve", mode="story-questions")
        self.expect_gate(result, "clarify_story_approach")
        self.assertEqual(result["gate"]["options"], ["reject"])
        self.assertIn("What precision is required?", result["gate"]["message"])

    def test_unresolved_stories_pause_without_approval_option(self) -> None:
        run_id = self.expect_gate(self.start(), "review_requirements")
        self.expect_gate(self.resume(run_id, "g02=approve"), "review_story_approach")
        result = self.resume(run_id, "g03=approve", mode="unresolved-stories")
        self.expect_gate(result, "clarify_stories")
        self.assertEqual(result["gate"]["options"], ["reject"])

    def test_future_verdict_cannot_auto_approve_unseen_story_approach(self) -> None:
        run_id = self.expect_gate(self.start(), "review_requirements")
        result = self.resume(run_id, "g02=approve", "g03=approve")
        self.assertEqual(result["status"], "failed", result)
        self.assertIn("before its candidate", self.error_detail(run_id))


if __name__ == "__main__":
    unittest.main()
