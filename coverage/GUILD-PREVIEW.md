# Guild preview read metadata (v0.10.0 tranche)

Pinned [standard v10 OpenAPI](https://github.com/discord/discord-api-spec/blob/860a27080be053cf05dc1a7f810eec5e0631ef43/specs/openapi.json), Git blob 3f9d21be45ecb2cd913d2feb15717851c7d8097a. Typed GET request and synthetic projection for get_guild_preview (GuildPreviewResponse). Every required field is checked, including all five nullable text fields, two signed int32 count fields, unique array of 29 pinned GuildFeatures enum names, and emoji/sticker arrays. Nested EmojiResponse and GuildStickerResponse reuse validated type projections, including optional non-null PublicUser and index-aligned user presence. Nested sticker guild IDs must equal the preview's ID; duplicate child IDs and nested JSON keys are rejected. The facade must match the requested ID. Integers are checked against the pinned response schema, not extra semantic constraints such as count relationships; asset hashes and feature names remain opaque metadata and do not imply permission or feature access. Bound 64 KiB, depth 16, 128 entries per nested object/array using existing contract JSON gate; unknown fields are omitted. No media fetching, auth, actual guild/user lookup or mutation. Only authored synthetic data and explicit injected RestTransport; no real user data.

## Integration

The final integrated CLI includes this tested argument group:

```blood
        if args.len() == 1 && args[0] == "guild-preview-response" {
            let input = std.sys.Stdio.read_all_bytes(65536)?.to_str()?
            let response = parse_guild_preview(input)?
            std.sys.Stdio.write_out("${std.json.encode(response)}\n")?
        } else if args.len() == 2 && args[0] == "guild-preview-request" {
            let id = GuildSnowflake.parse(args[1]) ?? GuildSnowflake { decimal: "" }
            let route = guild_preview_request(id)
            std.sys.Stdio.write_out("${std.json.encode(route)}\n")?
        } else if args.len() == 1 && args[0] == "guild-preview-demo" {
            provide { MockGuildPreview } {
                let found = Client.new().guild_preview(GuildSnowflake { decimal: "42" })?
                std.sys.Stdio.write_out("${std.json.encode(found)}\n")?
            }
        } else if ...
```

Reproduce with Blood 0.0.23 + Clang 19.1.7 compiler, then `sh verify_guild_preview.sh` after building the release CLI. The script builds a separate external consumer of the public SDK that accepts only synthetic envelopes and invokes the client facade; no socket capability is granted. The consumer verifies requested ID via the client on every 200 fixture. No full schema or live coverage claim.

## Exact synthetic receipt

Base published v0.9.0 archive SHA256 373a8aed1d76897dca7a52dfd1360bd480eb4d5a57e688fea0ccef2f819f96a0. Blood check and zero lint findings; 56/56 VM and native suites (54 baseline + 2). Independent native process: preview decoder 6 exact, 48 invalid; newly built external consumer 6 exact, 50 negatives (48 invalid+identity mismatch+synthetic 403); request 4 exact, 6 refused; raw 5/5 malformed/oversize controls; synthetic facade demo 1/1 exact. Nested arrays, unique features, duplicate IDs, user projection and matching guild identity are included. No real endpoint calls.

The pinned OpenAPI enum is narrower than the pinned official guild documentation: for example, the documentation also lists `MORE_SOUNDBOARD` (guild.mdx blob cff86ba30f928e10ef5813f609aeea0e38b1f8ce). This conservative partial model currently refuses that value; do not infer exhaustive documented GuildFeatures coverage. The legacy strict projection remains unchanged; the additive [v0.22 passive display projection](GUILD-PREVIEW-DISPLAY.md) reconciles the pinned label inventories as provenance only and intentionally omits nested records. Complete Guild Preview response schema and feature semantics remain outside that narrower display view. Adapted reference metadata in this document is CC BY-SA 4.0, with attribution to Discord and its contributors; implementation and synthetic fixture code are MIT.
