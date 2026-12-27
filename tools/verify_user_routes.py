#!/usr/bin/env python3
"""Verify the synthetic user-routes-demo binary against the pinned ledger."""
import argparse
import json
from pathlib import Path
import subprocess


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--binary", type=Path, required=True)
    parser.add_argument("--manifest", type=Path, default=Path("coverage/rest-v10.json"))
    args = parser.parse_args()
    inventory = json.loads(args.manifest.read_text(encoding="utf-8"))
    by_route = {(row["method"], row["path"]): row["operation_id"] for row in inventory["operations"]}
    expected = (
        f"{by_route[('GET', '/users/@me')]} GET /api/v10/users/@me\n"
        f"{by_route[('GET', '/users/{user_id}')]} GET /api/v10/users/42\n"
    ).encode()
    assert expected == b"get_my_user GET /api/v10/users/@me\nget_user GET /api/v10/users/42\n"
    result = subprocess.run([str(args.binary.resolve()), "user-routes-demo"],
                            capture_output=True, timeout=5, check=True)
    assert result.stderr == b"", result.stderr
    assert result.stdout == expected, (result.stdout, expected)
    print("independent typed user route demonstration: 2/2 exact REST request routes; no remote transport")


if __name__ == "__main__":
    main()
