# REST inventory regeneration and verification

The checked-in `coverage/rest-v10.json` is a coverage ledger for the standard OpenAPI REST v10 document, not a claim that every route is implemented. The source spec calls itself a preview; public official documentation takes precedence on disagreements, and permission-gated routes must be reviewed separately. Non-REST surfaces (Gateway events, voice, interactions, OAuth) remain separate inventories.

## Verify the current pin

Use a previously fetched, independently SHA-256 verified official spec file, pinned to the commit in the manifest. For the 2026-12-27 baseline:

- Source: [Discord standard OpenAPI](https://raw.githubusercontent.com/discord/discord-api-spec/860a27080be053cf05dc1a7f810eec5e0631ef43/specs/openapi.json).
- Spec commit: `860a27080be053cf05dc1a7f810eec5e0631ef43`.
- Spec SHA-256: `151e5dccfa5e3d111fe869c8f13859f17366c40513e7322106357cf38765ead3`.
- [Discord API documentation](https://github.com/discord/discord-api-docs/tree/391bea74b9b5850901ccc1c61443f7adf31ce5d1), commit `391bea74b9b5850901ccc1c61443f7adf31ce5d1`.

From the repository root, with Python 3 (standard library only):

```sh
python3 tools/rest_inventory.py check --spec /path/to/openapi.json --manifest coverage/rest-v10.json
python3 tools/rest_inventory.py check --spec /path/to/openapi.json --manifest coverage/rest-v10.json \
  --rebuild /path/to/new-rebuilt.json
cmp coverage/rest-v10.json /path/to/new-rebuilt.json
python3 -m unittest discover -s tests -p test_rest_inventory.py -v
```

The check reports the exact unique method/path and operation-ID counts, number of paths, schema definitions, method counts, coverage states and live-test count. It rejects duplicate keys or IDs, missing/extra routes, mistyped counts, invalid states, noncanonical ordering, the wrong spec hash or API version, and unsupported path-item fields rather than silently skipping potentially new routes. `--rebuild` writes a new file without overwriting an existing file.

## Review and refresh an upstream pin

Fetch both the previous and candidate official spec files separately. Verify where they came from and their SHA-256 values; the tool checks the bytes, but does not independently authenticate the git commit or perform a network request. Then:

```sh
python3 tools/rest_inventory.py refresh \
  --old-spec /path/to/old-openapi.json \
  --new-spec /path/to/new-openapi.json \
  --manifest coverage/rest-v10.json \
  --new-spec-commit NEW_SPEC_GIT_SHA40 \
  --new-spec-sha256 NEW_SPEC_SHA256_64 \
  --new-docs-commit NEW_DOCS_GIT_SHA40 \
  --output /path/to/new-rest-v10.json
```

The process validates the old baseline, compares route additions/removals/changed IDs, contract differences including path-level parameters, and added/removed/changed schema definitions. It emits a deterministic candidate and a structured drift report, without editing the original manifest. It rejects changed byte content attributed to the same pinned spec commit.

A structural spec change or documentation-pin change invalidates prior coverage states conservatively: even an unchanged route may depend on a changed shared schema or documentation contract. Re-qualify affected implementations and fixtures after review. Pure JSON formatting changes with a new spec commit preserve coverage states only if the parsed specification and docs pin are unchanged.

Supported ledger states are `not_implemented`, `route_constructed` (typed path only), `mock_candidate` (partial/local), `schema_verified` (schema-complete after independent fixtures), and `live_verified` (separately authorized staging evidence, with `live_tested: true`). The generator never promotes a route on its own. Additional state categories require a deliberate schema change, matching tests and documentation. No live Discord traffic or credentials are required.

## Baseline receipt

Checked the exact pinned source above against the public manifest from `discord.blood` commit `5113f1d2372185ee8032a72b69054c5ae9dba52d`:

- 157 paths, 250 method/path operations with 250 unique IDs, 552 schemas.
- GET 107, POST 45, PATCH 33, PUT 25, DELETE 40.
- 249 not implemented; 1 partial/mock candidate; 0 schema-complete or live-verified.
- Canonical regeneration is byte-for-byte identical (51,232 bytes; SHA-256 `a0eb87960cf1a39398b1d18d56658ada7da4c7f78a72df51dcef84e3f9a0b699`).
- 19 independent fixture/CLI tests passed, including bad inputs, drift and refresh invalidation cases.

This closes the inventory-checking portion of GitHub issue #2 only. Typed REST endpoint coverage remains ongoing.

In v0.3.0 the same official pin yields 246 unimplemented, two typed route constructors and two partial mock routes. No route is recorded as fully schema-qualified or fresh-live at the source seal. See [the integrated receipt](../VERIFICATION.txt).

In v0.4.0, three routes now have partial native request/response mock verification and one remains route-only; the other 246 remain unimplemented. No fully schema-qualified or fresh-live entries are counted. The standard API pin is unchanged.

In v0.5.0 the standard pin is unchanged: four partial/mock, one route-only, 245 unimplemented, zero full-schema and zero fresh-live. Shared header/error contracts add no extra count of implemented REST operations.

In v0.6.0 the standard pin is unchanged: eight partial/mock, one route-only, 241 unimplemented, zero full-schema and zero fresh-live. Newly typed read-only response shape families do not count as fully implemented operation contracts or non-REST runtime features.

In v0.7.0 the standard pin is unchanged: twelve partial/mock, one route-only, 237 unimplemented, zero full-schema and zero fresh-live. New role, stage and role-connection metadata projections do not add authorization/session/runtime coverage.

In v0.8.0 the standard pin is unchanged: sixteen partial/mock, one route-only, 233 unimplemented, zero full-schema and zero fresh-live. Standard sticker pack and guild emoji projections add no asset/media access or runtime permission coverage.

In v0.9.0 the standard pin is unchanged: twenty-one partial/mock, one route-only, 228 unimplemented, zero full-schema and zero fresh-live. Application Emoji and Guild/generic Sticker metadata do not authorize any asset access or mutation.

In v0.10.0 the standard pin is unchanged: twenty-five partial/mock, one route-only, 224 unimplemented, zero full-schema and zero fresh-live. Soundboard metadata and Guild Preview projections add no voice, media, account or authorization coverage. Guild feature enum drift from the documentation is explicitly tracked.

In v0.11.0 the standard pin is unchanged: twenty-seven partial/mock, one route-only, 222 unimplemented, zero full-schema and zero fresh-live. Guild Widget JSON and Onboarding metadata do not authorize any actual lookup, identity resolution, URL following, membership, selection or grants. The onboarding optionality discrepancy and the earlier GuildFeatures discrepancy are explicit partial limits.

In v0.12.0 the standard pin is unchanged: thirty-one partial/mock, one route-only, 218 unimplemented, zero full-schema and zero fresh-live. Four global/guild Application Command core read-only models handle the optionless subset; nonempty option trees remain unsupported and no registration, execution or permissions are implemented.

In v0.13.0 the standard pin and exact REST manifest bytes are unchanged: thirty-one partial/mock, one route-only, 218 unimplemented, zero full-schema and zero fresh-live. Typed detailed option trees extend the four existing Application Command read routes without counting them again. Full operation-specific contracts, authorized staging and registration/interaction execution remain outstanding.

In v0.14.0 the standard pin is unchanged: thirty-three partial/mock, one route-only, 216 unimplemented, zero full-schema and zero fresh-live. Two read-only nonrecurring Guild Scheduled Event core routes add typed metadata and a conservative timestamp projection. Recurrence, exceptions, RSVP and full operation contracts remain incomplete; no event scheduling or actual user/guild access.

In v0.15.0 the standard pin and exact REST manifest bytes are unchanged: thirty-three partial/mock, one route-only, 216 unimplemented, zero full-schema and zero fresh-live. Typed recurrence and exception details improve existing event list/get depth without counting new routes. Non-null RSVP, complete operation contracts, recurrence expansion and actual event/attendee actions remain unsupported.

In v0.16.0 the standard pin is unchanged: thirty-five partial/mock, one route-only, 214 unimplemented, zero full-schema and zero fresh-live. Two ordinary read-only Guild Channel HTTP core routes gain typed request/response and synthetic facade fixtures. Private/DM/thread variants, unprojected metadata, complete operation contracts and actual access remain out of scope.

In v0.17.0 the standard pin is unchanged: thirty-six partial/mock, one route-only, 213 unimplemented, zero full-schema and zero fresh-live. One ordinary read-only Guild HTTP core route gains typed display/aggregate request/response and synthetic facade fixtures. Owner/member/permissions, unprojected metadata, complete operation contracts and actual access remain out of scope.

In v0.18.0 the standard pin is unchanged: thirty-seven partial/mock, one route-only, 212 unimplemented, zero full-schema and zero fresh-live. One public single Guild Template core read route adds bounded code, typed display/usage/timestamps and limited snapshot projection with synthetic facade fixtures. The permission-gated template list, creator/role/channel snapshots, full operation contracts, actual lookup and import/sync remain unsupported.

In v0.19.0 the standard pin is unchanged: thirty-eight partial/mock, one route-only, 211 unimplemented, zero full-schema and zero fresh-live. One public Guild Widget PNG read route adds five optional typed styles and a distinct synthetic binary response framing metadata projection. No full PNG decode/conformance, image bytes, actual widget image fetch, full operation contract or live transport.

In v0.20.0 the standard pin is unchanged: thirty-nine partial/mock, one route-only, 210 unimplemented, zero full-schema and zero fresh-live. One ordinary public Guild Invite display GET adds typed bounded identifier/query and code-omitting display/expiry/aggregate projection via synthetic facade. Private, guest, target/event/role-assignment variants, actual code lookup/join, full operation contract and privileged operations remain unsupported.

In v0.21.0 the standard pin and exact REST manifest bytes are unchanged: thirty-nine partial/mock, one route-only, 210 unimplemented, zero full-schema and zero fresh-live. Existing two ordinary Guild Channel HTTP GETs gain additive passive forum/media tag/default-reaction display depth. Legacy core API unchanged; moderated value never projected or used, no applied tags, search/default tag settings, actual channel lookup or mutations.

In v0.22.0 the standard pin and exact REST manifest bytes are unchanged: thirty-nine partial/mock, one route-only, 210 unimplemented, zero full-schema and zero fresh-live. Additive Guild Preview scalar display metadata reconciles the documented feature-label source drift and optional nullable home_header on the existing route without counting it again. The original strict preview and nested validator are unchanged; no nested identity projection, actual lookup, permission semantics or complete operation contract.

In v0.23.0 the standard pin and exact REST manifest bytes are unchanged: thirty-nine partial/mock, one route-only, 210 unimplemented, zero full-schema and zero fresh-live. Standalone compact Sticker Item display and raw-array fixtures are independent local submodel coverage only. No message envelope or operation, asset lookup, actual API, rendering, mutation or additional REST route.

In v0.24.0 the standard pin and exact REST manifest bytes are unchanged: thirty-nine partial/mock, one route-only, 210 unimplemented, zero full-schema and zero fresh-live. Standalone passive Component Emoji display is separately tracked local submodel coverage only, with nullable-ID documentation compatibility. No component envelope/action, reaction, asset lookup, actual API, rendering, mutation or additional REST route.

In v0.25.0 the standard pin and exact REST manifest bytes are unchanged: thirty-nine partial/mock, one route-only, 210 unimplemented, zero full-schema and zero fresh-live. Standalone passive display localization dictionary and exact-locale fallback helpers validate bounded display metadata and documented locale restriction locally. No new command envelope, registration/action, account locale inference or actual API, and no new REST route credit.

In v0.26.0 the standard pin and exact REST manifest bytes are unchanged: thirty-nine partial/mock, one route-only, 210 unimplemented, zero full-schema and zero fresh-live. Standalone passive rich-embed text display projection is independently verified local submodel coverage only. No full embed/message schema, message envelope or outbound payload, media/link/identity access, permission, actual API, action or new REST route credit.
