"""Independent, authored fixture oracle for the read-only widget settings model."""
import argparse
import json
import subprocess

parser = argparse.ArgumentParser()
parser.add_argument("--binary", required=True)
args = parser.parse_args()

def run(*mode, wire="", allow_error=False):
    result = subprocess.run([args.binary, *mode], input=wire, text=True,
                            capture_output=True, timeout=3)
    if result.returncode:
        assert allow_error and not result.stdout.strip(), result.stderr
        return None
    return json.loads(result.stdout)

valid = ("0", "1", "42", "18446744073709551614", "18446744073709551615")
invalid = ("", "01", "-1", "+1", "1/2", "1?x=3", "1#x", "%31", "1\n2",
           "１２", "18446744073709551616", "184467440737095516150")
for sid in valid:
    assert run("guild-widget-request", sid) == {
        "method": "GET", "path": f"/api/v10/guilds/{sid}/widget"}
for sid in invalid:
    assert run("guild-widget-request", sid) is None

positive = [{"enabled": e, "channel_id": c}
            for e in (True, False) for c in (None, *valid)]
for obj in positive:
    assert run("guild-widget-response", wire=json.dumps(obj)) == obj
# Unknown fields are projected away (pinned schema allows them).
assert run("guild-widget-response", wire='{"enabled":true,"channel_id":null,"future":1}') == {
    "enabled": True, "channel_id": None}

negative = [{}, [], None, {"enabled": False}, {"channel_id": None}]
negative += [{"enabled": v, "channel_id": None}
             for v in (None, 0, 1, "true", [], {})]
negative += [{"enabled": True, "channel_id": v}
             for v in (*invalid, 42, False, [], {})]
for obj in negative:
    assert run("guild-widget-response", wire=json.dumps(obj)) is None, obj

raw_bad = ('{"enabled":true,"enabled":false,"channel_id":null}',
           '{"enabled":true,"channel_id":"42","channel_id":null}',
           '{"enabled":true,"channel_id":"\\ud800"}',
           '{"enabled":false,"channel_id":null',
           '{"enabled":false,"channel_id":null,"x":"' + ("x"*65536) + '"}')
for wire in raw_bad:
    assert run("guild-widget-response", wire=wire, allow_error=True) is None
assert run("guild-widget-demo") == {"kind": "ok", "code": 0, "retry_after_ms": 0,
                                    "global": False,
                                    "settings": {"enabled": True, "channel_id": "43"}}
print(f"Widget settings route fixtures: {len(valid)}/{len(valid)} valid, {len(invalid)}/{len(invalid)} refused")
print(f"Widget settings response fixtures: {len(positive)+1}/{len(positive)+1} exact, {len(negative)}/{len(negative)} invalid, {len(raw_bad)}/{len(raw_bad)} malformed")
print("Synthetic facade exact 1/1; no network or credentials")
