#!/bin/sh
set -eu
cd "$(dirname "$0")"
root="$(pwd)"
BLOOD="${BLOOD:-blood}"
lab="$(mktemp -d)"
trap 'rm -rf -- "$lab"' EXIT HUP INT TERM
mkdir -p "$lab/discord/src" "$lab/display_localizations/src"
sed '/toolchain:/d' "$root/package.blood" > "$lab/discord/package.blood"
cp "$root"/src/*.blood "$lab/discord/src/"
cp "$root/examples/display_localizations/package.blood" "$lab/display_localizations/"
cp "$root/examples/display_localizations/src/main.blood" "$lab/display_localizations/src/"
cp "$root/examples/display_localizations/workspace.example.blood" "$lab/workspace.blood"
cd "$lab/display_localizations"
"$BLOOD" check
"$BLOOD" build --release display_localizations_consumer.main -o display-localizations
python3 "$root/tools/verify_display_localizations.py" --binary "$root/discord-blood" --consumer ./display-localizations
