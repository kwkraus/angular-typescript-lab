"""Generate and validate the extension's policy lookup."""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1] / "guidance" / "standards"
INDEX = ROOT / "policy-index.yml"
ID_PATTERN = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
PHASES = {"inception", "plan"}
ACTIVATIONS = {"mandatory", "source"}
METADATA_KEYS = {"id", "activation", "triggers", "phases", "dependencies", "opt_in"}
MARKDOWN_LINK = re.compile(r"(?<!!)\[[^\]]+\]\(([^)\s]+\.md)(?:#[^)]*)?\)")
REQUIRED_BASELINES = {
    "resiliency-baseline", "observability-baseline", "security-baseline",
    "multi-tenancy-isolation", "platform-cluster",
}


class PolicyError(ValueError):
    pass


def digest(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def safe_path(root: Path, value: str) -> Path:
    if not isinstance(value, str) or not value:
        raise PolicyError("policy paths must be nonempty strings")
    candidate = root.joinpath(*value.split("/"))
    if candidate.is_symlink() or not candidate.resolve().is_relative_to(root.resolve()):
        raise PolicyError(f"policy path escapes the library: {value}")
    if not candidate.is_file():
        raise PolicyError(f"missing policy file: {value}")
    return candidate


def read_policy(path: Path) -> tuple[dict, str] | None:
    text = path.read_text(encoding="utf-8-sig")
    if not text.startswith("---\n"):
        return None
    header, separator, body = text[4:].partition("\n---\n")
    if not separator:
        raise PolicyError(f"unterminated policy metadata: {path}")
    try:
        data = json.loads(header)
    except json.JSONDecodeError as exc:
        raise PolicyError(f"invalid policy metadata in {path}: {exc}") from exc
    if not isinstance(data, dict) or set(data) != {"aidlc_policy"}:
        raise PolicyError(f"invalid policy metadata wrapper: {path}")
    metadata = data["aidlc_policy"]
    if not isinstance(metadata, dict) or set(metadata) != METADATA_KEYS:
        raise PolicyError(f"invalid policy metadata fields: {path}")
    return metadata, body


def _strings(value: object, field: str, policy_id: str, *, nonempty: bool) -> list[str]:
    if not isinstance(value, list) or not all(isinstance(item, str) and item for item in value):
        raise PolicyError(f"{policy_id}: {field} must be a list of nonempty strings")
    if nonempty and not value:
        raise PolicyError(f"{policy_id}: {field} must not be empty")
    if len(set(value)) != len(value):
        raise PolicyError(f"{policy_id}: duplicate {field}")
    return value


def build_index(root: Path = ROOT) -> dict:
    policies: dict[str, dict] = {}
    used_opt_ins: set[str] = set()
    rule_paths: set[str] = set()
    for path in sorted(root.rglob("*.md")):
        if path.is_symlink():
            raise PolicyError(f"symlinked policy file is not supported: {path}")
        parsed = read_policy(path)
        if parsed is None:
            continue
        metadata, body = parsed
        policy_id = metadata["id"]
        if not isinstance(policy_id, str) or not ID_PATTERN.fullmatch(policy_id):
            raise PolicyError(f"invalid policy ID in {path}")
        if policy_id in policies:
            raise PolicyError(f"duplicate policy ID: {policy_id}")
        activation = metadata["activation"]
        if activation not in ACTIVATIONS:
            raise PolicyError(f"{policy_id}: invalid activation")
        triggers = _strings(metadata["triggers"], "triggers", policy_id, nonempty=True)
        phases = _strings(metadata["phases"], "phases", policy_id, nonempty=True)
        if not set(phases) <= PHASES:
            raise PolicyError(f"{policy_id}: invalid phase")
        dependencies = _strings(metadata["dependencies"], "dependencies", policy_id, nonempty=False)
        opt_in = metadata["opt_in"]
        if opt_in is not None:
            opt_path = safe_path(root, opt_in)
            if not opt_in.endswith(".opt-in.md"):
                raise PolicyError(f"{policy_id}: companion is not an opt-in file")
            if opt_in in used_opt_ins:
                raise PolicyError(f"{policy_id}: duplicate opt-in mapping: {opt_in}")
            used_opt_ins.add(opt_in)
            opt_digest = digest(opt_path.read_text(encoding="utf-8-sig"))
        else:
            if activation != "mandatory":
                raise PolicyError(f"{policy_id}: a source-governed policy needs an opt-in")
            opt_digest = None
        rule = path.relative_to(root).as_posix()
        rule_paths.add(rule)
        policies[policy_id] = {
            "id": policy_id,
            "activation": activation,
            "triggers": triggers,
            "phases": phases,
            "dependencies": dependencies,
            "rule": rule,
            "rule_sha256": digest(body),
            "opt_in": opt_in,
            "opt_in_sha256": opt_digest,
        }

    opt_ins = {path.relative_to(root).as_posix() for path in root.rglob("*.opt-in.md")}
    if opt_ins != used_opt_ins:
        missing = sorted(opt_ins - used_opt_ins)
        extra = sorted(used_opt_ins - opt_ins)
        raise PolicyError(f"unmapped or unexpected opt-ins: missing={missing}, extra={extra}")
    if not policies:
        raise PolicyError("policy library has no metadata")

    support_files = []
    for path in sorted(root.rglob("*.md")):
        relative = path.relative_to(root).as_posix()
        text = path.read_text(encoding="utf-8-sig")
        for target in MARKDOWN_LINK.findall(text):
            if "://" in target:
                continue
            linked = (path.parent / target).resolve()
            if not linked.is_relative_to(root.resolve()) or not linked.is_file():
                raise PolicyError(f"unresolved local policy link in {relative}: {target}")
        if relative not in rule_paths and relative not in used_opt_ins:
            support_files.append({"path": relative, "sha256": digest(text)})

    visiting: set[str] = set()
    visited: set[str] = set()

    def visit(policy_id: str) -> None:
        if policy_id in visiting:
            raise PolicyError(f"cyclic policy dependency: {policy_id}")
        if policy_id in visited:
            return
        if policy_id not in policies:
            raise PolicyError(f"unresolved policy dependency: {policy_id}")
        visiting.add(policy_id)
        for dependency in policies[policy_id]["dependencies"]:
            visit(dependency)
        visiting.remove(policy_id)
        visited.add(policy_id)

    for policy_id in policies:
        visit(policy_id)
    return {
        "schema_version": 1,
        "policies": [policies[key] for key in sorted(policies)],
        "support_files": support_files,
    }


def index_text(root: Path = ROOT) -> str:
    # JSON is a YAML 1.2 document and avoids a runtime YAML dependency.
    return json.dumps(build_index(root), ensure_ascii=False, indent=2, sort_keys=True) + "\n"


def check_index(root: Path = ROOT, *, require_baselines: bool = True) -> dict:
    expected = index_text(root)
    index = root / "policy-index.yml"
    if not index.is_file() or index.read_text(encoding="utf-8") != expected:
        raise PolicyError("policy index is missing or stale; regenerate it before continuing")
    result = json.loads(expected)
    if require_baselines:
        mandatory = {
            policy["id"] for policy in result["policies"]
            if policy["activation"] == "mandatory"
        }
        missing = sorted(REQUIRED_BASELINES - mandatory)
        if missing:
            raise PolicyError("missing mandatory platform baselines: " + ", ".join(missing))
    return result


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="fail if the generated index is stale")
    args = parser.parse_args()
    try:
        if args.check:
            index = check_index()
        else:
            content = index_text()
            INDEX.write_text(content, encoding="utf-8", newline="\n")
            index = json.loads(content)
        print(json.dumps({"valid": True, "policies": len(index["policies"])}))
        return 0
    except (OSError, UnicodeError, PolicyError) as exc:
        print(f"Policy index error: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
