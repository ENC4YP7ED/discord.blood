#!/bin/sh
set -eu
if [ "$#" -gt 1 ]; then echo "usage: $0 [new-absolute-consumer-path]" >&2; exit 64; fi
if [ "$#" -eq 1 ]; then case "$1" in /*) ;; *) echo "absolute output path required" >&2; exit 64;; esac; fi
cd "$(dirname "$0")"
root="$(pwd)"
BLOOD="${BLOOD:-blood}"
lab="$(mktemp -d)"
trap 'rm -rf -- "$lab"' EXIT HUP INT TERM
mkdir -p "$lab/discord/src" "$lab/public_gateway/src"
sed '/toolchain:/d' "$root/package.blood" > "$lab/discord/package.blood"
cp "$root"/src/*.blood "$lab/discord/src/"
cp "$root/examples/public_gateway/package.blood" "$lab/public_gateway/"
cp "$root/examples/public_gateway/src/main.blood" "$lab/public_gateway/src/"
cp "$root/examples/public_gateway/workspace.example.blood" "$lab/workspace.blood"
cd "$lab/public_gateway"
"$BLOOD" check
"$BLOOD" build --release public_gateway.main -o public-gateway
python3 "$root/examples/public_gateway/test_consumer.py" ./public-gateway

# Optionally retain the verified binary. Refuse to overwrite any existing file.
if [ "$#" -eq 1 ]; then
    python3 - "$1" <<'PY_OUT'
import os, shutil, sys
with open("public-gateway", "rb") as src, open(sys.argv[1], "xb") as dst:
    shutil.copyfileobj(src, dst)
    os.fchmod(dst.fileno(), 0o700)
PY_OUT
fi
