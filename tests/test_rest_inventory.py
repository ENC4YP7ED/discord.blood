"""Small independent fixtures; no network, credentials, or live Discord activity."""

import copy
import hashlib
import importlib.util
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


SCRIPT = Path(__file__).resolve().parents[1] / "tools" / "rest_inventory.py"
spec = importlib.util.spec_from_file_location("rest_inventory", SCRIPT)
inventory = importlib.util.module_from_spec(spec)
spec.loader.exec_module(inventory)

COMMIT = "1" * 40
DOCS = "2" * 40
NEW_COMMIT = "3" * 40


def fixture():
    # Deliberately noncanonical input order and path-level fields.
    return {
        "openapi": "3.1.0", "info": {"version": "10"},
        "paths": {
            "/z/{id}": {"parameters": [{"name": "id", "in": "path"}],
                        "get": {"operationId": "get_z", "responses": {}}},
            "/a": {"post": {"operationId": "create_a", "responses": {}},
                   "get": {"operationId": "list_a", "responses": {}},
                   "x-note": "ignored path extension"},
        },
        "components": {"schemas": {"A": {"type": "string"}, "Z": {"type": "integer"}}},
    }


def raw(value):
    return json.dumps(value, separators=(",", ":"), ensure_ascii=False).encode("utf-8")


def hashed(value):
    return hashlib.sha256(raw(value)).hexdigest()


class FixtureTests(unittest.TestCase):
    def setUp(self):
        self.source = fixture()
        self.pin = hashed(self.source)
        self.manifest = inventory.canonical_manifest(self.source, self.pin, COMMIT, DOCS,
                                                     {("GET", "/a"): {
                                                         "operation_id": "list_a",
                                                         "state": "mock_candidate",
                                                         "live_tested": False,
                                                     }})

    def verify(self, manifest=None, source=None, pin=None):
        return inventory.verify_manifest(self.source if source is None else source,
                                         self.pin if pin is None else pin,
                                         self.manifest if manifest is None else manifest)

    def rejects(self, modifier, expected, source=False):
        target = copy.deepcopy(self.source if source else self.manifest)
        modifier(target)
        with self.assertRaisesRegex(inventory.InventoryError, expected):
            if source:
                self.verify(source=target)
            else:
                self.verify(manifest=target)

    def test_exact_inventory_counts_order_and_state(self):
        m = self.manifest
        self.assertEqual([(r["method"], r["path"], r["operation_id"]) for r in m["operations"]],
                         [("GET", "/a", "list_a"), ("GET", "/z/{id}", "get_z"),
                          ("POST", "/a", "create_a")])
        self.assertEqual(self.verify(), {"api_version": "10", "paths": 2, "schemas": 2,
                                        "operations": 3, "unique_operation_ids": 3,
                                        "methods": {"GET": 2, "POST": 1},
                                        "states": {"mock_candidate": 1, "not_implemented": 2},
                                        "live_tested": 0})

    def test_route_constructed_is_not_live(self):
        row = self.manifest["operations"][1]
        row["state"] = "route_constructed"
        self.assertEqual(self.verify()["states"]["route_constructed"], 1)
        self.assertFalse(row["live_tested"])
        row["live_tested"] = True
        with self.assertRaisesRegex(inventory.InventoryError, "disagree"):
            self.verify()

    def test_hash_mismatch(self):
        with self.assertRaisesRegex(inventory.InventoryError, "SHA256"):
            self.verify(pin="f" * 64)

    def test_manifest_count_mismatches(self):
        self.rejects(lambda m: m.update(schema_definitions=3), "schema count")
        self.rejects(lambda m: m.update(operation_count=4), "operation count")
        self.rejects(lambda m: m.update(operation_count=True), "operation count")

    def test_schema_or_operation_duplicate_ids(self):
        self.rejects(lambda s: s["paths"]["/a"]["post"].update(operationId="get_z"),
                     "duplicate operationId", source=True)
        self.rejects(lambda m: m["operations"][1].update(operation_id="list_a"),
                     "duplicate manifest operation ID")
        self.rejects(lambda m: m["operations"].__setitem__(1, copy.deepcopy(m["operations"][0])),
                     "duplicate REST method/path")

    def test_method_path_denominator_drift(self):
        self.rejects(lambda m: m["operations"][1].update(path="/not-in-spec"),
                     "REST operation drifts")
        self.rejects(lambda m: m["operations"][1].update(method="get"), "REST operation drifts")

    def test_operation_id_drift(self):
        self.rejects(lambda m: m["operations"][1].update(operation_id="new_id"), "operation ID drift")

    def test_bad_shape_or_state(self):
        self.rejects(lambda m: m["operations"][0].update(state="complete"), "unsupported coverage state")
        self.rejects(lambda m: m["operations"][0].update(live_tested=1), "must be boolean")
        self.rejects(lambda m: m["operations"][0].update(live_tested=True), "disagree")
        self.rejects(lambda m: m["operations"][0].update(state="live_verified"), "disagree")
        self.rejects(lambda m: m["operations"][0].update(extra="ignored?"), "row fields")
        self.rejects(lambda m: m.update(unknown="ignored?"), "manifest fields")
        self.rejects(lambda m: m["operations"].reverse(), "canonical")

    def test_live_verified_state_is_distinct(self):
        m = copy.deepcopy(self.manifest)
        m["operations"][0].update(state="live_verified", live_tested=True)
        self.assertEqual(self.verify(m)["live_tested"], 1)
        self.assertEqual(self.verify(m)["states"], {"live_verified": 1, "not_implemented": 2})

    def test_unrecognized_path_structure_fails_closed(self):
        self.rejects(lambda s: s["paths"]["/a"].update({"$ref": "#/other"}), "unsupported path-item", source=True)
        self.rejects(lambda s: s["paths"]["/a"].update({"future_method": {}}), "unsupported path-item", source=True)
        self.rejects(lambda s: s["paths"]["/a"]["get"].pop("operationId"), "operationId", source=True)
        self.rejects(lambda s: s["paths"].update({"/no-method": {"parameters": []}}), "no HTTP operations", source=True)

    def test_api_version_and_schema_structure(self):
        self.rejects(lambda s: s["info"].update(version="11"), "version 10", source=True)
        self.rejects(lambda s: s.update(openapi="3.0.3"), "OpenAPI 3.1", source=True)
        self.rejects(lambda s: s["components"].pop("schemas"), "components.schemas", source=True)

    def test_drift_report_distinguishes_contract_schema_and_id(self):
        changed = copy.deepcopy(self.source)
        changed["components"]["schemas"]["A"]["type"] = "object"
        changed["components"]["schemas"]["New"] = {}
        del changed["components"]["schemas"]["Z"]
        changed["paths"]["/a"]["get"]["operationId"] = "list_a_v2"
        changed["paths"]["/a"]["post"]["responses"]["201"] = {"description": "created"}
        changed["paths"]["/b"] = {"get": {"operationId": "get_b"}}
        del changed["paths"]["/z/{id}"]
        result = inventory.describe_drift(self.source, changed)
        self.assertEqual(result["operations"]["added"], [("GET", "/b")])
        self.assertEqual(result["operations"]["removed"], [("GET", "/z/{id}")])
        self.assertEqual(result["operations"]["changed"], [("GET", "/a")])
        self.assertEqual(result["operations"]["contract_changed"], [("GET", "/a"), ("POST", "/a")])
        self.assertEqual(result["schemas"]["added"], ["New"])
        self.assertEqual(result["schemas"]["removed"], ["Z"])
        self.assertEqual(result["schemas"]["changed"], ["A"])
        self.assertTrue(result["semantic_spec_changed"])

    def test_inherited_path_parameters_reported(self):
        changed = copy.deepcopy(self.source)
        changed["paths"]["/z/{id}"]["parameters"][0]["required"] = True
        report = inventory.describe_drift(self.source, changed)
        self.assertEqual(report["operations"]["changed"], [])
        self.assertEqual(report["operations"]["contract_changed"], [("GET", "/z/{id}")])

    def test_strict_json(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "malformed.json"
            for bad, regex in [(b'{"duplicate":1,"duplicate":2}', "duplicate JSON key"),
                               (b'{"a":NaN}', "non-JSON constant"),
                               (b'{"a":1e309}', "nonfinite JSON"),
                               (b'{"a":"\xff"}', "UTF-8"),
                               (b'[1,2]', "expected a JSON object"),
                               (b'{"a":}', "JSON")]:
                with self.subTest(bad=bad):
                    p.write_bytes(bad)
                    with self.assertRaisesRegex(inventory.InventoryError, regex):
                        inventory.read_json(p)

    def test_manifest_pin_format(self):
        self.rejects(lambda m: m.update(spec_commit="main"), "spec commit")
        self.rejects(lambda m: m.update(docs_commit="A" * 40), "docs commit")


class CliTests(unittest.TestCase):
    def setUp(self):
        FixtureTests.setUp(self)
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.path = Path(self.temp.name)
        self.old = self.path / "old.json"
        self.new = self.path / "new.json"
        self.baseline = self.path / "manifest.json"
        self.output = self.path / "output.json"
        self.old.write_bytes(raw(self.source))
        self.baseline.write_text(inventory.emit_json(self.manifest))

    def call(self, *args):
        return subprocess.run([sys.executable, str(SCRIPT), *map(str, args)],
                              capture_output=True, timeout=5)

    def refresh(self, new_hash=None, new_commit=NEW_COMMIT, docs_commit=DOCS):
        return self.call("refresh", "--manifest", self.baseline, "--old-spec", self.old,
                         "--new-spec", self.new, "--new-spec-sha256",
                         new_hash or hashlib.sha256(self.new.read_bytes()).hexdigest(),
                         "--new-spec-commit", new_commit, "--new-docs-commit", docs_commit,
                         "--output", self.output)

    def test_cli_byte_exact_rebuild_and_no_overwrite(self):
        result = self.call("check", "--manifest", self.baseline, "--spec", self.old,
                           "--rebuild", self.output)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(self.output.read_bytes(), self.baseline.read_bytes())
        again = self.call("check", "--manifest", self.baseline, "--spec", self.old,
                          "--rebuild", self.output)
        self.assertNotEqual(again.returncode, 0)
        self.assertEqual(self.output.read_bytes(), self.baseline.read_bytes())

    def test_refresh_schema_drift_resets_coverage(self):
        changed = copy.deepcopy(self.source)
        changed["components"]["schemas"]["A"]["type"] = "object"
        self.new.write_bytes(raw(changed))
        output = self.refresh()
        self.assertEqual(output.returncode, 0, output.stderr)
        report = json.loads(output.stdout)
        self.assertTrue(report["coverage_requalification_required"])
        self.assertEqual(report["previously_nonempty_states_reset"], 1)
        self.assertEqual(report["candidate_summary"]["states"], {"not_implemented": 3})
        self.assertEqual(report["drift"]["schemas"]["changed"], ["A"])
        self.assertEqual(self.baseline.read_text(), inventory.emit_json(self.manifest))

    def test_refresh_only_formatting_preserves_state(self):
        self.new.write_text(json.dumps(self.source, sort_keys=True, indent=4))
        output = self.refresh()
        self.assertEqual(output.returncode, 0, output.stderr)
        report = json.loads(output.stdout)
        self.assertFalse(report["coverage_requalification_required"])
        self.assertEqual(report["candidate_summary"]["states"], {"mock_candidate": 1, "not_implemented": 2})

    def test_refresh_changed_docs_pin_resets_coverage(self):
        self.new.write_bytes(self.old.read_bytes())
        output = self.refresh(new_commit=COMMIT, docs_commit="4" * 40)
        self.assertEqual(output.returncode, 0, output.stderr)
        self.assertTrue(json.loads(output.stdout)["coverage_requalification_required"])

    def test_refresh_invalid_hash_and_mutated_same_commit(self):
        self.new.write_text(json.dumps(self.source, indent=2))
        bad = self.refresh(new_hash="f" * 64)
        self.assertNotEqual(bad.returncode, 0)
        self.assertIn(b"new spec bytes", bad.stderr)
        self.assertFalse(self.output.exists())
        bad = self.refresh(new_commit=COMMIT)
        self.assertNotEqual(bad.returncode, 0)
        self.assertIn(b"same pinned commit", bad.stderr)
        self.assertFalse(self.output.exists())


if __name__ == "__main__":
    unittest.main()
