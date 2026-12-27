#!/bin/sh
set -eu
cd "$(dirname "$0")"
root="$(pwd)"
BLOOD="${BLOOD:-blood}"
lab="$(mktemp -d)"
trap 'rm -rf -- "$lab"' EXIT HUP INT TERM
mkdir -p "$lab/discord/src" "$lab/application_emojis/src"
sed '/toolchain:/d' "$root/package.blood" > "$lab/discord/package.blood"
cp "$root"/src/*.blood "$lab/discord/src/"
cp "$root/examples/application_emojis/package.blood" "$lab/application_emojis/"
cp "$root/examples/application_emojis/src/main.blood" "$lab/application_emojis/src/"
cp "$root/examples/application_emojis/workspace.example.blood" "$lab/workspace.blood"
cd "$lab/application_emojis"
"$BLOOD" check
"$BLOOD" build --release application_emojis.main -o application-emojis
python3 "$root/examples/application_emojis/test_consumer.py" ./application-emojis
