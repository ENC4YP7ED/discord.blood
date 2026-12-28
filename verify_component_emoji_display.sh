#!/bin/sh
set -eu
cd "$(dirname "$0")"
root="$(pwd)"
BLOOD="${BLOOD:-blood}"
lab="$(mktemp -d)"
trap 'rm -rf -- "$lab"' EXIT HUP INT TERM
mkdir -p "$lab/discord/src" "$lab/component_emoji_display/src"
sed '/toolchain:/d' "$root/package.blood" > "$lab/discord/package.blood"
cp "$root"/src/*.blood "$lab/discord/src/"
cp "$root/examples/component_emoji_display/package.blood" "$lab/component_emoji_display/"
cp "$root/examples/component_emoji_display/src/main.blood" "$lab/component_emoji_display/src/"
cp "$root/examples/component_emoji_display/workspace.example.blood" "$lab/workspace.blood"
cd "$lab/component_emoji_display"
"$BLOOD" check
"$BLOOD" build --release component_emoji_display_consumer.main -o component-emoji-display
python3 "$root/tools/verify_component_emoji_display.py" --binary "$root/discord-blood" --consumer ./component-emoji-display
