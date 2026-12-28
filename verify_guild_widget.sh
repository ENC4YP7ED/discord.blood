#!/bin/sh
set -eu
cd "$(dirname "$0")"
root="$(pwd)"
BLOOD="${BLOOD:-blood}"
lab="$(mktemp -d)"
trap 'rm -rf -- "$lab"' EXIT HUP INT TERM
mkdir -p "$lab/discord/src" "$lab/guild_widget/src"
sed '/toolchain:/d' "$root/package.blood" > "$lab/discord/package.blood"
cp "$root"/src/*.blood "$lab/discord/src/"
cp "$root/examples/guild_widget/package.blood" "$lab/guild_widget/"
cp "$root/examples/guild_widget/src/main.blood" "$lab/guild_widget/src/"
cp "$root/examples/guild_widget/workspace.example.blood" "$lab/workspace.blood"
cd "$lab/guild_widget"
"$BLOOD" check
"$BLOOD" build --release guild_widget_consumer.main -o guild-widget
python3 "$root/examples/guild_widget/test_consumer.py" ./guild-widget
