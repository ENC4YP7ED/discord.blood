#!/bin/sh
set -eu
cd "$(dirname "$0")"
root="$(pwd)"
BLOOD="${BLOOD:-blood}"
lab="$(mktemp -d)"
trap 'rm -rf -- "$lab"' EXIT HUP INT TERM
mkdir -p "$lab/discord/src" "$lab/consumer/src"
sed '/toolchain:/d' "$root/package.blood" > "$lab/discord/package.blood"
cp "$root"/src/*.blood "$lab/discord/src/"
cp "$root/examples/consumer/package.blood" "$lab/consumer/"
cp "$root/examples/consumer/src/main.blood" "$lab/consumer/src/"
cp "$root/examples/consumer/workspace.example.blood" "$lab/workspace.blood"
cd "$lab/consumer"
"$BLOOD" check
"$BLOOD" build --release consumer.main -o consumer
python3 - <<'PY'
import json, subprocess
result=json.loads(subprocess.check_output(["./consumer"]))
assert result=={"kind":"ok","code":0,"retry_after_ms":0,"global":False,"gateway_url":"wss://gateway.example.invalid","shards":1}
print("external Blood package consumer: 1/1")
PY
