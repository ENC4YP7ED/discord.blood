#!/bin/sh
set -eu
cd "$(dirname "$0")"
root="$(pwd)"
BLOOD="${BLOOD:-blood}"
lab="$(mktemp -d)"
trap 'rm -rf -- "$lab"' EXIT HUP INT TERM
mkdir -p "$lab/discord/src" "$lab/guild_channel_core/src"
sed '/toolchain:/d' "$root/package.blood" > "$lab/discord/package.blood"
cp "$root"/src/*.blood "$lab/discord/src/"
cp "$root/examples/guild_channel_core/package.blood" "$lab/guild_channel_core/"
cp "$root/examples/guild_channel_core/src/main.blood" "$lab/guild_channel_core/src/"
cp "$root/examples/guild_channel_core/workspace.example.blood" "$lab/workspace.blood"
cd "$lab/guild_channel_core"
"$BLOOD" check
"$BLOOD" build --release guild_channel_core_consumer.main -o guild-channel-core
python3 "$root/tools/verify_guild_channel_core.py" --binary "$root/discord-blood" --consumer ./guild-channel-core
