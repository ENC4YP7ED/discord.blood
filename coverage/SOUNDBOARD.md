# Soundboard metadata (v0.10.0 tranche)

Read-only typed `get_soundboard_default_sounds`, `list_guild_soundboard_sounds`, and `get_guild_soundboard_sound` requests and success projections. Reference: [pinned REST spec](https://github.com/discord/discord-api-spec/blob/860a27080be053cf05dc1a7f810eec5e0631ef43/specs/openapi.json), SoundboardSoundResponse and ListGuildSoundboardSoundsResponse; [pinned soundboard documentation](https://github.com/discord/discord-api-docs/blob/391bea74b9b5850901ccc1c61443f7adf31ce5d1/developers/resources/soundboard.mdx), blob `6f008d29d46a895f7ccac10065b897b494fd90ed`.

The model exposes all eight fields, with required nullable emoji metadata, optional non-null canonical guild ID and creator public User projection, Boolean availability and a finite represented double volume in [0,1]. It preserves absent creator and nested User presence. Unknown fields are omitted. Guild responses do not invent an omitted guild ID; present IDs must match the requested guild. Default lists conservatively reject guild-associated metadata. The default array is non-null and distinct from the required non-null guild items wrapper. Duplicates, 128-element bounds, depth 16, 64 KiB and surrogate handling use the shared bounded validation policy. Double precision uses Blood's f64 JSON decoder; exact mathematical decimal range below representable precision is not claimed. No inference of ownership, permission, voice state, access, audio retrieval/playback or mutation.

## Component verification

Based on exact published v0.9.0 archive SHA256 373a8aed1d76897dca7a52dfd1360bd480eb4d5a57e688fea0ccef2f819f96a0.
Blood 0.0.23 / Clang 19.1.7: check OK, zero lint, 58/58 VM and native (54 baseline + 4). Independently compiled Blood consumer: request 13/13 exact and 48/48 invalid; single 18/18 exact and 43/43 invalid; default array 4/4 exact and 8/8 invalid; guild wrapper 5/5 exact and 11/11 invalid; raw 8/8; injected facades 13/13 exact. Reproduce `sh verify_soundboard.sh`. Component tests precede final combined replay. No network, credentials, actual identities, media or mutation. These three routes count as partial/mock only.

Documentation-derived adaptations from Discord and contributors' pinned soundboard reference are CC BY-SA 4.0; original independently authored implementation and fixtures are MIT. See NOTICE.md.
