#!/bin/sh
set -eu
cd "$(dirname "$0")"
BLOOD="${BLOOD:-blood}"
"$BLOOD" --version
"$BLOOD" check
"$BLOOD" lint
"$BLOOD" test --engine vm
"$BLOOD" test --engine native
"$BLOOD" build --release -o discord-blood
python3 test_loopback.py
./discord-blood client-demo
python3 - <<'PY'
import json, subprocess
result=json.loads(subprocess.check_output(["./discord-blood","client-demo"]))
assert result=={"kind":"ok","code":0,"retry_after_ms":0,"global":False,"gateway_url":"wss://gateway.example.invalid","shards":1}
print("independent client facade fixture: 1/1")
PY
