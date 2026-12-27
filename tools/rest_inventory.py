#!/usr/bin/env python3
"""Deterministic, local-only checker and updater for the pinned REST v10 inventory."""

import argparse
import collections
import hashlib
import json
import math
import re
import sys
from pathlib import Path


METHODS = frozenset({"get", "put", "post", "delete", "options", "head", "patch", "trace"})
PATH_METADATA = frozenset({"summary", "description", "servers", "parameters"})
SCOPE = "standard_openapi_rest_operations_only"
ROOT_FIELDS = {
    "api_version", "spec_commit", "spec_sha256", "scope", "docs_commit",
    "schema_definitions", "operation_count", "operations",
}
ROW_FIELDS = {"method", "path", "operation_id", "state", "live_tested"}
# New coverage states must be introduced deliberately with matching tests.
STATES = frozenset({"not_implemented", "route_constructed", "mock_candidate", "schema_verified", "live_verified"})


class InventoryError(ValueError):
    """Malformed source, incorrect pin, or inconsistent coverage metadata."""


def require(condition, message):
    if not condition:
        raise InventoryError(message)


def object_without_duplicate_keys(pairs):
    result = {}
    for key, value in pairs:
        require(key not in result, f"duplicate JSON key {key!r}")
        result[key] = value
    return result


def invalid_constant(value):
    raise InventoryError(f"non-JSON constant {value}")


def finite_float(value):
    number = float(value)
    require(math.isfinite(number), f"nonfinite JSON number {value}")
    return number


def read_json(path):
    raw = Path(path).read_bytes()
    try:
        value = json.loads(raw.decode("utf-8"), object_pairs_hook=object_without_duplicate_keys,
                           parse_constant=invalid_constant, parse_float=finite_float)
    except (UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise InventoryError(f"invalid UTF-8/JSON in {path}: {exc}") from exc
    require(isinstance(value, dict), f"{path}: expected a JSON object")
    return value, hashlib.sha256(raw).hexdigest()


def validate_pin(value, size, label):
    require(isinstance(value, str) and re.fullmatch(rf"[0-9a-f]{{{size}}}", value),
            f"{label}: expected {size} lowercase hexadecimal characters")


def index_spec(spec):
    require(isinstance(spec.get("openapi"), str) and spec["openapi"].startswith("3.1."),
            "expected OpenAPI 3.1")
    require(isinstance(spec.get("info"), dict) and spec["info"].get("version") == "10",
            "expected API version 10")
    paths = spec.get("paths")
    components = spec.get("components")
    require(isinstance(paths, dict) and paths, "missing or empty paths")
    require(isinstance(components, dict) and isinstance(components.get("schemas"), dict),
            "missing components.schemas")
    operations, ids = {}, set()
    for path, item in paths.items():
        require(isinstance(path, str) and path.startswith("/") and "?" not in path and "#" not in path,
                f"invalid REST path {path!r}")
        require(isinstance(item, dict), f"{path}: invalid path item")
        # No unresolved references or unknown path-item fields: fail closed.
        for method, operation in item.items():
            if method in PATH_METADATA or method.startswith("x-"):
                continue
            require(method in METHODS, f"{path}: unsupported path-item field {method!r}")
            require(isinstance(operation, dict), f"{method} {path}: non-object operation")
            operation_id = operation.get("operationId")
            require(isinstance(operation_id, str) and bool(operation_id) and operation_id.strip() == operation_id,
                    f"{method} {path}: absent or invalid operationId")
            require(operation_id not in ids, f"duplicate operationId {operation_id!r}")
            ids.add(operation_id)
            operations[(method.upper(), path)] = operation_id
        require(any(method in METHODS for method in item), f"{path}: no HTTP operations")
    require(bool(operations), "no REST operations")
    return operations, components["schemas"], len(paths)


def row_key(row):
    return row["method"], row["path"]


def canonical_manifest(spec, spec_hash, spec_commit, docs_commit, prior_rows=None):
    validate_pin(spec_hash, 64, "spec SHA256")
    validate_pin(spec_commit, 40, "spec commit")
    validate_pin(docs_commit, 40, "docs commit")
    operations, schemas, _ = index_spec(spec)
    prior_rows = prior_rows or {}
    rows = []
    for (method, path), op_id in sorted(operations.items()):
        prior = prior_rows.get((method, path))
        if prior and prior["operation_id"] == op_id:
            state, live_tested = prior["state"], prior["live_tested"]
        else:
            state, live_tested = "not_implemented", False
        rows.append({"method": method, "path": path, "operation_id": op_id,
                     "state": state, "live_tested": live_tested})
    return {"api_version": "10", "spec_commit": spec_commit, "spec_sha256": spec_hash,
            "scope": SCOPE, "docs_commit": docs_commit,
            "schema_definitions": len(schemas), "operation_count": len(rows),
            "operations": rows}


def verify_manifest(spec, spec_hash, manifest):
    require(set(manifest) == ROOT_FIELDS, "manifest fields differ from the supported format")
    require(manifest["api_version"] == "10" and manifest["scope"] == SCOPE,
            "manifest version or scope mismatch")
    validate_pin(manifest["spec_sha256"], 64, "manifest spec SHA256")
    validate_pin(manifest["spec_commit"], 40, "manifest spec commit")
    validate_pin(manifest["docs_commit"], 40, "manifest docs commit")
    require(spec_hash == manifest["spec_sha256"], "spec bytes do not match manifest SHA256")
    expected, schemas, path_count = index_spec(spec)
    require(type(manifest["schema_definitions"]) is int and manifest["schema_definitions"] == len(schemas),
            f"schema count mismatch: upstream={len(schemas)}")
    rows = manifest["operations"]
    require(isinstance(rows, list), "operations must be an array")
    require(type(manifest["operation_count"]) is int and manifest["operation_count"] == len(expected) == len(rows),
            f"operation count mismatch: upstream={len(expected)}")
    actual, ids = {}, set()
    for row in rows:
        require(isinstance(row, dict) and set(row) == ROW_FIELDS, "invalid manifest row fields")
        method, path, op_id = row["method"], row["path"], row["operation_id"]
        require(isinstance(method, str) and isinstance(path, str) and isinstance(op_id, str),
                "method/path/operation_id must be strings")
        key = (method, path)
        require(key not in actual, f"duplicate REST method/path {method} {path}")
        require(op_id not in ids, f"duplicate manifest operation ID {op_id}")
        require(isinstance(row["state"], str) and row["state"] in STATES,
                f"{method} {path}: unsupported coverage state")
        require(type(row["live_tested"]) is bool, f"{method} {path}: live_tested must be boolean")
        require(row["live_tested"] == (row["state"] == "live_verified"),
                f"{method} {path}: coverage state and live_tested disagree")
        actual[key] = row
        ids.add(op_id)
    missing = sorted(set(expected) - set(actual))
    extra = sorted(set(actual) - set(expected))
    require(not missing and not extra, f"REST operation drifts: missing={missing}, extra={extra}")
    for key, op_id in expected.items():
        require(actual[key]["operation_id"] == op_id,
                f"{key[0]} {key[1]}: operation ID drift, expected {op_id!r}")
    require(list(actual) == sorted(actual), "manifest operations are not in canonical method/path order")
    rebuilt = canonical_manifest(spec, spec_hash, manifest["spec_commit"], manifest["docs_commit"], actual)
    require(rebuilt == manifest, "manifest does not match canonical generation")
    return {"api_version": "10", "paths": path_count, "schemas": len(schemas),
            "operations": len(expected), "unique_operation_ids": len(ids),
            "methods": dict(sorted(collections.Counter(method for method, _ in expected).items())),
            "states": dict(sorted(collections.Counter(row["state"] for row in rows).items())),
            "live_tested": sum(row["live_tested"] for row in rows)}


def describe_drift(old_spec, new_spec):
    old_ops, old_schemas, old_paths = index_spec(old_spec)
    new_ops, new_schemas, new_paths = index_spec(new_spec)

    def changes(old, new):
        return {"old_count": len(old), "new_count": len(new),
                "added": sorted(set(new) - set(old)), "removed": sorted(set(old) - set(new)),
                "changed": sorted(k for k in set(old) & set(new) if old[k] != new[k])}

    by_route = changes(old_ops, new_ops)
    # Detect a new contract under an unchanged operation ID, including inherited
    # path-level parameters. A schema-only difference is tracked separately.
    by_route["contract_changed"] = sorted(
        (method, path) for method, path in set(old_ops) & set(new_ops)
        if old_spec["paths"][path][method.lower()] != new_spec["paths"][path][method.lower()]
        or {k: v for k, v in old_spec["paths"][path].items() if k not in METHODS}
        != {k: v for k, v in new_spec["paths"][path].items() if k not in METHODS}
    )
    return {"paths": {"old_count": old_paths, "new_count": new_paths},
            "operations": by_route, "schemas": changes(old_schemas, new_schemas),
            "semantic_spec_changed": old_spec != new_spec}


def emit_json(value):
    return json.dumps(value, indent=2, ensure_ascii=False) + "\n"


def write_new_file(path, content):
    # A refresh never silently edits a tracked baseline or overwrites an artifact.
    with Path(path).open("x", encoding="utf-8", newline="\n") as out:
        out.write(emit_json(content))


def run(args):
    manifest, _ = read_json(args.manifest)
    if args.command == "check":
        spec, spec_hash = read_json(args.spec)
        summary = verify_manifest(spec, spec_hash, manifest)
        if args.rebuild:
            prior = {row_key(row): row for row in manifest["operations"]}
            rebuilt = canonical_manifest(spec, spec_hash, manifest["spec_commit"], manifest["docs_commit"], prior)
            write_new_file(args.rebuild, rebuilt)
        return summary

    old_spec, old_hash = read_json(args.old_spec)
    verify_manifest(old_spec, old_hash, manifest)
    new_spec, new_hash = read_json(args.new_spec)
    validate_pin(args.new_spec_sha256, 64, "new spec SHA256")
    require(args.new_spec_sha256 == new_hash, "new spec bytes do not match supplied SHA256")
    require(args.new_spec_commit != manifest["spec_commit"] or new_hash == old_hash,
            "same pinned commit cannot have different spec bytes")
    drift = describe_drift(old_spec, new_spec)
    # Conservatively requalify coverage for every structural change, or when
    # official documentation changes; shared refs can affect unchanged routes.
    invalidate = drift["semantic_spec_changed"] or manifest["docs_commit"] != args.new_docs_commit
    prior = {} if invalidate else {row_key(row): row for row in manifest["operations"]}
    candidate = canonical_manifest(new_spec, new_hash, args.new_spec_commit, args.new_docs_commit, prior)
    summary = verify_manifest(new_spec, new_hash, candidate)
    write_new_file(args.output, candidate)
    return {"drift": drift, "coverage_requalification_required": invalidate,
            "previously_nonempty_states_reset": sum(row["state"] != "not_implemented"
                                                     for row in manifest["operations"]) if invalidate else 0,
            "candidate_summary": summary}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    command = parser.add_subparsers(dest="command", required=True)
    check = command.add_parser("check", help="verify the pinned spec and manifest")
    check.add_argument("--spec", type=Path, required=True)
    check.add_argument("--manifest", type=Path, required=True)
    check.add_argument("--rebuild", type=Path, help="write a verified canonical copy to a new file")
    refresh = command.add_parser("refresh", help="generate an upstream-change candidate, never overwrite")
    refresh.add_argument("--old-spec", type=Path, required=True)
    refresh.add_argument("--new-spec", type=Path, required=True)
    refresh.add_argument("--manifest", type=Path, required=True)
    refresh.add_argument("--new-spec-commit", required=True)
    refresh.add_argument("--new-spec-sha256", required=True)
    refresh.add_argument("--new-docs-commit", required=True)
    refresh.add_argument("--output", type=Path, required=True)
    try:
        print(emit_json(run(parser.parse_args(argv))), end="")
    except (OSError, InventoryError) as exc:
        print(f"REST inventory: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
