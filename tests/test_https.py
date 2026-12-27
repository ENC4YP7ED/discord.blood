"""Independent actual TLS fixture tests; certificates are temporary, no remote access."""
import http.server
from pathlib import Path
import json
import socket
import ssl
import subprocess
import tempfile
import threading
import time
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from transport.https_fixture import BoundaryError, FIXTURE_AUTH, native, exchange, MAX_BODY

def cmd(*args):
    subprocess.run(args, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=15)

def ca(dir_, name):
    key, cert = dir_/f"{name}.key", dir_/f"{name}.pem"
    cmd("openssl","req","-x509","-newkey","rsa:2048","-nodes","-keyout",str(key),
        "-out",str(cert),"-subj",f"/CN={name}","-days","1",
        "-addext","basicConstraints=critical,CA:TRUE","-addext","keyUsage=critical,keyCertSign,cRLSign")
    return key, cert

def leaf(dir_, name, ca_key, ca_cert, san):
    key, csr, cert, ext = (dir_/f"{name}.{x}" for x in ("key","csr","pem","ext"))
    cmd("openssl","req","-new","-newkey","rsa:2048","-nodes","-keyout",str(key),
        "-out",str(csr),"-subj",f"/CN={name}")
    ext.write_text(f"subjectAltName={san}\nextendedKeyUsage=serverAuth\nbasicConstraints=critical,CA:FALSE\nkeyUsage=critical,digitalSignature,keyEncipherment\n")
    cmd("openssl","x509","-req","-in",str(csr),"-CA",str(ca_cert),"-CAkey",str(ca_key),
        "-CAcreateserial","-out",str(cert),"-days","1","-extfile",str(ext))
    return key, cert

request = native("request")
assert request == {"method":"GET","path":"/api/v10/gateway/bot"}
gateway = {"url":"wss://gateway.example.invalid","shards":1,"session_start_limit":
           {"total":1000,"remaining":999,"reset_after":86400000,"max_concurrency":1}}
good = json.dumps(gateway).encode()
def enc(obj): return json.dumps(obj).encode()

cases = [
    dict(id="https-auth-ok", expect="ok"),
    dict(id="fixture-auth-missing", auth=False, expect="stop", code=0),
    dict(id="wrong-ca", certificate="wrong-ca", error="tls-certificate"),
    dict(id="wrong-ip-san", certificate="wrong-ip", error="tls-certificate"),
    dict(id="redirect-no-follow",status=302,headers=[("Location","https://external.example.invalid/")],error="redirect-refused"),
    dict(id="read-timeout",delay=.45,read_timeout=.10,error="read-timeout"),
    dict(id="oversized-length",body=b" "*(MAX_BODY+1),error="response-too-large"),
    dict(id="oversized-stream",body=b" "*(MAX_BODY+1),omit_length=True,error="response-too-large"),
    dict(id="truncated-body",body=good,headers=[("Content-Length",str(len(good)+10))],error="response-truncated"),
    dict(id="duplicate-length",body=good,headers=[("Content-Length",str(len(good))),("Content-Length",str(len(good)))],error="content-length"),
    dict(id="ambiguous-framing",body=good,headers=[("Content-Length",str(len(good))),("Transfer-Encoding","chunked")],error="ambiguous-response-framing"),
    dict(id="nonjson-content-type",content_type="text/plain",error="content-type"),
    dict(id="invalid-utf8",body=b'{"url":"\xff"}',error="invalid-utf8"),
    dict(id="escaped-surrogate",body=b'{"x":"\\ud800"}',error="invalid-utf8"),
    dict(id="duplicate-json",body=b'{"url":"x","url":"y"}',error="duplicate-json-key"),
    dict(id="bogus-json",body=b'{"x":',error="invalid-json"),
    dict(id="nonfinite-json",body=b'{"x":NaN}',error="nonfinite-json"),
    dict(id="numeric-overflow-json",body=b'{"x":1e9999}',error="nonfinite-json"),
    dict(id="excess-json-depth",body=b'{"x":'+b'['*30+b'0'+b']'*30+b'}',error="json-budget"),
    dict(id="wrong-schema-boolean",body=enc({**gateway,"shards":True}),error="invalid-schema"),
    dict(id="missing-schema-field",body=enc({"url":"wss://gateway.example.invalid"}),error="invalid-schema"),
    dict(id="missing-session-limit",body=enc({"url":gateway["url"],"shards":1}),error="invalid-schema"),
    dict(id="null-session-limit",body=enc({**gateway,"session_start_limit":None}),error="invalid-schema"),
    dict(id="wrong-session-type",body=enc({**gateway,"session_start_limit":{**gateway["session_start_limit"],"reset_after":True}}),error="invalid-schema"),
    dict(id="wrong-session-range",body=enc({**gateway,"session_start_limit":{**gateway["session_start_limit"],"total":2147483648}}),error="invalid-schema"),
    dict(id="remaining-above-total",body=enc({**gateway,"session_start_limit":{**gateway["session_start_limit"],"remaining":gateway["session_start_limit"]["total"]+1}}),error="invalid-schema"),
    dict(id="zero-concurrency",body=enc({**gateway,"session_start_limit":{**gateway["session_start_limit"],"max_concurrency":0}}),error="invalid-schema"),
    dict(id="403-stop",status=403,body=enc({"code":50001,"message":"Missing Access"}),expect="stop",code=50001),
    dict(id="429-local",status=429,body=enc({"retry_after":1.25,"global":False}),headers=[("Retry-After","1.25")],expect="defer",delay_ms=1250),
    dict(id="429-global",status=429,body=enc({"retry_after":2,"global":True}),headers=[("Retry-After","2.1")],expect="defer",delay_ms=2100,global_rate=True),
    dict(id="429-insufficient-header",status=429,body=enc({"retry_after":1.25,"global":False}),headers=[("Retry-After","1.249")],expect="malformed"),
    dict(id="429-duplicate-header",status=429,body=enc({"retry_after":1.25,"global":False}),headers=[("Retry-After","1.25"),("Retry-After","1.25")],expect="malformed"),
    dict(id="429-invalid-body-type",status=429,body=enc({"retry_after":"1","global":False}),headers=[("Retry-After","1")],error="invalid-schema"),
    dict(id="rate-headers-native",contract=True,headers=[("X-RateLimit-Limit","10"),("x-ratelimit-remaining","9"),("X-RateLimit-Bucket","fixture_a"),("X-RateLimit-Reset","1470173023.1234"),("X-RateLimit-Reset-After","1.00001")],contract_fields={"limit":10,"remaining":9,"bucket":"fixture_a","reset_epoch_ms":1470173023124,"reset_after_ms":1001}),
    dict(id="rate-headers-duplicate-native",contract=True,headers=[("X-RateLimit-Limit","10"),("x-ratelimit-limit","10")],error="invalid-contract"),
    dict(id="rate-headers-range-native",contract=True,headers=[("X-RateLimit-Limit","10"),("X-RateLimit-Remaining","11")],error="invalid-contract"),
    dict(id="rate-429-native",status=429,contract=True,body=enc({"message":"fixture","retry_after":1.25,"global":True}),headers=[("Retry-After","1.25001"),("X-RateLimit-Scope","global"),("X-RateLimit-Global","true")],contract_fields={"retry_after_ms":1251,"scope":"global","global":True},contract_rate={"code":None,"message":"fixture","body_wait_ms":1250,"global":True,"conservative_wait_ms":1251}),
    dict(id="error-contract-native",status=400,contract=True,body=enc({"code":50035,"message":"fixture","errors":{"field":{"_errors":[{"code":"FIXTURE","message":"fixture"}]}}}),contract_error={"code":50035,"message":"fixture","details_json":{"field":{"_errors":[{"code":"FIXTURE","message":"fixture"}]}}}),
    dict(id="503-transient",status=503,body=enc({"message":"Unavailable"}),expect="transient"),
]

with tempfile.TemporaryDirectory(prefix="discord-blood-tls-") as tmp:
    root = Path(tmp)
    key, cert = ca(root,"fixture-trust")
    other_key, other_cert = ca(root,"other-fixture-trust")
    leafs = {"valid":leaf(root,"fixture-correct",key,cert,"IP:127.0.0.1"),
             "wrong-ca":leaf(root,"fixture-untrusted",other_key,other_cert,"IP:127.0.0.1"),
             "wrong-ip":leaf(root,"fixture-wrong-ip",key,cert,"DNS:wrong.example.invalid")}
    for case in cases:
        received = []
        class Handler(http.server.BaseHTTPRequestHandler):
            def do_GET(self):
                assert self.path == request["path"]
                is_auth = self.headers.get("Authorization") == FIXTURE_AUTH
                received.append(is_auth)
                status, body = case.get("status",200), case.get("body",good)
                if not is_auth:
                    status, body = 401, enc({"code":0,"message":"Unauthorized"})
                time.sleep(case.get("delay",0))
                try:
                    self.send_response(status)
                    self.send_header("Content-Type",case.get("content_type","application/json"))
                    headers=case.get("headers",[])
                    if not case.get("omit_length") and not any(k.lower()=="content-length" for k,v in headers):
                        self.send_header("Content-Length",str(len(body)))
                    for k,v in headers:
                        self.send_header(k,v)
                    self.end_headers()
                    self.wfile.write(body)
                except (OSError,ssl.SSLError):
                    pass
            def log_message(self,*_): pass
        
        with http.server.HTTPServer(("127.0.0.1",0),Handler) as server:
            server.timeout = 0.6
            context = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
            context.minimum_version = ssl.TLSVersion.TLSv1_2
            leaf_key, leaf_cert = leafs[case.get("certificate","valid")]
            context.load_cert_chain(str(leaf_cert),str(leaf_key))
            server.socket = context.wrap_socket(server.socket,server_side=True)
            server_thread = threading.Thread(target=server.handle_request)
            server_thread.start()
            try:
                actual = exchange(server.server_port,cert,request,good_auth=case.get("auth",True),
                                  read_timeout=case.get("read_timeout",.25),inspect_contract=case.get("contract",False))
                assert "error" not in case, case["id"]
                if case.get("contract"):
                    for k,v in case.get("contract_fields",{}).items():
                        assert actual["headers"][k] == v, (case["id"], actual)
                    assert actual["rate_limit"] == case.get("contract_rate")
                    error = actual["error"]
                    if error and error["details_json"]:
                        error["details_json"] = json.loads(error["details_json"])
                    assert error == case.get("contract_error")
                else:
                    assert actual["kind"] == case["expect"], (case["id"],actual)
                    if "code" in case: assert actual["code"] == case["code"]
                    if "delay_ms" in case: assert actual["retry_after_ms"] == case["delay_ms"]
                    if "global_rate" in case: assert actual["global"] == case["global_rate"]
            except BoundaryError as e:
                assert str(e)==case.get("error"), (case["id"],str(e),case.get("error"))
            finally:
                server_thread.join(3)
                assert not server_thread.is_alive()
            assert len(received)<=1
            if case.get("certificate"):
                assert not received
            elif case.get("auth",True):
                assert received == [True]
            else:
                assert received == [False]
            print(case["id"],"PASS")

    with socket.socket() as sock:
        sock.bind(("127.0.0.1",0))
        try:
            exchange(sock.getsockname()[1],cert,request,connect_timeout=.2)
            raise AssertionError("connection accepted")
        except BoundaryError as e:
            assert str(e)=="connect-failed"
        print("connect-refused PASS")
    # Actual TLS handshake stall on fixed loopback, independent from read-phase timeout.
    with socket.socket() as stalled:
        stalled.bind(("127.0.0.1",0))
        stalled.listen(1)
        def hang():
            peer, _ = stalled.accept()
            with peer:
                time.sleep(.4)
        t = threading.Thread(target=hang)
        t.start()
        try:
            exchange(stalled.getsockname()[1],cert,request,connect_timeout=.10)
            raise AssertionError("TLS handshake unexpectedly succeeded")
        except BoundaryError as e:
            assert str(e)=="connect-timeout"
        finally:
            t.join(2)
            assert not t.is_alive()
        print("connect-handshake-timeout PASS")
    for connect_timeout, read_timeout in [(0,.25),(1,0),(6,.25),(1,6)]:
        try:
            exchange(1,cert,request,connect_timeout=connect_timeout,read_timeout=read_timeout)
            raise AssertionError("unbounded timeout accepted")
        except BoundaryError as e:
            assert str(e)=="timeout-refused"
    print("invalid-timeout-refused 4/4")
    for bad in [{"method":"POST","path":request["path"]},{"method":"GET","path":"https://external.example.invalid/"}]:
        try:
            exchange(1,cert,bad)
            raise AssertionError("unexpected route accepted")
        except BoundaryError as e:
            assert str(e)=="route-refused"
    print("wrong-method-and-absolute-url-refused 2/2")

retry_cases = [
    ("GET","defer",1250,1,0,1250),("GET","defer",1250,2,9000,None),
    ("GET","transient",0,1,0,250),("GET","transient",0,2,0,500),
    ("GET","transient",0,3,0,None),("GET","transient",0,0,0,None),
    ("POST","defer",1250,1,0,None),("PATCH","transient",0,1,0,None),
    ("GET","stop",100,1,0,None),("GET","malformed",100,1,0,None),
    ("GET","defer",0,1,0,None),("GET","defer",10001,1,0,None),
    ("GET","defer",1,1,9999,1),("GET","defer",1,1,10000,None),
]
for method,kind,delay,attempt,elapsed,expected in retry_cases:
    state={"method":method,"kind":kind,"retry_after_ms":delay,"attempt":attempt,"elapsed_ms":elapsed}
    assert native("retry",state) == expected
print(f"bounded retry policy {len(retry_cases)}/{len(retry_cases)}; no automatic retries")
print(f"HTTPS transport cases {len(cases)+8}/{len(cases)+8}")
