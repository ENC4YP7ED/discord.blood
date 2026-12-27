#!/bin/sh
set -eu
cd "$(dirname "$0")"
root="$(pwd)"
BLOOD="${BLOOD:-blood}"
lab="$(mktemp -d)"
trap 'rm -rf -- "$lab"' EXIT HUP INT TERM
mkdir -p "$lab/discord/src" "$lab/sticker_packs/src"
sed '/toolchain:/d' "$root/package.blood" > "$lab/discord/package.blood"
cp "$root"/src/*.blood "$lab/discord/src/"
cp "$root/examples/sticker_packs/package.blood" "$lab/sticker_packs/"
cp "$root/examples/sticker_packs/src/main.blood" "$lab/sticker_packs/src/"
cp "$root/examples/sticker_packs/workspace.example.blood" "$lab/workspace.blood"
cd "$lab/sticker_packs"
"$BLOOD" check
"$BLOOD" build --release sticker_packs.main -o sticker-packs
python3 "$root/examples/sticker_packs/test_consumer.py" ./sticker-packs
