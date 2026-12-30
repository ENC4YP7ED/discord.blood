#!/bin/sh
# A dependency cannot grant std.sys.Host. Build the fixture as a separate
# program root, keeping the importable package free of command-line I/O.
set -eu
cd "$(dirname "$0")"
root="$(pwd)"
tmp="$(mktemp -d)"
trap 'rm -r -- "$tmp"' EXIT
mkdir "$tmp/src"
cp "$root"/src/*.blood "$tmp/src/"
cp "$root/demo/main.blood" "$tmp/src/main.blood"
sed '/^    src:/a\    entry: "discord.main"' "$root/package.blood" > "$tmp/package.blood"
cd "$tmp"
blood="${BLOOD:-blood}"
"$blood" check
"$blood" lint
"$blood" build --release -o "$root/discord-blood"
