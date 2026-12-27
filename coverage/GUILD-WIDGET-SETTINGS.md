# Guild widget settings, read-only (v0.5.0 tranche)

Pinned official reference: [Discord standard v10 OpenAPI](https://github.com/discord/discord-api-spec/blob/860a27080be053cf05dc1a7f810eec5e0631ef43/specs/openapi.json), SHA256 `151e5dccfa5e3d111fe869c8f13859f17366c40513e7322106357cf38765ead3`. The operation `get_guild_widget_settings` maps GET /guilds/{guild_id}/widget to the two-field WidgetSettingsResponse. Both enabled and channel_id are required, including explicit null for an unset channel. Typed decoder checks Boolean and canonical unsigned 64-bit decimal snowflake string or null. Unknown fields are allowed and omitted from projection; parsing bounds are 64KiB and depth 16, strict surrogate rejection. Duplicate known keys rejected in independent raw fixture controls.

This is the settings route, not the public widget JSON/image, and not a settings mutation. Client.guild_widget_settings uses a separately supplied transport; no concrete authentication or permission-bearing transport is included. The mock provider uses only synthetic IDs. Non-200 outcomes reuse the existing REST classification; no direct network or credential-bearing account/guild operations have been tested. Official docs and server permission requirements remain authoritative. The full API response and live gates are separate.

## Replay

The typed body and request diagnostics and explicit synthetic facade are integrated: `guild-widget-response`, `guild-widget-request <synthetic-id>` and `guild-widget-demo`. The request diagnostic only emits JSON. Run `python3 tools/verify_guild_widget_settings.py --binary ./discord-blood` after the native release build, or `./verify_release.sh`.

## Exact synthetic evidence

Base: final v0.4.0 source archive SHA256 2958c063804d8e203270d3228f6ee94b2d78fda9441cbe3eace340c4d2be1efe (published commit 83817aaac5106b2b6ce71a6c14230e5326789338). Blood 0.0.23; Clang 19.1.7. Check and zero lint findings; 29/29 VM and native suites (26 baseline plus 3 added). Independent request fixtures 5/5 exact, 12/12 invalid. Response 13/13 exact, 27/27 invalid schema, 5/5 malformed/oversize controls. The authored external-process facade result matched 1/1 expected JSON. Native facade tests also confirm invalid ID, unsupported version, synthetic missing access and malformed response. No authenticated tests or fresh-live claims.

The component test totals predate full v0.5.0 integration.
