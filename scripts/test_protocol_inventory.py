#!/usr/bin/env python3
"""Independent negative fixtures for the protocol catalog checker."""
import copy
from pathlib import Path
import tempfile
import unittest
from verify_protocol import read_catalog, validate, verify_docs, ROOT

class CatalogTests(unittest.TestCase):
    def setUp(self):
        self.catalog=read_catalog(ROOT/"coverage"/"protocol-v10.json")
    def test_baseline(self):
        self.assertEqual(validate(self.catalog),25)
    def test_deleted_record(self):
        self.catalog["categories"]["gateway_opcodes"]["records"].pop()
        with self.assertRaises(ValueError): validate(self.catalog)
    def test_duplicate_value(self):
        rows=self.catalog["categories"]["component_types"]["records"]
        rows[1]["value"]=rows[0]["value"]
        with self.assertRaises(ValueError): validate(self.catalog)
    def test_wrong_sparse_id(self):
        self.catalog["categories"]["voice_opcodes"]["records"][-1]["value"]=32
        with self.assertRaises(ValueError): validate(self.catalog)
    def test_false_coverage(self):
        self.catalog["categories"]["gateway_receive_events"]["counts"]["implemented"]=1
        with self.assertRaises(ValueError): validate(self.catalog)
    def test_false_row_status(self):
        self.catalog["categories"]["oauth_scopes"]["records"][0]["implementation"]="implemented"
        with self.assertRaises(ValueError): validate(self.catalog)
    def test_changed_pin(self):
        self.catalog["source_commit"]="0"*40
        with self.assertRaises(ValueError): validate(self.catalog)
    def test_privileged_intent_drift(self):
        rows=self.catalog["categories"]["gateway_intents"]["records"]
        next(r for r in rows if r["name"]=="MESSAGE_CONTENT")["availability"]="documented"
        with self.assertRaises(ValueError): validate(self.catalog)
    def test_binary_voice_drift(self):
        rows=self.catalog["categories"]["voice_opcodes"]["records"]
        next(r for r in rows if r["value"]==25)["binary"]=False
        with self.assertRaises(ValueError): validate(self.catalog)
    def test_callback_gate_drift(self):
        rows=self.catalog["categories"]["interaction_callbacks"]["records"]
        next(r for r in rows if r["value"]==12)["availability"]="documented"
        with self.assertRaises(ValueError): validate(self.catalog)
    def test_fake_docs_blob(self):
        with tempfile.TemporaryDirectory() as d:
            first=next(iter(self.catalog["categories"].values()))["source"]["path"]
            p=Path(d)/first;p.parent.mkdir(parents=True);p.write_text("not official source")
            with self.assertRaises(ValueError):verify_docs(self.catalog,d)
    def test_missing_docs_rejected(self):
        with tempfile.TemporaryDirectory() as d:
            with self.assertRaises(FileNotFoundError):verify_docs(self.catalog,d)

if __name__=="__main__":
    unittest.main(verbosity=2)
