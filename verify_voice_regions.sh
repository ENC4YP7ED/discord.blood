#!/bin/sh
set -eu
cd "$(dirname "$0")"
root="$(pwd)"
BLOOD="${BLOOD:-blood}"
lab="$(mktemp -d)"
trap 'rm -rf -- "$lab"' EXIT HUP INT TERM
mkdir -p "$lab/discord/src" "$lab/voice_regions/src"
sed '/toolchain:/d' "$root/package.blood" > "$lab/discord/package.blood"
cp "$root"/src/*.blood "$lab/discord/src/"
cp "$root/examples/voice_regions/package.blood" "$lab/voice_regions/"
cp "$root/examples/voice_regions/src/main.blood" "$lab/voice_regions/src/"
cp "$root/examples/voice_regions/workspace.example.blood" "$lab/workspace.blood"
cd "$lab/voice_regions"
"$BLOOD" check
"$BLOOD" build --release voice_regions.main -o voice-regions
python3 "$root/examples/voice_regions/test_consumer.py" ./voice-regions
