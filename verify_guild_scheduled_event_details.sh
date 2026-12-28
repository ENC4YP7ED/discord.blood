#!/bin/sh
set -eu
cd "$(dirname "$0")"
root="$(pwd)"
BLOOD="${BLOOD:-blood}"
lab="$(mktemp -d)"
trap 'rm -rf -- "$lab"' EXIT HUP INT TERM
mkdir -p "$lab/discord/src" "$lab/event_details/src"
sed '/toolchain:/d' "$root/package.blood" > "$lab/discord/package.blood"
cp "$root"/src/*.blood "$lab/discord/src/"
cp "$root/examples/event_details/package.blood" "$lab/event_details/"
cp "$root/examples/event_details/src/main.blood" "$lab/event_details/src/"
cp "$root/examples/event_details/workspace.example.blood" "$lab/workspace.blood"
cd "$lab/event_details"
"$BLOOD" check
"$BLOOD" build --release event_details_consumer.main -o event-details
python3 "$root/examples/event_details/test_consumer.py" ./event-details
