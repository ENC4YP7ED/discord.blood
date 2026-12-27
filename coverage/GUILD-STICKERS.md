# Sticker read metadata (v0.9.0 tranche)

Pinned [standard v10 OpenAPI](https://github.com/discord/discord-api-spec/blob/860a27080be053cf05dc1a7f810eec5e0631ef43/specs/openapi.json), Git blob 3f9d21be45ecb2cd913d2feb15717851c7d8097a. Typed GET requests and synthetic projections for list_guild_stickers, get_guild_sticker and get_sticker. The guild model checks exactly type 2, required canonical uint64 decimal id/guild_id, string name/tags, nullable format_type (codes 1..4), nullable description, and strict Boolean available. Optional UserResponse is non-null if present with existing nested public field validators and optional-nullable presence flags. Generic lookup dispatches on exact integer type 1 or 2 and reuses StandardStickerResponse validation with its own pack_id; its two typed branches are mutually exclusive. List projections align user presence by index; reject wrong guild and duplicate IDs. Single-guild lookup rejects wrong guild or sticker ID; generic lookup rejects wrong sticker ID. The JSON gate rejects duplicate keys, bounds 64 KiB, depth 16 and arrays/objects to 128 entries; unknown fields are projected away. No semantic name or tag validation, no media retrieval, rights interpretation, credentials, actual guild/user lookups, purchases, uploads or mutations. Explicit injected RestTransport only; fixture data is authored synthetic. Partial local coverage only.

## Replay

The typed diagnostics are integrated: `guild-sticker-request`, `guild-sticker-response`, `guild-sticker-demo`, corresponding `guild-stickers-*` modes and generic `sticker-*` modes. These emit synthetic request or response data only. Reproduce using the pinned Blood 0.0.23 + Clang 19.1.7 compiler and `python3 tools/verify_guild_stickers.py --binary ./discord-blood`.

## Exact synthetic receipt

Base published v0.8.0 archive SHA256 45ab30363c6725659cb9b6043cf82d57574e23a8c5c48bb4dc2e21c7c09f0c1a (main e3769f74c48591e18889508cdaee588aa752995e). Blood check and zero lint findings; 51/51 VM and native suites (49 baseline + 2). Independent native process: guild single 8 exact, generic variants 15 exact, both guild/generic 40 invalid each, generic standard 13 invalid; lists 2 exact, 6 invalid including wrong guild, duplicate IDs and excessive entries; requests 9 exact, 24 refused; raw 5/5 malformed controls including duplicate nested keys; synthetic facade 3/3. Native tests confirm returned-ID mismatch, guild mismatch and generic type routing. No actual endpoint calls.

These component totals predate integrated v0.9.0 replay.
