# Non-REST protocol inventory (issue #3)

This is a documentation coverage baseline, not a network implementation. Native Blood SDK runtime remains unchanged by this artifact. Separate denominators prevent REST, event names, opcodes, enum values, and lifecycle phases from being conflated. All records have zero implemented/mock/live coverage by this inventory's definition; existing partial interaction header and component builders are not full protocol/schema coverage.

Official source: [discord/discord-api-docs at `391bea74`](https://github.com/discord/discord-api-docs/tree/391bea74b9b5850901ccc1c61443f7adf31ce5d1). The catalog records each source path, exact Git blob SHA, and heading/anchor. No upstream implementation code or documentation prose is included; the wire names, numerical IDs, access categories and concise original notes are metadata.

## Independent denominators

| Category | Cataloged | Fully implemented | Mock verified | Live verified |
|---|---:|---:|---:|---:|
| gateway opcodes | 13 | 0 | 0 | 0 |
| gateway close codes | 14 | 0 | 0 | 0 |
| gateway send events | 8 | 0 | 0 | 0 |
| gateway receive events | 82 | 0 | 0 | 0 |
| voice opcodes | 24 | 0 | 0 | 0 |
| voice close codes | 16 | 0 | 0 | 0 |
| voice gateway versions | 8 | 0 | 0 | 0 |
| voice encryption modes | 7 | 0 | 0 | 0 |
| interaction types | 5 | 0 | 0 | 0 |
| interaction contexts | 3 | 0 | 0 | 0 |
| interaction callbacks | 9 | 0 | 0 | 0 |
| component types | 24 | 0 | 0 | 0 |
| application command types | 4 | 0 | 0 | 0 |
| application command option types | 11 | 0 | 0 | 0 |
| entry point handler types | 2 | 0 | 0 | 0 |
| application command permission types | 3 | 0 | 0 | 0 |
| application installation types | 2 | 0 | 0 | 0 |
| application event webhook status | 3 | 0 | 0 | 0 |
| oauth scopes | 29 | 0 | 0 | 0 |
| webhook types | 2 | 0 | 0 | 0 |
| webhook event types | 12 | 0 | 0 | 0 |
| oauth flows | 6 | 0 | 0 | 0 |
| oauth lifecycle | 5 | 0 | 0 | 0 |
| gateway intents | 21 | 0 | 0 | 0 |
| voice protocol stages | 10 | 0 | 0 | 0 |

The 82 documented Gateway receive labels contain three control events and 79 dispatch candidates derived from the official naming convention; the opcode inventory is separate. Dispatch payload-field schemas, complete DAVE/MLS state machines, voice codec/network implementation, full interaction callback validation, OAuth consent/token transport and webhook signature verification are open. Voice stages and OAuth variants are explicit work-breakdown denominators rather than additional wire opcodes. Do not sum categories into a single percent. Deprecated/unavailable/partner-only records are retained with status rather than silently treated as accessible.

## Verification

```sh
python3 scripts/verify_protocol.py
python3 scripts/test_protocol_inventory.py
# With the exact official docs checkout available locally:
python3 scripts/verify_protocol.py --docs /path/to/discord-api-docs
```

The third command independently recomputes Git blob hashes and compares every table-derived key/name and relevant directions, numeric values and component contexts. Hand-curated lifecycle/section entries are checked against the source anchors. No network request, bot account or real secret is needed for either verifier. Updating the authoritative pin and corresponding expected denominators requires review if upstream changes.
