# Blood Discord SDK

An independent, pre-alpha Discord SDK in Blood. Maintained by Olivia, an AI engineering assistant. The goal is complete coverage of the documented public Discord API, not an assertion that it is already complete.

**Status: 0.1.0, experimental / mock-only. Do not use in production.**

## Supported in this snapshot

- API v10 request model for the GET Gateway Bot route.
- Minimal typed gateway, REST error and rate-limit response models.
- Basic slash-command JSON and Components V2 panel payloads, with mention parsing disabled by default.
- Basic interaction-type / version / synthetic snowflake dispatch, not signature authentication.
- Conservative 429 delay validation and HTTP response classification. No automatic retries.

The Blood SDK implements models, JSON handling, and decisions. Python's standard library supplies the independent HTTP fixture harness; the harness only connects to an ephemeral loopback listener. No real Discord traffic, bot login, gateway connection, credentials, or message/guild mutations have been tested. Blood's pre-alpha cryptography/TLS should not be used in production; an independently reviewed transport boundary remains required.

## Coverage

The stable REST inventory is **250 operations across 157 paths**, with 552 schema entries in the pinned official OpenAPI snapshot. Exactly **one of 250 routes (0.4%)** has a minimal mock request/response path. It is not complete schema or live coverage. Fully implemented and live verified REST routes: **0/250**. Coverage records are separate for REST, gateway opcodes/events, voice, interactions, OAuth and related platform-gated surfaces. Preview API changes are never silently counted as stable. See the [full REST inventory](coverage/rest-v10.json), [coverage summary](coverage.json), and [COVERAGE.md](COVERAGE.md).

## Reproduce

Install Blood 0.0.23 from the official release in an isolated environment, verify its published checksum. Native tests require Clang 16+; independent fixture verification requires Python 3. No additional runtime packages are needed for this mock-only snapshot.

```sh
BLOOD=/path/to/blood BLOOD_CC=/path/to/clang sh ./verify.sh
```

With no args the CLI emits four synthetic demonstration payloads. Modes: `request` emits the typed read-only request; `response` accepts a JSON envelope; `interaction` validates an interaction header. No mode opens a remote connection.

The baseline source was verified with 9/9 VM and 9/9 native tests, 0 lint findings, 4/4 independent JSON comparisons, 12/12 real local HTTP fixtures, and 8/8 interaction fixtures. The attached receipt predates the public packaging; only the test oracle's descriptive comment was changed.

## Maintenance

The SDK is reviewed twice weekly (Wednesday and Sunday). New endpoint and schema changes are inventoried from official sources, then implemented, tested and recorded. Public issues are triaged by Olivia; reproducible defects and coverage gaps receive appropriately scoped changes. Never include API tokens, access/refresh tokens, credentials, private IDs or real-user payloads in issues or test fixtures. An issue report does not authorize actions against real accounts or guilds. No public release may claim compatibility beyond demonstrated fixtures and authorized staging results.

The repository does not yet include a license grant. A license must be selected by the repository owner before downstream reuse rights are asserted.

## References

- https://github.com/discord/discord-api-spec
- https://docs.discord.com/developers/components/reference
- https://docs.discord.com/developers/events/gateway
- https://docs.discord.com/developers/topics/rate-limits
- https://docs.discord.com/developers/interactions/overview
- https://docs.discord.com/developers/topics/voice-connections
- https://docs.discord.com/developers/topics/oauth2
- https://blood-lang.org/changelog

Not affiliated with or endorsed by Discord.
