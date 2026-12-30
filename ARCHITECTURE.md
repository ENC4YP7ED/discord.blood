# SDK architecture: first modular slice

## Design references (architecture only, no copied implementation)

- discord.js 14.28.1 Client: https://discord.js.org/docs/packages/discord.js/14.28.1/Client%3AClass
- discord.js 14.28.1 BaseManager: https://discord.js.org/docs/packages/discord.js/14.28.1/BaseManager%3AClass
- discord.js 14.28.1 REST: https://discord.js.org/docs/packages/discord.js/14.28.1/REST%3AClass
- @discordjs/core 2.2.2 (separates API client, transport and gateway): https://discord.js.org/docs/packages/core/2.2.2
- discord.py 2.7.1 API reference: https://discordpy.readthedocs.io/en/v2.7.1/api.html

Both mature SDK families expose a public client entry point, distinct REST/HTTP work, typed data models, lifecycle/events and feature-scoped API access. Discord.js uses manager-style feature groupings; discord.py exposes public client operations and model methods. Blood translates these ideas into an explicit capability/service boundary rather than copying the JavaScript/Python object architecture.

## Modules

- `src/client.blood`: public facade and injectable `RestTransport` service.
- `src/rest_models.blood`: typed REST request/response field models and gateway route constructor.
- `src/rest_policy.blood`, `src/rest_response.blood`: HTTP/error/rate-limit classification.
- `src/models.blood`, `src/builders.blood`: shared constants and message/command construction.
- `src/interactions.blood`: basic interaction header boundary (not signature auth).
- `src/mock_transport.blood`: pure fixture provider plus facade tests. No network capability.
- `demo/main.blood`: executable examples and backwards-compatible fixture CLI.
- Individual `*_tests.blood`: responsibility-specific native/VM tests.
- `test_loopback.py`: independent actual localhost HTTP fixture adapter and JSON oracle.

## What this intentionally does not do

The public SDK now also exposes `Client.get_gateway()` for unauthenticated discovery and separate typed User route constructors. The Python localhost TLS adapter and optional bounded live runner are test tooling, not shipped production SDK transport.

No claimed live bot login, WebSocket Gateway, complete model/cache, command decorators, voice or shipped transport/TLS. Those require independently verified protocol layers. Do not retain tokens in client structs, expose ambiguous arbitrary URL dispatch, or automatically replay writes. Real transport must be explicit, reviewed, scoped to approved routes and preserve rate-limit semantics.

Next modules: typed endpoint-specific resource managers (users, guilds, channels), route parameter serialization/validation, full gateway schemas, global/bucket limiter and cancellation, structured typed outcomes, actual reviewed HTTPS transport, then gateway/event life cycle. Continue the public coverage inventory and separate mock vs live verification.

The typed Gateway Bot metadata facade `gateway_bot_details()` returns optional `GatewayBot` metadata only after the full required success shape and count policy validate. The legacy flat facade still returns its original `RestOutcome` shape and intentionally refuses old incomplete success fixtures. Session-limit metadata is data, never authority to connect or schedule shards.

`RestContractInput` preserves header occurrences, status and a bounded response-body string for endpoint-independent inspection. The inspector emits optional typed rate-limit and structured error metadata; delay values are conservative proposals only. Guild Widget Settings adds an independent request/response model through an explicit synthetic transport. Neither feature grants network or account authority.

The two Voice Region list facades preserve the distinction between null, an empty array and a malformed response. Guild Vanity URL and Welcome Screen models keep optional/nullable structure and canonical snowflake validation separate from authority. Each is a read-only request description plus response projection through an injected transport.

Guild Roles retain opaque permissions text and nested optional tags/nullable colors without evaluating permissions. Stage Instance and Application Role Connections Metadata retain documented numeric enums and optional localization presence. Each route is a typed read-only request and bounded response projection through an injected synthetic transport.

The typed Sticker Pack collection and single-pack projections validate required nested standard stickers and pack identity. Emoji responses reuse public User shape validation for the optional nested user and preserve null versus empty lists. Both use the shared bounded duplicate-key gate and remain metadata-only read models.

Application Emoji list validates its required non-null items wrapper before reusing the shared EmojiResponse projection. Guild Sticker lists require consistent guild identity; generic Sticker lookup returns mutually exclusive type 1 standard or type 2 guild projections and checks the requested ID. Metadata only; no media retrieval or production transport.

Soundboard metadata distinguishes the non-null default array and required guild items wrapper, validates represented f64 volume and optional creator/guild identity without retrieving sound files. Guild Preview validates the twelve required pinned fields, nested Emoji and GuildSticker projections and 29 pinned feature names, with documented-enum drift tracked separately. Both use explicit synthetic transports only; no voice session or permission behavior.

Guild Widget JSON is a distinct typed display snapshot from Widget Settings. Anonymous member labels remain opaque, avatar URLs and instant invites are inert text; no identity resolution or link following. Guild Onboarding retains bounded prompt and option metadata with exact mode/type enums and canonical IDs, and documents the official-docs-versus-OpenAPI optionality differences. No role grants, membership or selections.

Application Command core models seven required response fields and typed optional localized metadata, contexts, installation types and entry-point handlers. Four distinct global/guild read-only list/get routes, nullable collections and optional Boolean with_localizations query are verified. Explicit option-tree refusal is intentional until complete typed option schemas are available; no command is created, invoked or registered and no permission bits are evaluated.

The v0.13 details API adds an explicitly typed nonrecursive structure for the maximum documented option-tree levels: root leaf/subcommand/group, group subcommands and subcommand leaf parameters. Choice value discriminators, optional/null presence, unique sibling names, required order, min/max and type-specific metadata are checked before exposing a result. The existing core-only methods retain strict refusal and exact output. No command execution, registration or interaction processing.

Guild Scheduled Event core uses canonical guild/event IDs, nullable collections and optional Boolean aggregate user-count query. Documented stage/voice/external relationships and optional nested public User metadata, plus validated exact normalized UTC seconds/nanoseconds, are read-only projections. Nonrecurring core rejects unsupported recurrence, nonempty exceptions and non-null RSVP rather than losing data. No scheduling or status transition execution.

The v0.15 event details API adds passive typed recurrence rule and exception projections to the existing list/get methods, with strict nullable/optional fields, bounded enum/range/unique arrays and normalized override timestamps. Core-only methods preserve previous behavior; non-null RSVP stays unsupported. The SDK does not evaluate recurrence schedules, run client write policy, join, modify or schedule events.

The v0.16 ordinary guild-channel HTTP core model covers canonical channel/guild identity, documented non-thread guild discriminators, required name/position and bounded optional display/voice/forum scalar metadata. It preserves nullable presence, omits unprojected permission/overwrite/tag/message-reference fields, refuses DM/thread variants and gateway-only obfuscation flags, and never reconstructs hidden channels or grants access. Both read-only facade shapes use explicitly injected synthetic transports.

The v0.17 ordinary Guild HTTP core models display and aggregate capacity metadata, separately from Guild Preview. Explicit optional with_counts query, canonical returned guild identity, nullable field presence, bounded count/enum/name/locale/feature shapes and opaque unknown feature labels are independently verified. Counts are never inferred; with_counts=true requires both numeric counts. Owner/member, roles, permissions, incidents and other unprojected metadata are not exposed or evaluated. No actual lookup or mutation.

The v0.18 Guild Template public single GET projects bounded opaque case-sensitive template code, display/use metadata, normalized original timestamps, canonical source guild ID and limited snapshot display with optional icon presence. The facade validates the returned code, does not fetch another guild or interpret permissions, creator identity, role/channel structures or placeholder IDs. The permission-gated template list, import, clone, sync and all writes remain unsupported.

The v0.19 public Guild Widget PNG read route has an independent injected binary response service, not a network transport. Five typed optional style queries, bounded image/png framing, CRC, IHDR fields, static palette/IDAT/IEND ordering and twelve structural metadata fields are tested against independent authored bytes. No image bytes are returned, zlib or pixels decoded, ancillary semantics interpreted, or actual widget/guild data accessed. The binary response metadata cannot establish guild/style identity or full image conformance.

The v0.20 ordinary public Guild Invite display route has a caller-supplied opaque bounded identifier, optional counts query and separate internally matched code (not returned by the public display model). Only Guild type0 and ordinary non-thread channel metadata are projected; nullable expiry retains exact original and normalized time. Guest, target, event, stage and role-assignment variants are refused. No account identities, invite generation/lookup/acceptance or permission behavior. The existing template path validation is shared without behavioral change.

The v0.21 additive Guild Channel details projection augments the same two existing ordinary non-thread channel GETs. Forum/media available tag display IDs/names and nullable emoji pair, optional nullable default reaction and unique IDs/bounds are validated. Required moderated field is checked as Boolean wire shape only, never projected or used. Core identity, obfuscation, private/thread, and list limits remain unchanged; no tag/reaction action, search, permission evaluation, applied tags or actual lookup.

The v0.22 additive Guild Preview scalar display view reuses the same GET identity and response classification. Ten scalar/list display fields, optional nullable home_header presence, bounded integer counts, and four opaque feature label provenance categories reconcile pinned documentation and schema differences. Required emoji/sticker arrays receive JSON object-shape checks only; contents are never interpreted or projected. Legacy strict decoder and nested validation are unchanged. No capability/permission meaning, credentialed access, actual lookup, mutation or extra REST coverage.

The v0.23 standalone compact Sticker Item display parser returns only the three required scalar metadata fields, with the four non-null documented format discriminators, existing JSON bounds, a conservative local label length and raw ordered array support including repeats. It needs no RestTransport and does not decode a message envelope, retrieve media, render, infer ownership/permissions or access an account. Original full Sticker and Sticker Pack contracts stay unchanged. Local submodel fixture coverage is separate from route and protocol coverage.

The v0.24 standalone passive Component Emoji display projection uses only the required bounded display name and optional id/animated metadata, explicitly distinguishing absent/null/canonical ID. It needs no RestTransport and does not process a component envelope, build actions, apply reactions, resolve identities, retrieve media or render. Existing full Emoji, onboarding, forum detail and component builders remain unchanged. Local projection fixture coverage stays separate from route and protocol coverage.

The v0.25 standalone passive display localization dictionary validates exact known locale keys, preserving nullable versus empty raw dictionaries and 32 documentation plus two pin-only provenance labels. Field-class scalar bounds and explicit caller-chosen locale/default fallback are local display helpers only. No account/device locale inference or command syntax, envelope, execution, registration or permission logic. Existing legacy command/options and role-metadata dictionary validators retain behavior; local fixture coverage stays separate from route and protocol coverage.

The v0.26 standalone passive rich-embed text display projection accepts caller-supplied raw text-only synthetic objects under a strict allowlist. It preserves exact text and ordered fields, optional rich type and inline presence, validates local per-field and single-object scalar limits, and exposes inert integer RGB and strict timestamp metadata. No RestTransport, message envelope, outbound payload, URL/media, author/provider, permission or action behavior. The local projection's fixture coverage is separate from route and protocol coverage.
