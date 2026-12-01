"""Workflow-owned checks for scoped specification authoring and handoff."""

from __future__ import annotations

import argparse
import hashlib
import importlib.util
import json
import os
import re
import subprocess
import sys
import unicodedata
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parent))
from policy_index import PolicyError, REQUIRED_BASELINES, check_index


ROOT = Path.cwd().resolve()
SKIP_DIRS = {".git", "__pycache__", ".pytest_cache", ".mypy_cache", ".ruff_cache", ".venv", "node_modules"}
SOURCE_EXTENSIONS = {
    ".bicep", ".c", ".cc", ".cpp", ".cs", ".css", ".fs", ".go", ".h", ".hpp",
    ".htm", ".html", ".ipynb", ".java", ".js", ".jsx", ".kt", ".kts", ".less",
    ".php", ".ps1", ".psm1", ".py", ".rb", ".rs", ".sass", ".scala", ".scss",
    ".sh", ".sql", ".svelte", ".swift", ".tf", ".tfvars", ".ts", ".tsx", ".vue",
}
BUILD_FILES = {
    "dockerfile", "package.json", "pom.xml", "build.gradle", "build.gradle.kts",
    "go.mod", "cargo.toml", "pyproject.toml",
}
WORKSPACE_EXCLUDE = {".git", ".github", ".specify", ".tfo-aidlc", "specs", "aidlc-docs", *SKIP_DIRS}
REQ_SECTIONS = {"__preamble__", "requirements", "success criteria", "assumptions", "clarifications", "context and constraints"}
STORY_SECTIONS = {"user scenarios & testing", "actors"}
MARKER = re.compile(r"\[(?:NEEDS CLARIFICATION|TODO|TBD|UNRESOLVED)\b[^\]]*\]", re.IGNORECASE)
PLACEHOLDER = re.compile(
    r"\[(?:specific capability|key interaction|data requirement|behavior,|describe |explain |"
    r"add more user stories|brief title|initial state|action|expected outcome|"
    r"measurable |user satisfaction|business metric|assumption |dependency on|entity \d|"
    r"what it represents|feature name|date|boundary condition|error scenario)",
    re.IGNORECASE,
)


class GuardError(ValueError):
    pass


def sha256(data: str | bytes) -> str:
    if isinstance(data, str):
        data = data.encode("utf-8")
    return hashlib.sha256(data).hexdigest()


def normalized(text: str) -> str:
    return text.replace("\r\n", "\n").replace("\r", "\n")


def require_env(name: str) -> str:
    value = os.environ.get(name, "")
    if not value:
        raise GuardError(f"missing required workflow value: {name}")
    return value


def env_json(name: str) -> Any:
    value = require_env(name)
    try:
        return json.loads(value)
    except json.JSONDecodeError as exc:
        raise GuardError(f"{name} must be valid JSON") from exc


def native_common() -> Any:
    path = ROOT / ".specify" / "scripts" / "python" / "common.py"
    if not path.is_file():
        raise GuardError("initialize Spec Kit with --script py before running this workflow")
    spec = importlib.util.spec_from_file_location("aidlc_native_common", path)
    if spec is None or spec.loader is None:
        raise GuardError("cannot load Spec Kit's native feature resolver")
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


def active_feature() -> tuple[Path, Path]:
    common = native_common()
    paths = common.get_feature_paths(no_persist=True, script_file=ROOT / ".specify" / "scripts" / "python" / "common.py")
    feature = Path(paths.feature_dir)
    if not feature.is_absolute():
        feature = ROOT / feature
    resolved = feature.resolve()
    specs = (ROOT / "specs").resolve()
    if not resolved.is_relative_to(specs) or resolved == specs:
        raise GuardError("the active feature must be a directory beneath this project's specs directory")
    relative = feature.relative_to(ROOT)
    current = ROOT
    for part in relative.parts:
        current = current / part
        if current.is_symlink():
            raise GuardError(f"symlinked active feature is not supported: {current}")
    spec_path = feature / "spec.md"
    if not feature.is_dir() or not spec_path.is_file() or spec_path.is_symlink():
        raise GuardError(f"the active feature must contain a regular spec.md: {feature}")
    return feature, spec_path


def create_feature(name: str, description: str, run_id: str) -> None:
    if os.environ.get("SPECIFY_FEATURE_DIRECTORY") or os.environ.get("SPECIFY_FEATURE_NO_PERSIST"):
        raise GuardError("new feature mode requires SPECIFY_FEATURE_DIRECTORY and SPECIFY_FEATURE_NO_PERSIST to be unset")
    if not re.fullmatch(r"[A-Za-z0-9_-]+", run_id):
        raise GuardError("invalid native workflow run ID")
    slug = re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-")[:30].rstrip("-")
    if not slug:
        raise GuardError("feature_name must contain a letter or digit")
    short_name = f"{slug}-{run_id.lower()}"
    script = ROOT / ".specify" / "scripts" / "python" / "create_new_feature.py"
    if not script.is_file():
        raise GuardError("Spec Kit's Python create_new_feature.py is missing")
    specs = ROOT / "specs"
    matches = []
    if specs.is_dir():
        pattern = re.compile(rf"^(\d+)-{re.escape(short_name)}$")
        matches = [(p, pattern.fullmatch(p.name)) for p in specs.iterdir() if p.is_dir()]
        matches = [(p, match) for p, match in matches if match]
    if len(matches) > 1:
        raise GuardError("multiple native features match this run; resolve the ambiguity before retrying")
    args = [sys.executable, str(script), "--json", "--short-name", short_name]
    if matches:
        args += ["--number", matches[0][1].group(1), "--allow-existing-branch"]
    args.append("Feature: " + description)
    proc = subprocess.run(args, cwd=ROOT, capture_output=True, text=True, encoding="utf-8", timeout=60, check=False)
    if proc.returncode:
        raise GuardError(f"native feature creation failed: {proc.stderr.strip()}")
    try:
        result = json.loads(proc.stdout)
    except json.JSONDecodeError as exc:
        raise GuardError("native feature creation did not return valid JSON") from exc
    if not isinstance(result, dict) or not isinstance(result.get("SPEC_FILE"), str):
        raise GuardError("native feature creation returned an invalid result")


def _skip_dir(relative: Path, name: str) -> bool:
    if name in SKIP_DIRS:
        return True
    return relative.parts == (".specify", "workflows") and name == "runs"


def project_fingerprint(spec_path: Path, *, allow_checklists: bool = False) -> str:
    """Hash protected project files, optionally allowing native checklist edits."""
    entries: list[tuple[str, str, str]] = []
    excluded = spec_path.relative_to(ROOT).as_posix()
    feature_relative = spec_path.parent.relative_to(ROOT)
    checklist_relative = feature_relative / "checklists"
    for base, directories, files in os.walk(ROOT, followlinks=False):
        base_path = Path(base)
        relative = base_path.relative_to(ROOT)
        kept = []
        for name in sorted(directories):
            if _skip_dir(relative, name):
                continue
            path = base_path / name
            key = path.relative_to(ROOT).as_posix()
            if path.is_symlink():
                entries.append((key, "link", os.readlink(path)))
            else:
                if not (allow_checklists and relative == feature_relative and name == "checklists"):
                    entries.append((key, "dir", ""))
                kept.append(name)
        directories[:] = kept
        for name in sorted(files):
            path = base_path / name
            key = path.relative_to(ROOT).as_posix()
            if key == excluded or (relative == Path(".") and name == ".git"):
                continue
            if (
                allow_checklists and relative == checklist_relative
                and path.suffix.casefold() == ".md" and not path.is_symlink()
            ):
                continue
            if path.is_symlink():
                entries.append((key, "link", os.readlink(path)))
            else:
                hasher = hashlib.sha256()
                with path.open("rb") as stream:
                    for chunk in iter(lambda: stream.read(1024 * 1024), b""):
                        hasher.update(chunk)
                entries.append((key, "file", hasher.hexdigest()))
    return sha256(json.dumps(entries, ensure_ascii=False, separators=(",", ":")))


def checklist_entries(feature: Path) -> list[tuple[str, str]]:
    directory = feature / "checklists"
    if directory.is_symlink():
        raise GuardError("the active feature's checklists directory cannot be a symlink")
    if not directory.exists():
        return []
    if not directory.is_dir():
        raise GuardError("the active feature's checklists path must be a directory")
    entries = []
    for path in sorted(directory.iterdir(), key=lambda item: item.name):
        if path.suffix.casefold() != ".md":
            continue
        if path.is_symlink() or not path.is_file():
            raise GuardError(f"checklist must be a regular Markdown file: {path.name}")
        entries.append((path.name, sha256(path.read_bytes())))
    return entries


def checklist_fingerprint(feature: Path) -> str:
    return sha256(json.dumps(checklist_entries(feature), ensure_ascii=False, separators=(",", ":")))


def brownfield() -> bool:
    for base, directories, files in os.walk(ROOT, followlinks=False):
        directories[:] = [
            name for name in directories
            if name not in WORKSPACE_EXCLUDE and not (Path(base) / name).is_symlink()
        ]
        for name in files:
            path = Path(name)
            if path.suffix.lower() in SOURCE_EXTENSIONS or name.lower() in BUILD_FILES:
                return True
    return False


def heading_key(title: str) -> str:
    title = re.sub(r"\s+#+\s*$", "", title.strip())
    title = re.sub(r"\s+\*?\(mandatory\)\*?\s*$", "", title, flags=re.IGNORECASE)
    return re.sub(r"\s+", " ", title).strip().casefold()


def sections(text: str) -> dict[str, str]:
    text = normalized(text)
    visible = re.sub(
        r"<!--.*?-->",
        lambda match: "\n" * match.group(0).count("\n"),
        text,
        flags=re.DOTALL,
    )
    if "<!--" in visible or "-->" in visible:
        raise GuardError("specification contains an unterminated or unmatched HTML comment")
    raw_lines = text.splitlines(keepends=True)
    visible_lines = visible.splitlines(keepends=True)
    if len(raw_lines) != len(visible_lines):
        raise GuardError("unable to parse specification comments safely")
    result: dict[str, list[str]] = {"__preamble__": []}
    current = "__preamble__"
    fence_char = ""
    fence_length = 0
    for raw, line in zip(raw_lines, visible_lines):
        fence = re.match(r"^ {0,3}(`{3,}|~{3,})", line)
        if fence:
            token = fence.group(1)
            if not fence_char:
                fence_char, fence_length = token[0], len(token)
            elif token[0] == fence_char and len(token) >= fence_length:
                fence_char, fence_length = "", 0
        if not fence_char:
            heading = re.match(r"^ {0,3}##[ \t]+(.+?)\s*$", line)
            if heading:
                current = heading_key(heading.group(1))
                if not current or current in result:
                    raise GuardError(f"missing or duplicate specification heading: {current}")
                result[current] = []
        result[current].append(raw)
    if fence_char:
        raise GuardError("specification contains an unclosed fenced code block")
    return {key: "".join(value) for key, value in result.items()}


def meaningful(text: str) -> str:
    return re.sub(r"<!--.*?-->", "", text, flags=re.DOTALL).strip()


def spec_snapshot(feature: Path, spec_path: Path) -> dict[str, Any]:
    text = normalized(spec_path.read_text(encoding="utf-8-sig"))
    parsed = sections(text)
    checklists = checklist_entries(feature)
    return {
        "feature": str(feature.relative_to(ROOT)),
        "spec_path": str(spec_path.relative_to(ROOT)),
        "spec_sha": sha256(text),
        "checklist_sha": sha256(json.dumps(checklists, ensure_ascii=False, separators=(",", ":"))),
        "checklist_files": [name for name, _ in checklists],
        "sections": {key: sha256(value) for key, value in parsed.items()},
        "context_sha": sha256(parsed["context and constraints"]) if "context and constraints" in parsed else "",
    }


def assert_workspace(feature: Path, spec_path: Path, *, allow_checklists: bool = False) -> None:
    expected_feature = require_env("AIDLC_FEATURE")
    if str(feature.relative_to(ROOT)) != expected_feature:
        raise GuardError("active feature changed; start a fresh run on the intended feature")
    expected = "AIDLC_PROJECT_SCOPED_SHA" if allow_checklists else "AIDLC_PROJECT_SHA"
    if project_fingerprint(spec_path, allow_checklists=allow_checklists) != require_env(expected):
        raise GuardError(
            "protected project files or directories changed during Inception; "
            "inspect changes to plans, code, configuration, and checklists"
        )


def assert_expected(snapshot: dict[str, Any]) -> None:
    expected = os.environ.get("AIDLC_EXPECT_SPEC_SHA", "")
    if expected and snapshot["spec_sha"] != expected:
        raise GuardError("the specification changed after its review snapshot; start a fresh revision run")


def assert_fresh_verdict() -> None:
    if os.environ.get("AIDLC_VERDICT", ""):
        raise GuardError("a gate verdict was supplied before its candidate was ready for review")


def assert_scope(snapshot: dict[str, Any], allowed: set[str]) -> None:
    previous = env_json("AIDLC_BEFORE_SECTIONS")
    if not isinstance(previous, dict) or not all(isinstance(k, str) and isinstance(v, str) for k, v in previous.items()):
        raise GuardError("invalid previous specification section fingerprints")
    current = snapshot["sections"]
    changed = {key for key in previous.keys() | current.keys() if previous.get(key) != current.get(key)}
    unexpected = sorted(changed - allowed)
    if unexpected:
        raise GuardError(f"authoring changed protected specification sections: {', '.join(unexpected)}")


def assert_checklists_preserved(snapshot: dict[str, Any]) -> None:
    previous = env_json("AIDLC_BEFORE_CHECKLISTS")
    if not isinstance(previous, list) or not all(isinstance(item, str) for item in previous):
        raise GuardError("invalid previous checklist names")
    removed = sorted(set(previous) - set(snapshot["checklist_files"]))
    if removed:
        raise GuardError("requirements authoring deleted existing checklists: " + ", ".join(removed))


def _section(parsed: dict[str, str], name: str) -> str:
    if name not in parsed:
        raise GuardError(f"specification is missing the required section: {name}")
    content = meaningful(parsed[name])
    parts = content.split("\n", 1)
    if len(parts) != 2 or not parts[1].strip():
        raise GuardError(f"specification section is empty: {name}")
    return content


def _recorded_choice(context: str, label: str) -> str:
    plain = context.replace("**", "")
    match = re.search(rf"(?im)^\s*(?:[-*]\s*)?{re.escape(label)}\s*:\s*(.+?)\s*$", plain)
    return match.group(1).strip() if match else ""


def validate_requirements(parsed: dict[str, str]) -> list[str]:
    req = _section(parsed, "requirements")
    success = _section(parsed, "success criteria")
    context = _section(parsed, "context and constraints")
    _section(parsed, "assumptions")
    _section(parsed, "clarifications")
    lower_context = context.casefold()
    missing = sorted(policy for policy in REQUIRED_BASELINES if policy not in lower_context)
    if missing:
        raise GuardError("context must identify the mandatory policy baselines: " + ", ".join(missing))
    for label in ("Cloud Strategy", "Hosting Model"):
        if not _recorded_choice(context, label):
            raise GuardError(f"context must record {label} or a NEEDS CLARIFICATION marker")
    for name, content, marker in (("requirements", req, "FR"), ("success criteria", success, "SC")):
        if not re.search(rf"\b{marker}-\d+\b", content, re.IGNORECASE):
            raise GuardError(f"{name} must contain at least one {marker} identifier")
    for name in REQ_SECTIONS:
        if PLACEHOLDER.search(meaningful(parsed.get(name, ""))):
            raise GuardError(f"{name} still contains a native template placeholder")
    relevant = "\n".join(parsed.get(name, "") for name in REQ_SECTIONS)
    return MARKER.findall(relevant)


def validate_stories(parsed: dict[str, str]) -> list[str]:
    stories = _section(parsed, "user scenarios & testing")
    if PLACEHOLDER.search(stories):
        raise GuardError("user scenarios still contain a native template placeholder")
    if not re.search(r"\b(?:scenario|story|journey)\b", stories, re.IGNORECASE):
        raise GuardError("the native specification needs at least one user scenario")
    if not all(re.search(rf"\b{word}\b", stories, re.IGNORECASE) for word in ("given", "when", "then")):
        raise GuardError("user scenarios need Given/When/Then acceptance criteria")
    relevant = stories
    if "actors" in parsed:
        relevant += "\n" + _section(parsed, "actors")
    return MARKER.findall(relevant)


def safe_display(value: object, field: str, limit: int = 450, *, kind: str = "story brief") -> str:
    if not isinstance(value, str) or not value.strip() or len(value) > limit:
        raise GuardError(f"{kind} {field} must be a nonempty string of at most {limit} characters")
    if any(unicodedata.category(char).startswith("C") and char not in "\r\n\t" for char in value):
        raise GuardError(f"{kind} {field} contains a control character")
    return " ".join(value.split())


def captured_brief(kind: str, marker: str) -> dict[str, Any]:
    for name in ("AIDLC_STDOUT_TRUNCATED", "AIDLC_STDERR_TRUNCATED", "AIDLC_TIMED_OUT", "AIDLC_INTERRUPTED"):
        if env_json(name) is not False:
            raise GuardError(f"{kind} capture is incomplete: {name}")
    exit_code = env_json("AIDLC_EXIT_CODE")
    if type(exit_code) is not int or exit_code != 0:
        raise GuardError(f"{kind} did not complete successfully")
    output = os.environ.get("AIDLC_CAPTURE", "")
    begin, end = f"{marker}_BEGIN", f"{marker}_END"
    if output.count(begin) != 1 or output.count(end) != 1 or output.index(begin) >= output.index(end):
        raise GuardError(f"{kind} must contain exactly one complete marked JSON brief")
    raw = output.split(begin, 1)[1].split(end, 1)[0].strip()
    try:
        brief = json.loads(raw, parse_constant=lambda value: (_ for _ in ()).throw(ValueError(value)))
    except (json.JSONDecodeError, ValueError) as exc:
        raise GuardError(f"{kind} brief is not valid JSON") from exc
    if not isinstance(brief, dict):
        raise GuardError(f"{kind} brief must be an object")
    return brief


def brief_questions(brief: dict[str, Any], kind: str) -> list[str]:
    questions = brief["questions"]
    if not isinstance(questions, list) or len(questions) > 5:
        raise GuardError(f"{kind} questions must be an array of at most five questions")
    return [safe_display(question, "question", 250, kind=kind) for question in questions]


def parse_brief() -> dict[str, Any]:
    brief = captured_brief("story assessment", "AIDLC_STORY_BRIEF")
    if set(brief) != {"include", "reason", "approach", "questions"}:
        raise GuardError("story assessment has an invalid shape")
    if not isinstance(brief["include"], bool):
        raise GuardError("story assessment include must be a boolean")
    reason = safe_display(brief["reason"], "reason")
    approach = safe_display(brief["approach"], "approach")
    questions = brief_questions(brief, "story brief")
    return {
        "include": brief["include"],
        "summary": f"Reason: {reason} Approach: {approach}",
        "has_questions": bool(questions),
        "questions_summary": " ".join(questions),
    }


def parse_route() -> dict[str, Any]:
    brief = captured_brief("route assessment", "AIDLC_ROUTE_BRIEF")
    if set(brief) != {"plan_depth", "reason", "continuation", "questions"}:
        raise GuardError("route assessment has an invalid shape")
    depth = brief["plan_depth"]
    if not isinstance(depth, str) or depth not in {"minimal", "standard", "comprehensive"}:
        raise GuardError("route assessment has an invalid Plan depth")
    reason = safe_display(brief["reason"], "reason", kind="route brief")
    continuation = safe_display(brief["continuation"], "continuation", kind="route brief")
    questions = brief_questions(brief, "route brief")
    return {
        "summary": f"Plan depth: {depth}. Reason: {reason} Continuation: {continuation}",
        "has_questions": bool(questions),
        "questions_summary": " ".join(questions),
    }


def setup() -> dict[str, Any]:
    for number in range(1, 6):
        if os.environ.get(f"AIDLC_G0{number}", ""):
            raise GuardError("start a new run with every gate verdict empty")
    check_index()
    mode = require_env("AIDLC_MODE")
    if mode == "new":
        create_feature(require_env("AIDLC_NAME"), require_env("AIDLC_DESCRIPTION"), require_env("AIDLC_RUN_ID"))
    elif mode != "existing":
        raise GuardError("feature mode must be new or existing")
    feature, spec_path = active_feature()
    snapshot = spec_snapshot(feature, spec_path)
    snapshot.update({
        "project_sha": project_fingerprint(spec_path),
        "project_scoped_sha": project_fingerprint(spec_path, allow_checklists=True),
        "brownfield": brownfield(),
        "run_id": require_env("AIDLC_RUN_ID"),
    })
    return snapshot


def action() -> dict[str, Any]:
    name = require_env("AIDLC_ACTION")
    if name == "setup":
        return setup()
    feature, spec_path = active_feature()
    assert_workspace(feature, spec_path, allow_checklists=name == "requirements")
    snapshot = spec_snapshot(feature, spec_path)
    assert_expected(snapshot)
    parsed = sections(spec_path.read_text(encoding="utf-8-sig"))
    if name == "snapshot":
        if os.environ.get("AIDLC_REQUIRE_FRESH_VERDICT") == "true":
            assert_fresh_verdict()
    elif name == "context":
        assert_fresh_verdict()
        assert_scope(snapshot, {"context and constraints"})
        if len(_section(parsed, "context and constraints")) < 40:
            raise GuardError("existing-system context is empty or incomplete")
    elif name == "requirements":
        assert_fresh_verdict()
        allowed = set(REQ_SECTIONS)
        if env_json("AIDLC_BROWNFIELD") is True:
            allowed.remove("context and constraints")
            if snapshot["context_sha"] != require_env("AIDLC_APPROVED_CONTEXT_SHA"):
                raise GuardError("approved existing-system context changed")
        assert_scope(snapshot, allowed)
        assert_checklists_preserved(snapshot)
        questions = validate_requirements(parsed)
        snapshot["has_questions"] = bool(questions)
        snapshot["project_sha"] = project_fingerprint(spec_path)
    elif name == "brief":
        assert_fresh_verdict()
        snapshot.update(parse_brief())
    elif name == "route":
        assert_fresh_verdict()
        snapshot.update(parse_route())
    elif name == "stories":
        assert_fresh_verdict()
        assert_scope(snapshot, STORY_SECTIONS)
        questions = validate_stories(parsed)
        snapshot["has_questions"] = bool(questions)
    elif name == "handoff":
        questions = validate_requirements(parsed) + validate_stories(parsed)
        if questions:
            raise GuardError("unresolved clarification markers prevent handoff")
        snapshot["run_id"] = require_env("AIDLC_RUN_ID")
    else:
        raise GuardError(f"unknown workflow guard action: {name}")
    return snapshot


def verify_handoff(
    run_id: str, feature_arg: str, expected_digest: str, expected_checklist_digest: str,
) -> dict[str, str]:
    if not re.fullmatch(r"[A-Za-z0-9_-]+", run_id):
        raise GuardError("invalid originating run ID")
    if not re.fullmatch(r"[0-9a-f]{64}", expected_digest):
        raise GuardError("expected digest must be the reviewed lowercase SHA-256")
    if not re.fullmatch(r"[0-9a-f]{64}", expected_checklist_digest):
        raise GuardError("expected checklist digest must be the reviewed lowercase SHA-256")
    feature, spec_path = active_feature()
    if str(feature.relative_to(ROOT)) != feature_arg:
        raise GuardError("active feature does not match the reviewed handoff")
    result = subprocess.run(
        ["specify", "workflow", "status", run_id, "--json"],
        cwd=ROOT, capture_output=True, text=True, encoding="utf-8", timeout=30, check=False,
    )
    if result.returncode:
        raise GuardError(f"cannot verify originating run: {result.stderr.strip()}")
    try:
        status = json.loads(result.stdout)
    except json.JSONDecodeError as exc:
        raise GuardError("native workflow status is not valid JSON") from exc
    if (
        not isinstance(status, dict)
        or status.get("run_id") != run_id
        or status.get("workflow_id") != "aidlc-inception"
        or status.get("status") != "completed"
        or status.get("steps", {}).get("handoff") != "completed"
    ):
        raise GuardError("the originating Inception run is not complete")
    current = sha256(normalized(spec_path.read_text(encoding="utf-8-sig")))
    if current != expected_digest:
        raise GuardError("the specification no longer matches the reviewed handoff digest")
    current_checklists = checklist_fingerprint(feature)
    if current_checklists != expected_checklist_digest:
        raise GuardError("the checklists no longer match the reviewed handoff digest")
    return {
        "run_id": run_id, "feature": feature_arg, "spec_sha": current,
        "checklist_sha": current_checklists,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", nargs="?", choices=["verify-handoff"])
    parser.add_argument("--run-id")
    parser.add_argument("--feature")
    parser.add_argument("--digest")
    parser.add_argument("--checklist-digest")
    args = parser.parse_args()
    try:
        if args.command == "verify-handoff":
            if not args.run_id or not args.feature or not args.digest or not args.checklist_digest:
                raise GuardError("verify-handoff requires --run-id, --feature, --digest, and --checklist-digest")
            result = verify_handoff(args.run_id, args.feature, args.digest, args.checklist_digest)
        else:
            result = action()
        print(json.dumps(result, ensure_ascii=True, separators=(",", ":")))
        return 0
    except (GuardError, PolicyError, OSError, UnicodeError, subprocess.TimeoutExpired) as exc:
        print(f"AIDLC guard: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
