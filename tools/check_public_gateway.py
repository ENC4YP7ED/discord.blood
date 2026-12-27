#!/usr/bin/env python3
"""Opt-in, one-request smoke test of the public, unauthenticated Get Gateway route."""
import argparse
from datetime import datetime, timezone
from email.utils import parsedate_to_datetime
import hashlib
import json
from pathlib import Path
import ssl
import subprocess
import sys
import re
from urllib.error import HTTPError, URLError
from urllib.parse import urlsplit
from urllib.request import build_opener, HTTPSHandler, HTTPRedirectHandler, Request

ROUTE = {"method": "GET", "path": "/api/v10/gateway"}
ORIGIN = "https://discord.com"
LIMIT = 4096


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, *args):
        return None


def strict_json(data):
    def unique(pairs):
        obj = {}
        for key, value in pairs:
            if key in obj:
                raise ValueError("duplicate key")
            obj[key] = value
        return obj
    def reject(_):
        raise ValueError("invalid number")
    return json.loads(data.decode("utf-8"), object_pairs_hook=unique, parse_constant=reject)


def validate_request(data):
    if strict_json(data) != ROUTE:
        raise ValueError("native SDK requested a different method or path")


def gateway_url(body):
    doc = strict_json(body)
    if not isinstance(doc, dict) or not isinstance(doc.get("url"), str):
        raise ValueError("missing gateway URL")
    url = doc["url"]
    u = urlsplit(url)
    if (u.scheme != "wss" or not u.hostname or u.username is not None
            or u.password is not None or any(x.isspace() or ord(x) < 32 for x in url)):
        raise ValueError("invalid WSS URL")
    return url


def compare_body(native_result, url):
    result = strict_json(native_result)
    if (not isinstance(result, dict) or result.get("kind") != "ok" or
            result.get("code") != 0 or result.get("gateway_url") != url):
        raise ValueError("native Blood result differs from the JSON oracle")


def freshness_note(headers, observed):
    # A cached/proxied recording is useful compatibility evidence, not a fresh live pass.
    try:
        date = parsedate_to_datetime(headers.get("Date", "")).astimezone(timezone.utc)
        age = int(headers.get("Age", "0"))
        if age < 0:
            return "invalid-age"
    except (ValueError, TypeError, OverflowError):
        return "missing-or-invalid-http-date-or-age"
    proxy_cache = (headers.get("X-Webcache-Source", "").lower() not in ("", "origin") or
                   headers.get("CF-Cache-Status", "").lower() in ("hit", "stale", "updating") or
                   "hit" in headers.get("X-Cache", "").lower() or
                   "110 " in headers.get("Warning", ""))
    if proxy_cache or age > 0:
        return "cache-indicator"
    if abs((observed-date).total_seconds()) > 300:
        return "http-date-outside-freshness-window"
    return "fresh-date-no-cache-indicator"


def freshness(headers, observed):
    return freshness_note(headers, observed) == "fresh-date-no-cache-indicator"


def consume(binary, *args, data=None):
    # The explicitly chosen, locally compiled consumer does not need inherited secrets.
    run = subprocess.run([str(binary.resolve()), *args], input=data, capture_output=True,
                         check=True, timeout=5, env={"PATH": "/usr/bin:/bin"})
    if len(run.stdout) > 32768:
        raise ValueError("oversized consumer output")
    return run.stdout


def run(binary, version):
    validate_request(consume(binary, "request"))
    req = Request(ORIGIN + ROUTE["path"], method="GET", headers={
        "User-Agent": f"DiscordBot (https://github.com/ENC4YP7ED/discord.blood, {version})",
        "Accept": "application/json", "Cache-Control": "no-cache", "Accept-Encoding": "identity",
    })
    # Standard TLS trust and system proxy policy; no cookie jar, auth, redirect or retry.
    opener = build_opener(NoRedirect(), HTTPSHandler(context=ssl.create_default_context()))
    with opener.open(req, timeout=8) as response:
        if response.status != 200 or response.geturl() != ORIGIN + ROUTE["path"]:
            raise ValueError("unexpected HTTP response")
        if response.headers.get_content_type() != "application/json":
            raise ValueError("unexpected response content type")
        raw = response.read(LIMIT + 1)
        if len(raw) > LIMIT:
            raise ValueError("oversized public response")
        observed = datetime.now(timezone.utc)
        note = freshness_note(response.headers, observed)
        fresh = note == "fresh-date-no-cache-indicator"
    url = gateway_url(raw)
    envelope = json.dumps({"status":200, "retry_after_ms":0, "body": raw.decode("utf-8")}).encode()
    compare_body(consume(binary, data=envelope), url)
    return {"operation":"get_gateway","method":"GET","route":ROUTE["path"],
            "observed_utc":observed.isoformat(),"status":200,"response_bytes":len(raw),
            "sha256":hashlib.sha256(raw).hexdigest(),"native_result_matches_oracle":True,
            "fresh_live_pass":fresh, "freshness_note":note, "source":"fresh HTTPS response" if fresh else "freshness unverified",
            "auth_used":False,"gateway_connection_opened":False}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--consumer", required=True, type=Path)
    parser.add_argument("--version", required=True, help="release candidate version in the DiscordBot User-Agent")
    parser.add_argument("--live", action="store_true", help="permit exactly one public HTTPS GET")
    args = parser.parse_args()
    if not args.live: parser.error("live network calls require --live")
    if not re.fullmatch(r"[0-9]+\.[0-9]+\.[0-9]+(?:-[A-Za-z0-9.-]+)?", args.version):
        parser.error("expected a semantic version")
    try:
        receipt = run(args.consumer, args.version)
    except HTTPError as exc:
        # Never print an upstream response body, private proxy metadata or auth details.
        print(json.dumps({"operation":"get_gateway","fresh_live_pass":False,"status":exc.code,
                          "reason":"HTTP response was not a permitted 200; no retry"}))
        return 2
    except (OSError, URLError, ValueError, subprocess.SubprocessError) as exc:
        print(json.dumps({"operation":"get_gateway","fresh_live_pass":False,"reason":type(exc).__name__}))
        return 2
    print(json.dumps(receipt, sort_keys=True))
    return 0 if receipt["fresh_live_pass"] else 3


if __name__ == "__main__":
    sys.exit(main())
