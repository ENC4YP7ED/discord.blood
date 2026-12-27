# Guild emoji read metadata (v0.8.0 tranche)

Pinned [standard v10 OpenAPI](https://github.com/discord/discord-api-spec/blob/860a27080be053cf05dc1a7f810eec5e0631ef43/specs/openapi.json), Git blob 3f9d21be45ecb2cd913d2feb15717851c7d8097a. Typed GET requests and synthetic projections for list_guild_emojis and get_guild_emoji, using EmojiResponse. Required canonical uint64 decimal id, string name, roles array of canonical snowflakes, and four strict Boolean fields are validated. The optional UserResponse is non-null if present, with all previously modeled nested user fields and distinct optional-nullable field presence flags. No private information is used. UserResponse is an independent typed projection; unknown fields are dropped, not forwarded. List projection preserves null versus empty list; user presence records align by index. The model rejects duplicate emoji IDs, duplicate role IDs and repeated JSON keys, bounds input to 64 KiB, depth 16, and arrays/objects to 128 entries via the existing JSON contract gate. The single client rejects mismatched returned IDs. No semantic name validation, actual endpoint access, asset fetching, upload, mutation, credential use, or production auth claims. All fixture data is synthetic; an explicit injected RestTransport is required by the client.

## Replay

The typed diagnostics are integrated: `guild-emoji-request`, `guild-emoji-response`, `guild-emoji-demo` and corresponding `guild-emojis-*` modes. These emit synthetic request or response data only. Reproduce using the pinned Blood 0.0.23 + Clang 19.1.7 compiler and `python3 tools/verify_guild_emojis.py --binary ./discord-blood`.

## Exact synthetic receipt

Base published v0.7.0 archive SHA256 dd5e550d33027cce4d7e05007b312303a97fad6fcfbd02e6974475c79a82a754 (main bb83318f642300c27cbed9061c7bb67d0278c06a). Blood check and zero lint findings; 46/46 VM and 46/46 native suites (43 baseline + 3). Independent native process: single emoji 6/6 exact, 36/36 invalid; list 3/3 exact, 4/4 invalid including duplicate emoji IDs and excessive entries; request 6/6 exact, 18/18 refused; raw 5/5 malformed controls including duplicate nested keys; synthetic facade 2/2. Native tests confirm returned-ID mismatch, denied transport, invalid ID and nested public user projection. Partial local coverage only.

These component totals predate integrated v0.8.0 replay.
