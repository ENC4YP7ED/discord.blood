"""Independent, fixed-localhost mock HTTP adapter. Never contacts Discord or follows redirects."""
from decimal import Decimal, InvalidOperation, ROUND_CEILING
from http.client import HTTPConnection
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
import json
import subprocess
import threading
BASE = Path(__file__).parent
BIN = BASE / "discord-blood"
cases = json.loads((BASE / "fixtures/http.json").read_text())
route = {"method": "GET", "path": "/api/v10/gateway/bot"}

def invoke(*args, envelope=None):
    raw = None if envelope is None else json.dumps(envelope).encode()
    return subprocess.run([BIN, *args], input=raw, capture_output=True, timeout=5, check=True).stdout

generated = json.loads(invoke("request"))
assert generated == route, generated

# Independent fixture oracle reproduces documented minimal Components V2 payload semantics.
fixtures = [("Status", "Ready", False), ("Status", "", True), ('Title "quoted"', "line one\nline two", False)]
def ts_shape(title, body, ephemeral):
    components = [{"type": 10, "content": "# " + title}]
    if body:
        components.append({"type": 10, "content": body})
    return {"components": [{"type": 17, "components": components}],
            "flags": (1 << 15) | ((1 << 6) if ephemeral else 0), "allowed_mentions":{"parse":[]}}
payloads = [json.loads(line) for line in invoke().splitlines()]
expected = [{"type":1,"name":"help","description":"Show help"}] + [ts_shape(*item) for item in fixtures]
assert payloads == expected, (payloads, expected)
print("independent JSON payload oracle: 4/4")

for case in cases:
    class Handler(BaseHTTPRequestHandler):
        def do_GET(self):
            assert self.path == route["path"]
            raw = json.dumps(case["body"]).encode()
            self.send_response(case["status"])
            self.send_header("Content-Type","application/json")
            self.send_header("Content-Length", str(len(raw)))
            if "retry_after" in case:
                self.send_header("Retry-After",case["retry_after"])
            self.end_headers()
            self.wfile.write(raw)
        def log_message(self, *_): pass

    with HTTPServer(("127.0.0.1",0), Handler) as server:
        server.timeout = 3
        thread = threading.Thread(target=server.handle_request)
        thread.start()
        connection = HTTPConnection("127.0.0.1",server.server_port,timeout=3)
        try:
            connection.request(generated["method"],generated["path"],headers={"Accept":"application/json"})
            response = connection.getresponse()
            body = response.read(32769)
            assert len(body) <= 32768
            delay = 0
            try:
                seconds = Decimal(response.getheader("Retry-After","0"))
                if seconds.is_finite() and 0 < seconds <= 86400:
                    delay = int((seconds * 1000).to_integral_value(rounding=ROUND_CEILING))
            except InvalidOperation:
                pass
            envelope = {"status":response.status,"retry_after_ms":delay,"body":body.decode()}
            actual = json.loads(invoke("response",envelope=envelope))
            assert all(actual[k]==v for k,v in case["expect"].items()), (case["id"],actual)
            print(case["id"], "PASS")
        finally:
            connection.close()
            thread.join(4)
            assert not thread.is_alive()
print(f"actual localhost HTTP fixtures: {len(cases)}/{len(cases)}; no retry or remote network")
interaction_fixtures = [
    ({"id":"123456789012345678","version":1,"type":1}, 1),
    ({"id":"123456789012345679","version":1,"type":2}, 2),
    ({"id":"123456789012345680","version":1,"type":3}, 3),
    ({"id":"123456789012345681","version":1,"type":4}, 4),
    ({"id":"123456789012345682","version":1,"type":5}, 5),
    ({"id":"123456789012345683","version":2,"type":3}, 0),
    ({"id":"123456789012345684","version":1,"type":999}, 0),
    ({"id":"12a345","version":1,"type":2}, 0),
]
for input_, expected in interaction_fixtures:
    assert json.loads(invoke("interaction",envelope=input_)) == expected
print("independently tagged interaction fixtures: 8/8")
