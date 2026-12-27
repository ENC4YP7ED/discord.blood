"""Independent native consumer oracle; all responses are synthetic."""
import json
from pathlib import Path
import subprocess
import sys

binary = Path(sys.argv[1]).resolve()

def call(status, body, retry=0):
    envelope = json.dumps({"status": status, "retry_after_ms": retry, "body": body})
    return subprocess.run([binary], input=envelope, text=True, capture_output=True, timeout=5)


def expected(kind, code=0, retry=0, global_limit=False, url=""):
    return {"kind": kind, "code": code, "retry_after_ms": retry, "global": global_limit, "gateway_url": url}

request = subprocess.run([binary, "request"], check=True, text=True, capture_output=True, timeout=5)
assert json.loads(request.stdout) == {"method": "GET", "path": "/api/v10/gateway"}
print("independent SDK request: 1/1")

cases = [
    (200, '{"url":"wss://gateway.example.invalid/"}', 0, expected("ok", url="wss://gateway.example.invalid/")),
    (200, '{"url":"wss://gateway.example.invalid/?v=10&encoding=json"}', 0, expected("ok", url="wss://gateway.example.invalid/?v=10&encoding=json")),
    (200, '{"url":"https://gateway.example.invalid/"}', 0, expected("malformed")),
    (200, '{"url":"wss:///path"}', 0, expected("malformed")),
    (200, '{"url":"wss://user@gateway.example.invalid/"}', 0, expected("malformed")),
    (200, '{"url":"wss:// gateway.example.invalid/"}', 0, expected("malformed")),
    (429, '{"retry_after":1.25,"global":true}', 1250, expected("defer", 429, 1250, True)),
    (429, '{"retry_after":1.25,"global":false}', 1249, expected("malformed", 429)),
    (401, '{"code":0,"message":"Unauthorized"}', 0, expected("stop")),
    (403, '{"code":50001,"message":"Missing Access"}', 0, expected("stop", 50001)),
    (503, '{}', 0, expected("transient", 503)),
    (418, '{}', 0, expected("unexpected", 418)),
]
for status, body, retry, want in cases:
    result = call(status, body, retry)
    assert result.returncode == 0, result.stderr
    assert json.loads(result.stdout) == want, (status, body, result.stdout, want)
print(f"independent native facade responses: {len(cases)}/{len(cases)}")

invalid = ['{}', '{"url":null}', '{"url":1}', '{"url":', '[]']
for body in invalid:
    result = call(200, body)
    assert result.returncode != 0 and not result.stdout.strip(), (body, result.returncode, result.stdout, result.stderr)
print(f"native facade malformed shapes rejected: {len(invalid)}/{len(invalid)}")
