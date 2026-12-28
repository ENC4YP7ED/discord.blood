#!/bin/sh
set -eu
cd "$(dirname "$0")"
root="$(pwd)"
BLOOD="${BLOOD:-blood}"
lab="$(mktemp -d)"
trap 'rm -rf -- "$lab"' EXIT HUP INT TERM
mkdir -p "$lab/discord/src" "$lab/rich_embed_text_display/src"
sed '/toolchain:/d' "$root/package.blood" > "$lab/discord/package.blood"
cp "$root"/src/*.blood "$lab/discord/src/"
cp "$root/examples/rich_embed_text_display/package.blood" "$lab/rich_embed_text_display/"
cp "$root/examples/rich_embed_text_display/src/main.blood" "$lab/rich_embed_text_display/src/"
cp "$root/examples/rich_embed_text_display/workspace.example.blood" "$lab/workspace.blood"
cd "$lab/rich_embed_text_display"
"$BLOOD" check
"$BLOOD" build --release rich_embed_text_display_consumer.main -o rich-embed-text-display
python3 "$root/tools/verify_rich_embed_text_display.py" --binary "$root/discord-blood" --consumer ./rich-embed-text-display
