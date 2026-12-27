# Guild read settings (v0.6.0 tranche)

Pinned official reference: [Discord standard v10 OpenAPI](https://github.com/discord/discord-api-spec/blob/860a27080be053cf05dc1a7f810eec5e0631ef43/specs/openapi.json), exact Git blob 3f9d21be45ecb2cd913d2feb15717851c7d8097a. The two operation IDs are get_guild_vanity_url and get_guild_welcome_screen. Models are original typed projections of VanityURLResponse, VanityURLErrorResponse, GuildWelcomeScreenResponse and GuildWelcomeScreenChannelResponse, under the existing project/source attribution terms.

- GET /guilds/{guild_id}/vanity-url: required nullable string code, required signed int32 uses, optional nullable error object requiring string message and signed int32 code. An explicit error_present flag distinguishes absent versus null.
- GET /guilds/{guild_id}/welcome-screen: required nullable string description; required array of objects, each requiring a canonical decimal unsigned 64-bit channel_id, string description, nullable canonical decimal emoji_id and nullable string emoji_name.

Signed int32 wire values use integer representations, not floats. The parsers bound payload input to 64 KiB, nesting to 16, reject unpaired surrogates, and project away unknown fields. The pinned **response** schemas do not specify a maxItems bound for welcome_channels or prose-level constraints. This project does not claim semantic validation of user-visible descriptions, vanity code availability, guild membership, permissions, or real account data. The SDK only talks to an explicitly injected RestTransport; all fixtures are synthetic and neither facade mutates state nor sends network traffic. Non-200 outcomes reuse the existing REST classification. These are partial/mock verified route increments, not full production or live verification.

## Replay

The tested diagnostics are integrated: `guild-vanity-request`, `guild-vanity-response`, `guild-vanity-demo`, and the corresponding `guild-welcome-*` modes. All use synthetic fixtures or format requests only. Run `python3 tools/verify_guild_read_settings.py --binary ./discord-blood`.

The integrated version also applies the shared duplicate-key and width validator: reject duplicate object members, including unknown nested members; require objects and arrays to contain at most 128 entries. This conservative SDK bound is not an upstream pinned schema maximum. Independent integration adds three refusal controls.

## Exact synthetic evidence

Base: published v0.5.0 source archive SHA256 c6a3456c0c9ba684046579a7ad28938a86ed4f33c2413d615f2f66db375afafa (public main f1dae77c646b341afd9476f9d657bba1660f4c85). Blood 0.0.23; Clang 19.1.7. Check and zero lint findings; 35/35 VM and native suites (32 baseline plus 3 added). Independent request fixtures 6/6 exact and 20/20 refused; vanity 18/18 exact and 20/20 invalid rejected; welcome 6/6 exact and 38/38 invalid rejected; raw malformed/oversize controls 8/8; synthetic public client facades 2/2. No live endpoint requests.
