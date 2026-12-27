"""Independently authored synthetic response oracle. No DNS, sockets or bot token."""
from copy import deepcopy
import json
from pathlib import Path
import subprocess
import sys

binary = str(Path(sys.argv[1]).resolve())
max32 = 2147483647
baseline = {
    "url": "wss://gateway.example.invalid/",
    "shards": 9,
    "session_start_limit": dict(total=1234, remaining=123, reset_after=4567, max_concurrency=8),
}

def payload(status, body, retry=0):
    return json.dumps(dict(status=status, retry_after_ms=retry, body=json.dumps(body))).encode()

def run(data):
    return subprocess.run([binary], input=data, capture_output=True, timeout=5)

def outcome(kind, code=0, retry=0, global_rate=False, gateway=None):
    return dict(kind=kind, code=code, retry_after_ms=retry, global_=global_rate, gateway=gateway)

# Use an exact response object, not substring assertions.
def expect(data, expected):
    expected["global"] = expected.pop("global_")
    result = run(data)
    assert result.returncode == 0, (result.returncode, result.stderr)
    assert json.loads(result.stdout) == expected, (json.loads(result.stdout), expected)

req = json.loads(subprocess.check_output([binary, "request"], timeout=5))
assert req == {"method": "GET", "path": "/api/v10/gateway/bot"}
accepted = [baseline]
for limit in (
        dict(total=0, remaining=0, reset_after=0, max_concurrency=1),
        dict(total=max32, remaining=max32, reset_after=max32, max_concurrency=max32),
        dict(total=2, remaining=0, reset_after=1, max_concurrency=3)):
    v = deepcopy(baseline)
    v["session_start_limit"] = limit
    if limit["total"] == max32:
        v["shards"] = max32
    accepted.append(v)
for body in accepted:
    expect(payload(200, body), outcome("ok", gateway=body))
extra = deepcopy(baseline)
extra["future"] = True
extra["session_start_limit"]["future"] = 42
expect(payload(200, extra), outcome("ok", gateway=baseline))

def reject(data, label):
    result = run(data)
    if result.returncode == 0:
        actual = json.loads(result.stdout)
        assert actual["kind"] == "malformed" and actual["gateway"] is None, (label, actual)
    else:
        # A decoder error must have no misleading successful outcome.
        assert not result.stdout.strip(), (label, result.stdout)
    return 1

rejected = 0
for path in [("url",), ("shards",), ("session_start_limit",),
             *(("session_start_limit", key) for key in baseline["session_start_limit"])]:
    v = deepcopy(baseline)
    parent = v if len(path)==1 else v[path[0]]
    parent.pop(path[-1])
    rejected += reject(payload(200,v), ("missing",path))

for path in [("shards",), *(("session_start_limit", key) for key in baseline["session_start_limit"])]:
    for bad in (-1, max32+1, 2**64, 1.5, True, "1", None, [], {}):
        v = deepcopy(baseline)
        parent = v if len(path)==1 else v[path[0]]
        parent[path[-1]]=bad
        rejected += reject(payload(200,v), (path,bad))
for field, bad in [
       ("shards",0), ("url","wss://"), ("url","http://gateway.example.invalid/"),
       ("url","wss:///"), ("url","wss://fake@host.invalid"), ("url",None), ("url",True),
       ("url",7), ("session_start_limit",[]), ("session_start_limit",None),
       ("session_start_limit",7), ("session_start_limit","unexpected")]:
    v=deepcopy(baseline);v[field]=bad
    rejected += reject(payload(200,v), (field,bad))
for field,bad in [("remaining",1235),("max_concurrency",0)]:
    v=deepcopy(baseline);v["session_start_limit"][field]=bad
    rejected += reject(payload(200,v), (field,bad))

for status,body,result,retry in (
    (401, {"code":0,"message":"Unauthorized"}, outcome("stop"),0),
    (403, {"code":50001,"message":"Missing access"}, outcome("stop",50001),0),
    (404, {"code":10003,"message":"Not found"}, outcome("stop",10003),0),
    (429, {"retry_after":1.25,"global":True}, outcome("defer",429,1250,True),1250),
    (429, {"retry_after":1.25,"global":False}, outcome("malformed",429),1249),
    (503, {"message":"Unavailable"}, outcome("transient",503),0),
    (302, {}, outcome("unexpected",302),0)):
    expect(payload(status,body,retry),result)

print("independent Gateway Bot exact request: 1/1")
print("independent typed Gateway Bot successful responses: 5/5")
print(f"independent Gateway Bot invalid shapes/counts refused: {rejected}/{rejected}")
print("independent Gateway Bot error outcomes without metadata: 7/7")
