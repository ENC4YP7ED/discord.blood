#!/bin/sh
set -eu
cd "$(dirname "$0")"
root="$(pwd)"
BLOOD="${BLOOD:-blood}"
lab="$(mktemp -d)"
trap 'rm -rf -- "$lab"' EXIT HUP INT TERM
mkdir -p "$lab/discord/src" "$lab/rest_contract/src"
sed '/toolchain:/d' "$root/package.blood" > "$lab/discord/package.blood"
cp "$root"/src/*.blood "$lab/discord/src/"
cp "$root/examples/rest_contract/package.blood" "$lab/rest_contract/"
cp "$root/examples/rest_contract/src/main.blood" "$lab/rest_contract/src/"
cp "$root/examples/rest_contract/workspace.example.blood" "$lab/workspace.blood"
cd "$lab/rest_contract"
"$BLOOD" check
"$BLOOD" build --release rest_contract.main -o rest-contract
python3 "$root/examples/rest_contract/test_consumer.py" ./rest-contract
