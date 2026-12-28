#!/bin/sh
set -eu
cd "$(dirname "$0")"
root="$(pwd)"
BLOOD="${BLOOD:-blood}"
lab="$(mktemp -d)"
trap 'rm -rf -- "$lab"' EXIT HUP INT TERM
mkdir -p "$lab/discord/src" "$lab/guild_channel_details/src"
sed '/toolchain:/d' "$root/package.blood" > "$lab/discord/package.blood"
cp "$root"/src/*.blood "$lab/discord/src/"
cp "$root/examples/guild_channel_details/package.blood" "$lab/guild_channel_details/"
cp "$root/examples/guild_channel_details/src/main.blood" "$lab/guild_channel_details/src/"
cp "$root/examples/guild_channel_details/workspace.example.blood" "$lab/workspace.blood"
cd "$lab/guild_channel_details"
"$BLOOD" check
"$BLOOD" build --release guild_channel_details_consumer.main -o guild-channel-details
python3 "$root/tools/verify_guild_channel_details.py" --binary "$root/discord-blood" --consumer ./guild-channel-details
