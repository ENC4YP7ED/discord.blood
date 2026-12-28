#!/bin/sh
set -eu
cd "$(dirname "$0")"
root="$(pwd)"
BLOOD="${BLOOD:-blood}"
lab="$(mktemp -d)"
trap 'rm -rf -- "$lab"' EXIT HUP INT TERM
mkdir -p "$lab/discord/src" "$lab/guild_widget_png/src"
sed '/toolchain:/d' "$root/package.blood" > "$lab/discord/package.blood"
cp "$root"/src/*.blood "$lab/discord/src/"
cp "$root/examples/guild_widget_png/package.blood" "$lab/guild_widget_png/"
cp "$root/examples/guild_widget_png/src/main.blood" "$lab/guild_widget_png/src/"
cp "$root/examples/guild_widget_png/workspace.example.blood" "$lab/workspace.blood"
cd "$lab/guild_widget_png"
"$BLOOD" check
"$BLOOD" build --release guild_widget_png_consumer.main -o guild-widget-png
python3 "$root/tools/verify_guild_widget_png.py" --binary "$root/discord-blood" --consumer ./guild-widget-png
