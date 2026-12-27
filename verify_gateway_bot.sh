#!/bin/sh
set -eu
cd "$(dirname "$0")"
root="$(pwd)"
BLOOD="${BLOOD:-blood}"
lab="$(mktemp -d)"
trap 'rm -rf -- "$lab"' EXIT HUP INT TERM
mkdir -p "$lab/discord/src" "$lab/gateway_bot/src"
sed '/toolchain:/d' "$root/package.blood" > "$lab/discord/package.blood"
cp "$root"/src/*.blood "$lab/discord/src/"
cp "$root/examples/gateway_bot/package.blood" "$lab/gateway_bot/"
cp "$root/examples/gateway_bot/src/main.blood" "$lab/gateway_bot/src/"
cp "$root/examples/gateway_bot/workspace.example.blood" "$lab/workspace.blood"
cd "$lab/gateway_bot"
"$BLOOD" check
"$BLOOD" build --release gateway_bot.main -o gateway-bot
python3 "$root/examples/gateway_bot/test_consumer.py" ./gateway-bot

