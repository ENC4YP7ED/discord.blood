#!/bin/sh
set -eu
cd "$(dirname "$0")"
root="$(pwd)"
BLOOD="${BLOOD:-blood}"
lab="$(mktemp -d)"
trap 'rm -rf -- "$lab"' EXIT HUP INT TERM
mkdir -p "$lab/discord/src" "$lab/command_options/src"
sed '/toolchain:/d' "$root/package.blood" > "$lab/discord/package.blood"
cp "$root"/src/*.blood "$lab/discord/src/"
cp "$root/examples/command_options/package.blood" "$lab/command_options/"
cp "$root/examples/command_options/src/main.blood" "$lab/command_options/src/"
cp "$root/examples/command_options/workspace.example.blood" "$lab/workspace.blood"
cd "$lab/command_options"
"$BLOOD" check
"$BLOOD" build --release command_options_consumer.main -o command-options
python3 "$root/examples/command_options/test_consumer.py" ./command-options
