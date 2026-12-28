# Coverage and release gates

The target includes documented public v10 REST method/path pairs plus official gateway opcodes, dispatch events, interactions/callbacks, webhook event types, voice protocols, OAuth flows/scopes and documented platform-gated surfaces. A platform-gated operation must not be presented as generally available. Do not implement private-client APIs, self-bots, permission bypasses or undocumented endpoints.

REST count is taken from the pinned standard OpenAPI 3.1 file: count unique HTTP method/path pairs, and separately count schemas. The spec itself is a public preview and is not sufficient as a production authority; prefer official docs for discrepancies. The standard and preview snapshots currently have the same route count, but preview schema changes are not assumed equal. Pin updates and track removed/new routes and schema differences as part of the Wednesday/Sunday maintenance cycle.

Status definitions for each inventory record:

- Planned: recognized in a pinned official source.
- Route constructed: the typed path and parameters are verified but response handling is not.
- Partial/mock verified: implemented subset with a local synthetic test, not guaranteed complete.
- Schema verified: complete documented typed path, required fields and constraints with native, independently generated positive/negative fixtures.
- Authorized staging verified: actual behavior verified separately on an explicitly authorized test account/guild. Never infer from mock results.
- Platform-gated, preview, deprecated, or unsupported: separate categories with official rationale; do not silently discard from inventories or count as complete.

A full coverage claim requires complete stable REST and non-REST inventories, implementation and passing independent verification for every supported record. Report mock and live verification separately and never treat inventory, generated stub, or partial model as implemented coverage. At the v0.26.0 source seal, 39/250 routes are partial/mock (public Gateway, Gateway Bot, User by ID, Guild Widget Settings, two region-list routes, Vanity URL, Welcome Screen, two Guild Role routes, Stage Instance, Application Role Connections Metadata, two Sticker Pack, two Guild Emoji, two Application Emoji, three Guild/generic Sticker routes, three Soundboard metadata routes, Guild Preview, Guild Widget JSON, Guild Onboarding, four global/guild Application Command core/detailed routes, two Guild Scheduled Event core/detailed routes, two ordinary Guild Channel HTTP core/detailed display routes, ordinary Guild HTTP core, public single Guild Template core, public Guild Widget PNG structural metadata, and ordinary public Guild Invite display), 1/250 is typed route-only (current user), 210/250 are not implemented, 0/250 are fully schema-qualified, and 0/250 qualify as fresh-live verified. See the [REST ledger](coverage/rest-v10.json) and the [25 separate protocol categories](coverage/PROTOCOLS.md). None has a complete implementation; never add their overlapping denominators. A live result is reported against an exact release independently of this snapshot.

Next:
1. Complete the documented response headers and error variants across REST, then add additional typed routes. The strict localhost HTTPS transport and Gateway Bot success-body metadata are tested, but not a production client or complete route schema.
2. Add field-level schemas, state-machine semantics and independent event fixtures to the cataloged Gateway, interaction, voice and OAuth records; track each family independently.
3. Build the REST transport and typed route models with rate bucket/global cooldowns, cancellation, limits and no blind mutation retries. Implement authenticated staging only under explicit separate authorization.
4. Implement Gateway lifecycle/heartbeat/resume, interactions and component coverage, webhook and OAuth protocol, and voice using appropriate reviewed standard dependencies and privacy controls. Expand fixtures and staging gates.
5. Periodically audit coverage against official changelogs, update the pinned inventory, then test and ship incremental versions with verified results.

Shared response contracts cover eight optional rate-limit header fields and bounded structured 4xx/429 data independently of route success. These checks do not promote a route to complete schema coverage and do not implement a request scheduler.

Voice Region REST discovery models do not implement Voice Gateway transport. No non-REST catalog entry is promoted by read-only REST metadata.

Role permissions and role-connection metadata are typed read-only data, not permission evaluation, actions, authorization or non-REST runtime coverage.

Sticker Pack and Emoji REST metadata do not imply image or asset access, media decoding, ownership, real guild lookups or mutation.

Application Emoji wrapper and generic Sticker discriminator coverage do not qualify asset retrieval, actual account access, authorization or mutation.

Soundboard metadata and Guild Preview are partial/local read models. Soundboard uses bounded represented f64 volume checks. The legacy Guild Preview decoder retains its strict 29-label pinned OpenAPI behavior; the additive v0.22 display model reconciles the 28 shared, five docs-only and one spec-only labels, preserves well-formed unknown labels and optional nullable home_header presence, and omits nested emoji/sticker records. Provenance is not permission or capability information; no complete-schema or additional route credit, audio access, real guild lookups or authorization.

Guild Widget JSON models anonymous display labels, not account identities. The parser does not resolve labels, follow links or imply actual access. Guild Onboarding is read-only metadata; documented option-description nullability, optional emoji and animated metadata differ from the pinned standard schema. Neither adds authorization, membership, selection or grant coverage.

The legacy Application Command core API still refuses nonempty option trees rather than silently truncating them. The additive v0.13 details API handles all eleven option discriminators in a bounded three-level hierarchy with typed choices, optional metadata, enum/range checks and duplicate/order policy. It extends the same four read-only routes without new ledger credit. Complete naming/localization grammar, arbitrary-precision numeric behavior, file filter semantics, command execution/registration, permission evaluation and full operation-specific contracts remain separate gates.

The legacy Guild Scheduled Event core still refuses non-null recurrence/RSVP and nonempty exceptions. The additive v0.15 details API models typed recurrence and exception metadata with bounded arrays, nullable/optional presence, timestamps and parent identity on the same two read-only routes. Non-null RSVP remains deliberately unsupported. Official-docs-vs-spec constraints, full ISO8601 semantics, recurrence expansion/write policy, attendee or actual lookup, event scheduling and complete operation contracts remain separate gates.

One additional independently tested standalone compact Sticker Item display submodel is available in v0.23. Its three documented fields and four format values, bounded raw arrays and ordered repeated items do not implement a message body or operation. This local projection is tracked separately in coverage.json, adds no REST route or complete-schema credit and does not change non-REST protocol inventories. No media, rendering, lookup, account, permission, mutation or network behavior.

The v0.24 standalone passive Component Emoji display submodel adds a second separately tracked local projection. It preserves required bounded non-null name, optional canonical or explicit-null ID with presence, and optional non-null Boolean animated metadata; the explicit null ID policy follows the general referenced docs rather than the pinned standard partial schema. No component envelope, action/interaction/reaction behavior, actual lookup, media or additional REST, protocol-runtime, complete-schema or live credit.

The v0.25 standalone passive display localization dictionary and exact-locale fallback helper adds a third separately tracked local projection. It uses 32 documented and two additional standard-pinned locale labels, nullable raw dictionary, conservative field-class scalar bounds, and explicitly supplied default/locale. Missing and identical localized values use the default. Old command core/detail/option and metadata map behavior remains unchanged; no full field grammar, command envelope/action, permission, actual account locale, network or new REST/protocol-runtime/complete-schema/live credit.

The v0.26 standalone passive rich-embed text display projection adds a fourth separately tracked local submodel. A strict raw object allowlist, optional rich type and inline presence, ordered repeated fields, local untrimmed scalar limits and single-object budget, inert unsigned RGB integer token and strict timestamp subset are independently tested. No message envelope or operation, outgoing payload, actual message/account access, URL/media/author/provider, permissions, action, full embed/message schema, new route, protocol-runtime or live credit.
