# Guild Onboarding read metadata (v0.11.0 tranche)

Pinned [standard v10 OpenAPI](https://github.com/discord/discord-api-spec/blob/860a27080be053cf05dc1a7f810eec5e0631ef43/specs/openapi.json), Git blob 3f9d21be45ecb2cd913d2feb15717851c7d8097a, and [Guild Onboarding official documentation](https://github.com/discord/discord-api-docs/blob/391bea74b9b5850901ccc1c61443f7adf31ce5d1/developers/resources/guild.mdx#guild-onboarding-object), Git blob cff86ba30f928e10ef5813f609aeea0e38b1f8ce. Original typed GET request and projection for get_guilds_onboarding (UserGuildOnboardingResponse, OnboardingPromptResponse, OnboardingPromptOptionResponse and SettingsEmojiResponse). All five top-level and seven prompt fields are required; mode/type enum integers 0/1 only. Prompt/option IDs canonical unsigned 64-bit decimal snowflakes, unique prompt IDs and unique option IDs across all prompts; separate default_channel_ids/role_ids/channel_ids arrays reject duplicates. Guild identity must match requested ID.

Pinned schema requires non-null description and emoji object (including animated) for every option; pinned official docs describe required nullable description, and optional emoji object with ordinary Emoji fields (animated optional). This model favors the documented nullable description and optional emoji presence while preserving the settings emoji projection (required nullable id/name and optional non-null animated). Optional typed flattened emoji_id/name/animated metadata is accepted as explicitly documented; null input is rejected for these optional non-nullable fields. Omitted fields are projected as null only to indicate absence and explicit null is refused when field is optional but non-nullable; nullable description and nested id/name require keys even when null. Extra fields of a full emoji object are not projected. This documented/schema discrepancy remains a partial compatibility boundary.

No role/channel grant or onboarding decisions, no actual onboarding operation or membership change, no network/credentials, no real guild data. Bounds: 64 KiB, depth 16, maximum 128 entries per nested object/array via existing duplicate JSON gate. Unknown fields are projected away. Explicit synthetic RestTransport only; no permission claims or write methods.

## Integration

The final integrated CLI includes this tested argument group:

```blood
        if args.len() == 1 && args[0] == "guild-onboarding-response" {
            let input = std.sys.Stdio.read_all_bytes(65536)?.to_str()?
            let response = parse_guild_onboarding(input)?
            std.sys.Stdio.write_out("${std.json.encode(response)}\n")?
        } else if args.len() == 2 && args[0] == "guild-onboarding-request" {
            let id = GuildSnowflake.parse(args[1]) ?? GuildSnowflake { decimal: "" }
            let route = guild_onboarding_request(id)
            std.sys.Stdio.write_out("${std.json.encode(route)}\n")?
        } else if args.len() == 1 && args[0] == "guild-onboarding-demo" {
            provide { MockGuildOnboarding } {
                let found = Client.new().guild_onboarding(GuildSnowflake { decimal: "42" })?
                std.sys.Stdio.write_out("${std.json.encode(found)}\n")?
            }
        } else if ...
```

Reproduce with Blood 0.0.23 + Clang 19.1.7 compiler, then `sh verify_guild_onboarding.sh` after building the release CLI. The script compiles a separate external public SDK consumer accepting authored synthetic envelopes only. Requested ID equality is checked on each 200 fixture. No full schema or live coverage claim.

## Exact synthetic receipt

Base published v0.10.0 archive SHA256 b7e3d8d9c68e2736ac8b3dfb3e8011e18cc13792b4bbe018c4173a7fc02184f6. Blood check and zero lint findings; 62/62 VM and native suites (60 baseline + 2). Independent native process: decoder 6 exact, 81 invalid; newly built external consumer 6 exact, 83 negatives (81 invalid+identity mismatch+synthetic 403); request 4 exact, 6 refused; raw 5/5 malformed/oversize controls; synthetic facade demo 1/1 exact. No real endpoint calls.

Documentation-derived reference metadata in this document is CC BY-SA 4.0 with attribution to Discord and its contributors; implementation and synthetic fixture code are MIT. See NOTICE.md.
