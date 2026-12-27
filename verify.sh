#!/bin/sh
set -eu
cd "$(dirname "$0")"
BLOOD="${BLOOD:-blood}"
"$BLOOD" --version
"$BLOOD" check
"$BLOOD" lint
"$BLOOD" test --engine vm
"$BLOOD" test --engine native
"$BLOOD" build --release -o guild-sdk
python3 test_loopback.py
