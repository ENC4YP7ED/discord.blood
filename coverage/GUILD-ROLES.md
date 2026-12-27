# Guild role response metadata (v0.7.0 tranche)

Pinned [standard v10 OpenAPI](https://github.com/discord/discord-api-spec/blob/860a27080be053cf05dc1a7f810eec5e0631ef43/specs/openapi.json), Git blob 3f9d21be45ecb2cd913d2feb15717851c7d8097a. Implements typed request constructors and synthetic response projections for list_guild_roles and get_guild_role, using GuildRoleResponse, GuildRoleColorsResponse and GuildRoleTagsResponse.

All required fields are checked, including icon/unicode_emoji nullability and nested required primary/secondary/tertiary colors. Integers use signed int32 wire values per pinned response schemas, not request-side RGB constraints. The permissions string is opaque decimal metadata; no bit parsing, authority calculations or changes. Canonical decimal snowflakes are bounded to unsigned 64-bit. Optional non-null tags object is distinguishable from absent tags. Optional non-null ID fields are typed nullable in the projection only to represent absence; null on input is rejected. Null-only premium_subscriber, available_for_purchase and guild_connections tags use explicit presence booleans. List projections align tag_presence entries by index. The single-role client rejects a returned role ID different from the requested ID. The list decoder rejects duplicate IDs and repeated JSON keys, bounds input to 64 KiB, depth 16 and each object/array to 128 elements using the existing contract JSON gate; large real lists therefore remain unsupported. Unknown fields are projected away. No production authorization, guild membership, rank or permission semantics are claimed. No real network, tokens, lookup or mutation.

## Replay

The typed diagnostics are integrated: `guild-role-request`, `guild-role-response`, `guild-role-demo` and corresponding `guild-roles-*` modes. These emit synthetic request or response data only. Reproduce using the pinned Blood 0.0.23 + Clang 19.1.7 compiler and `python3 tools/verify_guild_roles.py --binary ./discord-blood`.

## Exact synthetic receipt

Base published v0.6.0 archive SHA256 f9ba013810142857a78547af2e9d1ba2e4b7120a244ae0838c0d4aef3ae65895 (main 65384b40689ae54518be49b7149a543e1b37f113). Blood check and zero lint findings; 40/40 VM and 40/40 native suites (38 baseline + 2). Independent native process: single role 8/8 exact, 49/49 invalid; list 2/2 exact, 4/4 invalid including duplicate role IDs; request 6/6 exact, 18/18 refused; raw 6/6 malformed controls including duplicate nested keys; synthetic facade 2/2. Native tests confirm returned-ID mismatch, denied transport and invalid ID. Neither endpoint has full schema/live verification.

These component totals predate integrated v0.7.0 replay.
