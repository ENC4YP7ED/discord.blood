#!/bin/sh
set -eu
cd "$(dirname "$0")"
root="$(pwd)"
BLOOD="${BLOOD:-blood}"
lab="$(mktemp -d)"
trap 'rm -rf -- "$lab"' EXIT HUP INT TERM
mkdir -p "$lab/discord/src" "$lab/read_metadata/src"
sed '/toolchain:/d' "$root/package.blood" > "$lab/discord/package.blood"
cp "$root"/src/*.blood "$lab/discord/src/"
cp "$root/examples/read_metadata/package.blood" "$lab/read_metadata/"
cp "$root/examples/read_metadata/src/main.blood" "$lab/read_metadata/src/"
cp "$root/examples/read_metadata/workspace.example.blood" "$lab/workspace.blood"
cd "$lab/read_metadata"
"$BLOOD" check
"$BLOOD" build --release read_metadata.main -o read-metadata
python3 "$root/examples/read_metadata/test_consumer.py" ./read-metadata
