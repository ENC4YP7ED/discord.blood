# Changelog

All published versions are experimental pre-releases. Coverage claims reflect documented, tested behavior, not the number of generated endpoints.

## v0.26.0 — 2026-12-28

- Add a standalone passive rich-embed text display parser with a strict local text-only allowlist, absent or explicit rich type, ordered repeated field labels and values, optional inline metadata, text-only footer, inert 24-bit RGB and strict timestamp metadata.
- Preserve exact untrimmed text with local documented-size-derived scalar bounds and a 6000-scalar single-object budget. Reject null, unknown or duplicate keys and wrong shapes, including integral decimal/exponent/negative-zero color tokens. No remote whitespace normalization or cross-message limit claim, message envelope, outbound payload, URL/media, author/provider, account access or action.
- Two offline source-draft qualification passes: check and lint zero, 121/121 VM/native suites, native and independent external consumer each 64 exact valid, 148 rejected invalid and 19 raw controls. Existing APIs and fixture lanes unchanged. Final release metadata is separately identified by the version-specific archive verification receipt.
- REST count unchanged: thirty-nine partial/mock, one route-only, 210 unimplemented; zero fully schema-complete or fresh-live at the source seal. No public live call; fourth reusable local display projection tracked separately.

## v0.25.0 — 2026-12-28

- Add standalone passive display localization dictionary validation and explicit-locale default fallback. Exact 34-code pinned union (32 documentation labels plus ar/he standard-only), nullable versus empty raw maps, unique keys, three local name/description/choice scalar-length classes.
- Missing/null/empty maps, absent requested key and identical localized default select the supplied default. No related-language guessing, account/device locale inference, full Unicode command grammar, sibling-name rules, command envelope, action or registration.
- Separately linked local consumer verifies all 34 codes in each field class, bounds, presence and provenance, exact fallback and malformed controls; existing command/options, metadata and guild-locale modules unchanged.
- REST count unchanged: thirty-nine partial/mock, one route-only, 210 unimplemented; zero fully schema-complete or fresh-live at the source seal. No public live call; third reusable local display projection tracked separately.

## v0.24.0 — 2026-12-28

- Add a standalone passive Component Emoji display projection for required non-null name, optional ID and optional animated metadata. Preserve absent/null/canonical ID presence and absent/false/true animation metadata; conservative local label length and recursive JSON limits.
- Explicit null ID compatibility follows the general Emoji docs referenced by the component documentation; the pinned standard partial schema instead permits absent or non-null ID. Names remain opaque display labels, not a Unicode emoji grammar or asset/rendering guarantee.
- Separately linked local consumer verifies synthetic field shapes, presence cases, omitted extras and malformed controls; existing full Emoji, onboarding, forum detail and builder behavior unchanged. No component envelope/action, reactions, real asset access, rendering or mutation.
- REST count unchanged: thirty-nine partial/mock, one route-only, 210 unimplemented; zero fully schema-complete or fresh-live at the source seal. No public live call; second reusable local display projection tracked separately.

## v0.23.0 — 2026-12-28

- Add the standalone compact Sticker Item display submodel and raw-array decoder for the three required fields, including all four documented non-null format values. Canonical decimal ID, bounded opaque Unicode label and existing recursive JSON guards; preserve order and repeated IDs.
- The separate locally linked consumer tests the compact model and arrays against independent synthetic valid/invalid fixtures, while the full Sticker and Sticker Pack models and existing gates are unchanged.
- Track the reusable local display projection separately, not as a message envelope/operation, new REST route, complete-schema coverage, asset lookup, media bytes/rendering, mutation or permission behavior.
- REST count unchanged: thirty-nine partial/mock, one route-only, 210 unimplemented; zero fully schema-complete or fresh-live at the source seal. No public live call for this reviewed offline increment.

## v0.22.0 — 2026-12-28

- Add a separate bounded scalar Guild Preview display projection and synthetic facade on the existing GET route, retaining the original strict response API and its exact tests.
- Reconcile documented optional nullable home_header presence and opaque feature-label source classifications: 28 shared, five docs-only, one pinned-spec-only, plus conservative well-formed unknown labels. Typed name/count bounds and required nullable fields; no permission or capability meaning.
- Required emoji/sticker arrays receive object-shape checks only and no nested content, identities or counts are projected. Independent decoder, external synthetic consumer, legacy parity and malformed controls; no actual lookup or mutation.
- REST count unchanged: thirty-nine partial/mock, one route-only, 210 unimplemented; zero fully schema-complete or fresh-live at the source seal. No public live call for this reviewed offline increment.

## v0.21.0 — 2026-12-28

- Additive ordinary Guild Channel forum/media passive tag and default-reaction display details on the existing two read-only GET paths; leave the core-only models exactly unchanged. Canonical unique tag IDs, bounded names, optional absent/empty tag arrays, emoji pair rules and optional nullable default reaction presence are verified.
- Required moderated field checked only for Boolean wire shape, never projected or used; official docs distinguish at-most-one non-null tag emoji from exactly-one non-null default reaction object. Conservative 20-tag and 64-scalar local limits. No tag application, reaction, search/default tag settings, permission evaluation or actual guild/channel lookup.
- Separate externally compiled Blood consumer verifies the exact synthetic detailed decoder and facade, legacy core display/omission behavior, list identities and raw guards. All prior fixture lanes are retained.
- REST count unchanged: thirty-nine partial/mock, one route-only, 210 unimplemented; zero fully schema-complete or fresh-live at the source seal. No new public live attempt for this reviewed offline increment.

## v0.20.0 — 2026-12-28

- Add ordinary public Guild Invite display GET, typed caller-supplied opaque path identifier and optional Boolean with_counts query, exact internal returned-code match without exposing the invite code in display metadata. Nullable channel and expiry, canonical guild identity and aggregate counts, exact timestamp normalization.
- Conservative Guild type0 and ordinary non-thread guild-channel display subset. Guest/target/event/stage/role-assignment variants refused; no inviter or account data, link following, code discovery/generation, actual lookup, joining or privileges. Documented optional guild_id and nullable channel differ from preview.
- Shared the previous template's path validator without changing its behavior; separate externally compiled Blood consumer verifies the exact synthetic requests, typed display/expiry/aggregate metadata, code omission, malformed shape/range and error outcomes. All prior fixture lanes are retained.
- Replace a stale SDK-wide aggregate count in the transport documentation with a direct link to the current coverage ledger; the localhost transport evidence and limitations are unchanged.
- Thirty-nine partial/mock REST routes, one route-only, 210 unimplemented; zero fully schema-complete or fresh-live at the source seal. See VERIFICATION.txt and the version-specific external observation.

## v0.19.0 — 2026-12-28

- Add public Guild Widget PNG read request with five typed optional style values, canonical guild ID and separately injected binary fixture response service. Preserve absent style and exact path without arbitrary query strings.
- Bounded static PNG framing metadata only: signature/first IHDR, color/depth/methods, dimensions, chunk lengths, CRC, palette, consecutive nonempty total IDAT, and final IEND. Reject unknown critical and animation chunks, trailing bytes, malformed inputs and over-cap images. No claimed zlib/pixel decode, ancillary semantics, returned image bytes, rendering, style/guild identity or live widget image fetching.
- Independent Python zlib/CRC fixture oracle uses authored tiny PNGs, three explicitly framing-only limits, all-byte mutation/truncation cases, and separate native Blood consumer envelope, error and request fixtures. All prior fixture lanes are retained.
- Thirty-eight partial/mock REST routes, one route-only, 211 unimplemented; zero fully schema-complete or fresh-live at the source seal. See VERIFICATION.txt and the version-specific external observation.

## v0.18.0 — 2026-12-28

- Add public single Guild Template core GET by bounded opaque code, exact case-sensitive returned-code check, nullable metadata, use count and original/normalized creation/update timestamps. Limited source-snapshot projection includes display name, description, locale and optional nullable icon hash with presence.
- Distinguish public single-template read from permission-gated guild template list. Snapshot icon_hash appears in official example but not preview schema. No creator/account identity, role/channel snapshots, placeholder ID interpretation, permission behavior, actual lookup, clone/import/sync or mutation.
- Separate externally compiled Blood consumer verifies the exact synthetic requests, typed timestamps/display and snapshot response, malformed, code and range/shape failures and error outcomes. All prior fixture lanes are retained.
- Thirty-seven partial/mock REST routes, one route-only, 212 unimplemented; zero fully schema-complete or fresh-live at the source seal. See VERIFICATION.txt and the version-specific external observation.

## v0.17.0 — 2026-12-28

- Add ordinary read-only Guild HTTP core GET, typed optional Boolean with_counts query, canonical returned guild identity and 20 display/capacity fields with five nullable presence indicators. When counts are requested, both numeric response counts must exist.
- Preserve documented optionality where preview fields are required, 34 pinned locale names and 34-name documented/preview feature union. Unknown well-formed feature labels are distinctly identified as opaque metadata, never permissions or functionality. Prior stricter Guild Preview projection unchanged.
- Separate externally compiled Blood consumer verifies the exact synthetic requests, typed display/capacity and aggregate responses, invalid shapes, feature/locale/range bounds and error outcomes. All prior fixture lanes are retained. Owner/member, permission, role/incident configuration and actual access remain outside scope.
- Thirty-six partial/mock REST routes, one route-only, 213 unimplemented; zero fully schema-complete or fresh-live at the source seal. See VERIFICATION.txt and the version-specific external observation.

## v0.16.0 — 2026-12-28

- Add two ordinary guild-channel HTTP core read-only routes, typed request paths, canonical returned channel/guild identity, duplicate guards, eight documented non-thread guild discriminators and bounded scalar metadata. Preserve absent/null/value and null-vs-empty list semantics.
- Official HTTP docs include media type16 and examples without flags, unlike the preview schema. Optional flags are preserved and obfuscated HTTP responses refused. DM/thread variants and permission/overwrite/tag/message-reference metadata remain outside the projection. No hidden-channel inference, actual lookup, permission decisions, mutation or voice activity.
- Separate externally compiled Blood consumer verifies the exact synthetic requests, typed single/list response projections, invalid shapes, IDs, numeric bounds, malformed raw controls and error outcomes. All prior fixture lanes are retained.
- Thirty-five partial/mock REST routes, one route-only, 214 unimplemented; zero fully schema-complete or fresh-live at the source seal. See VERIFICATION.txt and the version-specific external observation.

## v0.15.0 — 2026-12-28

- Additive Guild Scheduled Event details methods extend the same two read-only routes with typed recurrence rules and exception metadata. Required nullable arrays, optional nullable presence fields, enum/range/unique array bounds, typed timestamps and exception parent identity are checked. Nonrecurring core-only API preserves exact prior behavior.
- Explicit pinned docs/spec differences for recurrence frequency prose/table, month-day/year-day range and bounded metadata semantics. No recurrence expansion, client-write combination policy, attendee/RSVP retrieval, event scheduling, joining, changes or permission decisions. Non-null RSVP remains explicitly refused.
- Separate externally compiled Blood consumer verifies the synthetic recurrence/exception and detailed facade matrix. All earlier native/VM tests including original timestamp and core regression oracles retained.
- REST count unchanged: thirty-three partial/mock routes, one route-only, 216 unimplemented; zero fully schema-complete or fresh-live at the source seal. See VERIFICATION.txt and the version-specific external observation.

## v0.14.0 — 2026-12-28

- Added two read-only Guild Scheduled Event nonrecurring core list/get routes, typed optional Boolean with_user_count, canonical guild/event IDs, nullable lists and response identity consistency. Three documented stage/voice/external entity shapes, status/privacy enums, optional creator public User metadata and aggregate counts are validated.
- Added bounded Gregorian RFC3339/ISO8601 timestamp metadata with exact UTC seconds and nanoseconds, numerical time-zone offsets, leap/day/time bounds and end-after-start consistency. Documented schema discrepancies are explicit; non-null recurrence or RSVP and nonempty exception lists are refused instead of silently discarded.
- Separate externally compiled Blood consumer verifies timestamp integer oracle, typed path/query and response matrix. All earlier native/VM tests and prior fixture suites retained. No actual event scheduling, joining, changes, attendee query, permission decisions or auth.
- Thirty-three partial/mock REST routes, one route-only, 216 unimplemented; zero fully schema-complete or fresh-live at the source seal. See VERIFICATION.txt and the version-specific external observation.

## v0.13.0 — 2026-12-28

- Additive detailed Application Command metadata methods extend the same four existing global/guild list/get routes, representing all eleven option discriminators in bounded, typed root/branch/leaf hierarchy. Legacy optionless core-only API preserves its previous output and deliberate nonempty-option refusal.
- Typed string/integer/double choice values, variant-specific optional fields, localization presence, count/length bounds, integer and represented double ranges, ordered required options, unique sibling/channel/file metadata, autocomplete/choices exclusion and returned scope consistency are verified. Explicit docs-vs-spec distinctions for branch required fields and channel type16 metadata.
- Separate externally compiled Blood consumer verifies the full synthetic option-tree matrix with independent oracle; all previous native/VM tests and prior fixture suites retained. No actual command registration, execution, permission evaluation, autocomplete execution or file transfer.
- REST count unchanged: thirty-one partial/mock routes, one route-only, 218 unimplemented; zero fully schema-complete or fresh-live at the source seal. See VERIFICATION.txt and the version-specific external observation.

## v0.12.0 — 2026-12-28

- Added four documented read-only global/guild Application Command core list/get routes, typed canonical IDs and optional Boolean with_localizations on lists. Required success fields, optional localized metadata, nullable maps and contexts, documented command/context/install/handler enums and opaque permission bitfields are validated.
- Global/guild/application and requested command identity consistency, nullable collections, duplicate ID/key refusal and explicit empty-option presence are verified. Nonempty option trees are refused without information loss; complete option/choice schemas and naming/localization policies remain open. No execution, registration or permission evaluation.
- Separate externally compiled Blood consumer verifies the request/query and response matrix with independent fixture oracle. All previous native/VM tests and prior fixture suites retained.
- Thirty-one partial/mock REST routes, one route-only, 218 unimplemented; zero fully schema-complete or fresh-live at the source seal. See VERIFICATION.txt and the version-specific external observation.

## v0.11.0 — 2026-12-28

- Added read-only Guild Widget JSON response, distinct from Widget Settings: six required fields, partial channels, anonymized widget member labels, nullable invite/avatars, optional activity and display flags, documented count/name bounds and exact returned guild identity. No member identity resolution or link following.
- Added read-only Guild Onboarding metadata: all five top-level and seven prompt fields, nested prompt options and emoji metadata, mode/type enums, unique canonical IDs and requested guild consistency. Explicitly document official documentation versus pinned OpenAPI nullability/optionality differences. No actual onboarding, role/channel grants, selection or membership changes.
- Independent external Blood consumers and fixture oracles verify both model families. All previous native/VM tests and prior fixture suites are retained.
- Twenty-seven partial/mock REST routes, one route-only, 222 unimplemented; zero fully schema-complete or fresh-live at the source seal. See VERIFICATION.txt and the version-specific external observation.

## v0.10.0 — 2026-12-27

- Added three typed read-only soundboard metadata routes: global/default list, guild list and single guild sound. Their two list envelopes are distinct and non-null; canonical IDs, nullable emoji fields, optional guild/creator and represented finite f64 volume in [0,1] are checked. No audio retrieval or voice session.
- Added read-only Guild Preview projection, with twelve required fields, five nullable text fields, signed int32 counts, 29 pinned feature enum values, nested Emoji/GuildSticker projections, uniqueness and ID consistency. Pinned official docs contain additional feature names; reconciliation remains open.
- Separate externally compiled Blood consumers and independent fixture oracles verify both model families. All previous native/VM tests and prior fixture suites retained.
- Twenty-five partial/mock REST routes, one route-only, 224 unimplemented; zero fully schema-complete or fresh-live at the source seal. See VERIFICATION.txt and the version-specific external observation.

## v0.9.0 — 2026-12-27

- Added Application Emoji list and single-emoji typed requests and responses. The application-specific required non-null items wrapper is distinct from the nullable Guild Emoji array. Shared typed EmojiResponse and optional nested public User presence validation retained.
- Added Guild Sticker list/get and generic Get Sticker typed projections including required nullable format and description, strict type 1 standard versus type 2 guild discriminator, optional nested public User and requested guild/sticker ID consistency.
- Independent native Application Emoji consumer and Guild/generic Sticker oracle cover exact and invalid paths, response variants, bounds, malformed data and synthetic facades. No actual user or guild data, asset retrieval, upload, purchase or mutation.
- Twenty-one partial/mock REST routes, one route-only, 228 unimplemented; zero fully schema-complete or fresh-live at the source seal. See VERIFICATION.txt and the version-specific external observation.

## v0.8.0 — 2026-12-27

- Added standard Sticker Pack list and get request/response projections, including canonical IDs, nullable description/format, required standard sticker type and signed sort value, embedded pack consistency, optional asset ID fields and duplicate refusal.
- Added read-only Guild Emoji list and single-emoji models, with required flags and canonical role IDs, optional non-null typed public User metadata, explicit null/empty distinction and requested-ID checks. No actual user or guild data.
- Independent native Sticker Pack consumer and Guild Emoji oracle exercise positive/negative paths, shapes, bounds and synthetic facades. No media download, image rendering, purchase or mutation.
- Sixteen partial/mock REST routes, one route-only, 233 unimplemented; zero fully schema-complete or fresh-live at the source seal. See VERIFICATION.txt and the version-specific external observation.

## v0.7.0 — 2026-12-27

- Added read-only Guild Role list and single-role typed requests and projections, including required colors, optional tags, nullable fields, uniqueness and requested-ID checks. Permission strings remain opaque decimal metadata; no calculation, grant, evaluation or mutation.
- Added read-only Stage Instance and Application Role Connections Metadata typed contracts, including documented numeric enums, nullable array, optional nullable localization-map presence and canonical/requested ID consistency. No stage/voice session or authorization operation.
- Independent read-metadata consumer covers exact request paths, typed response projections, malformed cases and synthetic facade outcomes. Independent Guild Role oracle verifies both models and synthetic facades. Shared bounded duplicate-member validation retained.
- Twelve partial/mock REST routes, one route-only, 237 unimplemented; zero fully schema-complete or fresh-live at the source seal. See VERIFICATION.txt and the version-specific external observation.

## v0.6.0 — 2026-12-27

- Added `Client.voice_regions()` and `Client.guild_voice_regions(id)`, distinct typed GET paths with the same nullable array response. Required strings/Boolean flags, unique bounded region IDs and exact null/empty distinction are verified without opening any connection.
- Added read-only Guild Vanity URL and Welcome Screen typed route/response models, including optional nullable nested vanity errors, signed int32 values, nullable descriptions, canonical channel IDs and nullable emoji fields.
- Shared bounded duplicate-member validation also protects the newly integrated models. Independent external Voice Region consumer verifies request, projection and refusal fixtures; independent Guild oracle verifies both models and synthetic facades.
- Eight partial/mock REST routes, one route-only, 241 unimplemented; zero fully schema-complete or fresh-live at the source seal. No real guild lookups, authorization, mutations, Voice Gateway sessions or non-REST coverage promotion. See VERIFICATION.txt and the version-specific external observation.

## v0.5.0 — 2026-12-27

- Added `inspect_rest_contract()` for endpoint-independent typed metadata: eight optional rate-limit headers, exact upward millisecond rounding without floating-point early retry, structured 4xx error details and conservative 429 body/header delay. Recognized duplicate, inconsistent and malformed fields fail closed. No request scheduling or automatic replay.
- Independently verified 10 structured responses, 128 decimal millisecond cases and 65 malformed refusals; 47 loopback HTTPS cases.
- Added read-only Guild Widget Settings typed request, Boolean enabled and explicit nullable channel-ID response, and an injected synthetic facade. No actual guild access, updates or authentication.
- REST measurement: four partial/mock, one route-only, 245 unimplemented; zero fully schema-complete or fresh-live. See VERIFICATION.txt and the version-specific external observation.

## v0.4.0 — 2026-12-27

- Complete the documented Gateway Bot success shape with strongly typed session-start metadata: total, remaining, reset-after milliseconds, max-concurrency. Validate nonnegative signed-int32 counts, positive shard/concurrency, remaining no larger than total, and the existing discovery URL policy.
- Add a dedicated optional typed metadata facade `gateway_bot_details()`. The existing flat facade retains its output shape but deliberately rejects old successful responses that omit required session-start fields. Update handcrafted fixtures and consumers accordingly.
- A separate package checks exact request, 5 positive response fixtures, 66 invalid shapes/range cases, and 7 error outcomes. Expand the local TLS fixture coverage with six nested-session negative cases; 42 total cases. No authentication or externally scheduled actions.
- Add the public UserResponse model, 14 fields plus nested optional and nullable data and an explicit `get_user_details(id)` facade rejecting mismatched IDs. Independent tests cover required/nullable fields, integer and ID bounds, nested types, 12 palette values and malformed inputs. No private current-user response implementation.
- Fresh external evidence is reported separately for the public Gateway endpoint, not carried forward from v0.3.0. No fresh-live or fully schema-complete claim at source seal.

## v0.3.0 — 2026-12-27

- Added `Client.get_gateway()` and a separate typed model for unauthenticated gateway discovery; retained the existing `gateway_bot()` facade. Added typed current-user and user-by-ID route constructors, not User response handling.
- Added a certificate-verifying localhost HTTPS fixture, bounded response validation and read-only retry decisions (no automatic retries). No production transport or bot login.
- Added a self-checking, pinned 250-operation REST ledger and a 25-category non-REST catalog; both distinguish inventory from implementation. Adopted MIT for original work; [NOTICE.md](NOTICE.md) preserves Discord’s MIT REST-spec and CC BY-SA 4.0 protocol-documentation terms.
- Added a reproducible offline release check and an opt-in single-request live check for the public Gateway URL. At source seal: 2 partial mock routes, 2 route-only, 0 schema-complete and 0 fresh-live. Consult the release-specific live receipt separately.

## v0.2.0 — 2026-12-27

- Renamed the repository to `discord.blood`; package and namespace `discord`.
- Reorganized source into 14 responsibility-specific Blood modules inspired by mature Discord SDK architecture, using independently written code.
- Added `Client.new()`, `gateway_bot()`, explicit `RestTransport` and synthetic `MockRest` provider.
- Added an independent consumer package and reproducible native import test.
- Verification: 11/11 VM, 11/11 native, 4/4 payload, 12/12 localhost HTTP, 8/8 interaction fixtures, 1/1 facade and 1/1 consumer; zero lint findings.
- Coverage unchanged: 1/250 partial-mock REST routes; 0 complete schema or live routes. HTTPS, full typed REST coverage and Gateway/voice/OAuth remain open.

## v0.1.0 — 2026-12-27

- Initial typed API v10 gateway-bot request, REST error and rate-limit models, minimal command and Components V2 builders, interaction-header validation.
- Published pinned REST inventory: 250 operations across 157 paths, 552 schemas.
- Verification: 9/9 VM, 9/9 native, 4/4 payload, 12/12 localhost HTTP and 8/8 interaction fixtures; zero lint findings.
- Mock-only; no live Discord traffic or credentials.
