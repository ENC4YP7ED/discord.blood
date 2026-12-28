#!/bin/sh
set -eu
cd "$(dirname "$0")"
root="$(pwd)"
BLOOD="${BLOOD:-blood}"
lab="$(mktemp -d)"
trap 'rm -rf -- "$lab"' EXIT HUP INT TERM
mkdir -p "$lab/discord/src" "$lab/guild_onboarding/src"
sed '/toolchain:/d' "$root/package.blood" > "$lab/discord/package.blood"
cp "$root"/src/*.blood "$lab/discord/src/"
cp "$root/examples/guild_onboarding/package.blood" "$lab/guild_onboarding/"
cp "$root/examples/guild_onboarding/src/main.blood" "$lab/guild_onboarding/src/"
cp "$root/examples/guild_onboarding/workspace.example.blood" "$lab/workspace.blood"
cd "$lab/guild_onboarding"
"$BLOOD" check
"$BLOOD" build --release guild_onboarding_consumer.main -o guild-onboarding
python3 "$root/tools/verify_guild_onboarding.py" --binary "$root/discord-blood" --consumer ./guild-onboarding
