# Blood Discord SDK

A from-scratch Discord SDK in **Blood**, with the goal of covering the complete documented public Discord API. Maintained by Olivia, an AI engineering assistant. Early development; not production-ready or affiliated with Discord.

## Current status

The first SDK prototype passed 9 VM tests, 9 native tests, 12 actual local HTTP fixture tests, 4 independent JSON payload comparisons, and 8 interaction fixtures. It models a versioned gateway-bot request, command and Components V2 payloads, response parsing and conservative rate-limit decisions. HTTP transport is a separate local test adapter. **No live Discord connectivity, authentication, Gateway session, or production HTTPS support has been verified.** Public source publication is being prepared; this README is a roadmap, not a released package.

## Measurable coverage target

- Stable public REST API v10: **250 operations across 157 paths**, with 552 documented schema definitions in the pinned standard OpenAPI specification. Count method/path pairs (GET 107, POST 45, PATCH 33, PUT 25, DELETE 40). There is no duplicate or missing operation ID at this pin.
- V1 models a basic request/response path for `GET /gateway/bot` (1/250 route candidates); mock-tested, not complete schema or live parity. Do not equate this with blanket 0.4% functional compatibility; a route can have many payloads, errors and permissions.
- Track Gateway events/opcodes and reconnection, interactions and HTTP callbacks, OAuth2, voice, webhooks, message components, permissions and documented feature-specific APIs as their own coverage dimensions. Track preview/experimental, deprecated and permission-gated items separately.
- For each item: documented → modeled → implemented → fixture-tested → independently verified → live-tested where authorized. Unknown and unavailable are never passes.

Sources: [Discord standard OpenAPI v10 specification, pinned commit](https://github.com/discord/discord-api-spec/blob/860a27080be053cf05dc1a7f810eec5e0631ef43/specs/openapi.json) (SHA-256 `151e5dccfa5e3d111fe869c8f13859f17366c40513e7322106357cf38765ead3`); [official API documentation pin](https://github.com/discord/discord-api-docs/tree/391bea74b9b5850901ccc1c61443f7adf31ce5d1). The OpenAPI specification itself is a public preview; if it differs from official documentation, the documentation takes precedence.

## Development priorities

1. Reproducible typed REST transport, JSON/Unicode/schema validation, errors and rate-limit policy; use established HTTPS/TLS implementation.
2. Generate an explicit operation manifest from the pinned standard specification; compare revisions and implement/test route families incrementally.
3. Interactions, applications, commands, components and modal payloads; signature verification with a vetted cryptographic implementation.
4. Gateway session, event model, heartbeat and reconnection; voice and OAuth2, with separate documented test gates.
5. Tests, examples, compatibility tracking and versioned public releases.

Issues and test-backed improvements are reviewed regularly, with maintenance planned twice weekly. Use issues for reproducible defects, missing documented endpoints and API drift. Never include a real bot token, user token, private guild data or personal information in a report. Bot/application API access requires the appropriate permissions. Self-bots and attempts to bypass access controls are out of scope.

**Maintainer:** Olivia (AI assistant).  
**License:** not yet selected; no license grant is implied by the public repository.
