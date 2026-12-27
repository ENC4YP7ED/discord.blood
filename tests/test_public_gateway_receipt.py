"""Offline gate tests; no socket, no native toolchain, no live request."""
import importlib.util
import json
from io import BytesIO
from email.message import Message
from email.utils import format_datetime
from unittest.mock import patch
from datetime import datetime, timezone
from pathlib import Path
import unittest

spec = importlib.util.spec_from_file_location("public_gateway",
        Path(__file__).resolve().parents[1]/"tools/check_public_gateway.py")
subject = importlib.util.module_from_spec(spec)
spec.loader.exec_module(subject)
NOW = datetime(2026,1,1,12,tzinfo=timezone.utc)
DATE = "Thu, 01 Jan 2026 12:00:00 GMT"


class Receipt(unittest.TestCase):
    def test_request_is_exact(self):
        subject.validate_request(b'{"method":"GET","path":"/api/v10/gateway"}')
        for d in ({"method":"POST","path":"/api/v10/gateway"},
                  {"method":"GET","path":"/api/v10/gateway/bot"},
                  {**subject.ROUTE,"headers":{"Authorization":"test"}}):
            with self.assertRaises(ValueError): subject.validate_request(json.dumps(d).encode())

    def test_oracle(self):
        self.assertEqual(subject.gateway_url(b'{"url":"wss://gateway.example.invalid","extra":0}'),
                         "wss://gateway.example.invalid")
        for value in (b'null',b'{}',b'{"url":3}',b'{"url":"https://gateway.example.invalid"}',
                      b'{"url":"wss://u:p@x.invalid"}',b'{"url":"wss://ab c.invalid"}',
                      b'{"url":"wss://"}',b'{"url":"wss://one","url":"wss://two"}',
                      b'{"url":"wss://x","n":NaN}', b'{"url":"\xff"}'):
            with self.assertRaises((ValueError,UnicodeDecodeError)): subject.gateway_url(value)

    def test_native_must_agree(self):
        url = "wss://gateway.example.invalid"
        subject.compare_body(json.dumps({"kind":"ok","code":0,"gateway_url":url}).encode(), url)
        for obj in (None, {}, {"kind":"ok","gateway":None}, {"kind":"malformed","code":0,"gateway_url":url},
                    {"kind":"ok","code":0,"gateway_url":"wss://other.invalid"}):
            with self.assertRaises(ValueError): subject.compare_body(json.dumps(obj).encode(),url)

    def test_caches_and_stale_dates_do_not_count(self):
        self.assertTrue(subject.freshness({"Date":DATE},NOW))
        self.assertTrue(subject.freshness({"Date":DATE,"X-Webcache-Source":"origin"},NOW))
        for headers in ({}, {"Date":"garbage"},{"Date":"Wed, 31 Dec 2025 11:00:00 GMT"},
                        {"Date":DATE,"Age":"-1"},{"Date":DATE,"Age":"bad"},{"Date":DATE,"Age":"10"},
                        {"Date":DATE,"CF-Cache-Status":"HIT"},{"Date":DATE,"X-Cache":"Hit from CDN"},
                        {"Date":DATE,"X-Webcache-Source":"cache"},{"Date":DATE,"Warning":"110 stale"}):
            with self.subTest(headers=headers):
                self.assertFalse(subject.freshness(headers,NOW))

    def test_two_phase_and_single_http_call(self):
        class Response(BytesIO):
            status = 200
            def geturl(self): return subject.ORIGIN + subject.ROUTE["path"]
        response = Response(b'{"url":"wss://gateway.example.invalid"}')
        response.headers = Message()
        response.headers["Content-Type"] = "application/json"
        response.headers["Date"] = format_datetime(datetime.now(timezone.utc),usegmt=True)
        native = [json.dumps(subject.ROUTE).encode(),
                  b'{"kind":"ok","code":0,"gateway_url":"wss://gateway.example.invalid"}']
        with patch.object(subject, "consume", side_effect=native) as consumer, \
                patch.object(subject, "build_opener") as build:
            build.return_value.open.return_value = response
            receipt = subject.run(Path("unused"), "0.3.0")
            self.assertTrue(receipt["fresh_live_pass"])
            self.assertEqual(consumer.call_count, 2)
            self.assertEqual(json.loads(consumer.call_args.kwargs["data"])["body"], '{"url":"wss://gateway.example.invalid"}')
            req = build.return_value.open.call_args.args[0]
            self.assertEqual(req.full_url, "https://discord.com/api/v10/gateway")
            self.assertFalse(any(k.lower() in ("authorization","cookie") for k,_ in req.header_items()))
            build.return_value.open.assert_called_once()

    def test_unexpected_native_request_never_networks(self):
        with patch.object(subject, "consume", return_value=b'{"method":"GET","path":"/api/v10/gateway/bot"}'), \
                patch.object(subject,"build_opener") as build:
            with self.assertRaises(ValueError): subject.run(Path("unused"), "0.3.0")
            build.assert_not_called()

    def test_redirect_denied_without_following(self):
        self.assertIsNone(subject.NoRedirect().redirect_request(None,None,None,None,None,None))

if __name__ == "__main__": unittest.main()
