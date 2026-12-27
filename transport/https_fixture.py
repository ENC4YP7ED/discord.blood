"""Loopback-only HTTPS adapter for the Blood SDK; explicitly not a live client."""
from decimal import Decimal, InvalidOperation, ROUND_CEILING
from http.client import HTTPSConnection, HTTPException
from pathlib import Path
import json
import socket
import ssl
import subprocess

BASE = Path(__file__).resolve().parents[1]
BIN = BASE / "discord-blood"
ROUTE = {"method": "GET", "path": "/api/v10/gateway/bot"}
MAX_BODY = 16384
MAX_ENVELOPE = 65536
FIXTURE_AUTH = "Bot loopback-fixture-not-a-token"

class BoundaryError(Exception):
    """Stable non-sensitive failure category."""
    
def _reject_duplicate(items):
    result = {}
    for key, value in items:
        if key in result:
            raise BoundaryError("duplicate-json-key")
        result[key] = value
    return result

def _reject_constant(_):
    raise BoundaryError("nonfinite-json")

def strict_json(raw):
    try:
        text = raw.decode("utf-8", errors="strict")
        data = json.loads(text, object_pairs_hook=_reject_duplicate,
                          parse_constant=_reject_constant, parse_float=Decimal)
    except UnicodeError:
        raise BoundaryError("invalid-utf8") from None
    except (ValueError, RecursionError, InvalidOperation):
        raise BoundaryError("invalid-json") from None
    todo = [(data, 0)]
    count = 0
    while todo:
        value, depth = todo.pop()
        count += 1
        if depth > 24 or count > 4096:
            raise BoundaryError("json-budget")
        if isinstance(value, str):
            try:
                value.encode("utf-8", errors="strict")
            except UnicodeError:
                raise BoundaryError("invalid-utf8") from None
        elif isinstance(value, Decimal):
            if not value.is_finite() or abs(value) > Decimal("1.7976931348623157e308"):
                raise BoundaryError("nonfinite-json")
        elif isinstance(value, dict):
            todo.extend((k, depth+1) for k in value)
            todo.extend((v, depth+1) for v in value.values())
        elif isinstance(value, list):
            todo.extend((v, depth+1) for v in value)
    if not isinstance(data, dict):
        raise BoundaryError("invalid-schema")
    return text, data

def _u64(n):
    return type(n) is int and 0 <= n < 2**64

def _count32(n):
    return type(n) is int and 0 <= n <= 2147483647

def validate_schema(status, obj):
    if status == 200:
        limit = obj.get("session_start_limit")
        if (type(obj.get("url")) is not str or not _count32(obj.get("shards"))
                or type(limit) is not dict
                or any(not _count32(limit.get(k))
                       for k in ("total", "remaining", "reset_after", "max_concurrency"))):
            raise BoundaryError("invalid-schema")
        if (obj["shards"] == 0 or limit["max_concurrency"] == 0
                or limit["remaining"] > limit["total"]):
            raise BoundaryError("invalid-schema")
    elif status in (401, 403, 404):
        if not _u64(obj.get("code")) or type(obj.get("message")) is not str:
            raise BoundaryError("invalid-schema")
    elif status == 429:
        if type(obj.get("retry_after")) not in (int, Decimal) or type(obj.get("global")) is not bool:
            raise BoundaryError("invalid-schema")

def native(mode, packet=None):
    raw = None if packet is None else json.dumps(packet, ensure_ascii=False).encode("utf-8")
    if raw is not None and len(raw) > MAX_ENVELOPE:
        raise BoundaryError("envelope-too-large")
    try:
        proc = subprocess.run([BIN, mode], input=raw, capture_output=True,
                              timeout=3, check=True)
    except (subprocess.SubprocessError, OSError):
        raise BoundaryError("sdk-refused") from None
    try:
        return json.loads(proc.stdout)
    except ValueError:
        raise BoundaryError("sdk-output") from None

def _retry_after(headers):
    values = headers.get_all("Retry-After") or []
    if len(values) != 1 or len(values[0]) > 32:
        return 0
    try:
        seconds = Decimal(values[0])
        if seconds.is_finite() and 0 < seconds <= 86400:
            return int((seconds * 1000).to_integral_value(rounding=ROUND_CEILING))
    except InvalidOperation:
        pass
    return 0

def exchange(port, cafile, request, *, good_auth=True, connect_timeout=1.0,
             read_timeout=0.25, inspect_contract=False):
    """One read-only HTTPS call to fixed loopback IP, verified certificate/IP SAN."""
    if request != ROUTE:
        raise BoundaryError("route-refused")
    if type(port) is not int or not 1 <= port <= 65535:
        raise BoundaryError("port-refused")
    if not (0 < connect_timeout <= 5 and 0 < read_timeout <= 5):
        raise BoundaryError("timeout-refused")
    context = ssl.create_default_context(cafile=str(cafile))
    context.minimum_version = ssl.TLSVersion.TLSv1_2
    assert context.verify_mode == ssl.CERT_REQUIRED and context.check_hostname
    
    conn = HTTPSConnection("127.0.0.1", port, context=context, timeout=connect_timeout)
    try:
        try:
            conn.connect()
        except ssl.SSLCertVerificationError:
            raise BoundaryError("tls-certificate") from None
        except (socket.timeout, TimeoutError):
            raise BoundaryError("connect-timeout") from None
        except (OSError, ssl.SSLError):
            raise BoundaryError("connect-failed") from None
        conn.sock.settimeout(read_timeout)
        headers = {"Accept":"application/json", "User-Agent":"discord.blood-loopback-fixture/0.2"}
        if good_auth:
            headers["Authorization"] = FIXTURE_AUTH
        try:
            conn.request("GET", ROUTE["path"], headers=headers)
            response = conn.getresponse()
            if 300 <= response.status <= 399:
                raise BoundaryError("redirect-refused")
            if response.headers.get_content_type() != "application/json":
                raise BoundaryError("content-type")
            lengths = response.headers.get_all("Content-Length") or []
            if lengths:
                if len(lengths) != 1 or not lengths[0].isascii() or not lengths[0].isdigit():
                    raise BoundaryError("content-length")
                if len(lengths[0]) > 10 or int(lengths[0]) > MAX_BODY:
                    raise BoundaryError("response-too-large")
            if lengths and response.headers.get("Transfer-Encoding"):
                raise BoundaryError("ambiguous-response-framing")
            raw = response.read(MAX_BODY+1)
            if len(raw) > MAX_BODY:
                raise BoundaryError("response-too-large")
            if lengths and len(raw) != int(lengths[0]):
                raise BoundaryError("response-truncated")
            text, body = strict_json(raw)
            validate_schema(response.status, body)
            if inspect_contract:
                # Select only documented rate-limit headers. Preserve separate
                # occurrences so duplicate validation is fail-closed in Blood.
                selected = {"retry-after", "x-ratelimit-limit", "x-ratelimit-remaining",
                            "x-ratelimit-reset", "x-ratelimit-reset-after",
                            "x-ratelimit-bucket", "x-ratelimit-global", "x-ratelimit-scope"}
                rate_headers = [dict(name=k,value=v) for k,v in response.headers.raw_items() if k.lower() in selected]
                result = native("rest-contract", {"status":response.status,"headers":rate_headers,"body":text})
                if result is None:
                    raise BoundaryError("invalid-contract")
                return result
            packet = {"status":response.status, "retry_after_ms":_retry_after(response.headers),
                      "body":text}
            return native("response", packet)
        except (socket.timeout, TimeoutError):
            raise BoundaryError("read-timeout") from None
        except (HTTPException, OSError):
            raise BoundaryError("http-failed") from None
    finally:
        conn.close()
