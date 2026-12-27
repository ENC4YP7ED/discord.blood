#!/bin/sh
set -eu
cd "$(dirname "$0")"
./verify.sh
python3 tests/test_https.py
