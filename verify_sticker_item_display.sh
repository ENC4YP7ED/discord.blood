#!/bin/sh
set -eu
cd "$(dirname "$0")"
root="$(pwd)"
BLOOD="${BLOOD:-blood}"
lab="$(mktemp -d)"
trap 'rm -rf -- "$lab"' EXIT HUP INT TERM
mkdir -p "$lab/discord/src" "$lab/sticker_item_display/src"
sed '/toolchain:/d' "$root/package.blood" > "$lab/discord/package.blood"
cp "$root"/src/*.blood "$lab/discord/src/"
cp "$root/examples/sticker_item_display/package.blood" "$lab/sticker_item_display/"
cp "$root/examples/sticker_item_display/src/main.blood" "$lab/sticker_item_display/src/"
cp "$root/examples/sticker_item_display/workspace.example.blood" "$lab/workspace.blood"
cd "$lab/sticker_item_display"
"$BLOOD" check
"$BLOOD" build --release sticker_item_display_consumer.main -o sticker-item-display
python3 "$root/tools/verify_sticker_item_display.py" --binary "$root/discord-blood" --consumer ./sticker-item-display
