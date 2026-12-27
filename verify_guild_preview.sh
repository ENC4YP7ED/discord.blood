#!/bin/sh
set -eu
cd "$(dirname "$0")"
root="$(pwd)"
BLOOD="${BLOOD:-blood}"
lab="$(mktemp -d)"
trap 'rm -rf -- "$lab"' EXIT HUP INT TERM
mkdir -p "$lab/discord/src" "$lab/guild_preview/src"
sed '/toolchain:/d' "$root/package.blood" > "$lab/discord/package.blood"
cp "$root"/src/*.blood "$lab/discord/src/"
cp "$root/examples/guild_preview/package.blood" "$lab/guild_preview/"
cp "$root/examples/guild_preview/src/main.blood" "$lab/guild_preview/src/"
cp "$root/examples/guild_preview/workspace.example.blood" "$lab/workspace.blood"
cd "$lab/guild_preview"
"$BLOOD" check
"$BLOOD" build --release guild_preview_consumer.main -o guild-preview
python3 "$root/tools/verify_guild_preview.py" --binary "$root/discord-blood" --consumer ./guild-preview
