#!/bin/sh
set -eu
cd "$(dirname "$0")"
root="$(pwd)"
BLOOD="${BLOOD:-blood}"
lab="$(mktemp -d)"
trap 'rm -rf -- "$lab"' EXIT HUP INT TERM
mkdir -p "$lab/discord/src" "$lab/guild_invite_display/src"
sed '/toolchain:/d' "$root/package.blood" > "$lab/discord/package.blood"
cp "$root"/src/*.blood "$lab/discord/src/"
cp "$root/examples/guild_invite_display/package.blood" "$lab/guild_invite_display/"
cp "$root/examples/guild_invite_display/src/main.blood" "$lab/guild_invite_display/src/"
cp "$root/examples/guild_invite_display/workspace.example.blood" "$lab/workspace.blood"
cd "$lab/guild_invite_display"
"$BLOOD" check
"$BLOOD" build --release guild_invite_display_consumer.main -o guild-invite-display
python3 "$root/tools/verify_guild_invite_display.py" --binary "$root/discord-blood" --consumer ./guild-invite-display
