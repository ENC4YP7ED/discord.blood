#!/bin/sh
set -eu
cd "$(dirname "$0")"
root="$(pwd)"
BLOOD="${BLOOD:-blood}"
lab="$(mktemp -d)"
trap 'rm -rf -- "$lab"' EXIT HUP INT TERM
mkdir -p "$lab/discord/src" "$lab/soundboard/src"
sed '/toolchain:/d' "$root/package.blood" > "$lab/discord/package.blood"
cp "$root"/src/*.blood "$lab/discord/src/"
cp "$root/examples/soundboard/package.blood" "$lab/soundboard/"
cp "$root/examples/soundboard/src/main.blood" "$lab/soundboard/src/"
cp "$root/examples/soundboard/workspace.example.blood" "$lab/workspace.blood"
cd "$lab/soundboard"
"$BLOOD" check
"$BLOOD" build --release soundboard.main -o soundboard
python3 "$root/examples/soundboard/test_consumer.py" ./soundboard
