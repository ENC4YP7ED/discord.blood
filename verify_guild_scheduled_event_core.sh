#!/bin/sh
set -eu
cd "$(dirname "$0")"
root="$(pwd)"
BLOOD="${BLOOD:-blood}"
lab="$(mktemp -d)"
trap 'rm -rf -- "$lab"' EXIT HUP INT TERM
mkdir -p "$lab/discord/src" "$lab/event_core/src"
sed '/toolchain:/d' "$root/package.blood" > "$lab/discord/package.blood"
cp "$root"/src/*.blood "$lab/discord/src/"
cp "$root/examples/event_core/package.blood" "$lab/event_core/"
cp "$root/examples/event_core/src/main.blood" "$lab/event_core/src/"
cp "$root/examples/event_core/workspace.example.blood" "$lab/workspace.blood"
cd "$lab/event_core"
"$BLOOD" check
"$BLOOD" build --release event_core_consumer.main -o event-core
python3 "$root/examples/event_core/test_consumer.py" ./event-core
