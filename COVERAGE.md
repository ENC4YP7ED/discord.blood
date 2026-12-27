# Coverage and release gates

The target includes documented public v10 REST method/path pairs plus official gateway opcodes, dispatch events, interactions/callbacks, webhook event types, voice protocols, OAuth flows/scopes and documented platform-gated surfaces. A platform-gated operation must not be presented as generally available. Do not implement private-client APIs, self-bots, permission bypasses or undocumented endpoints.

REST count is taken from the pinned standard OpenAPI 3.1 file: count unique HTTP method/path pairs, and separately count schemas. The spec itself is a public preview and is not sufficient as a production authority; prefer official docs for discrepancies. The standard and preview snapshots currently have the same route count, but preview schema changes are not assumed equal. Pin updates and track removed/new routes and schema differences as part of the Wednesday/Sunday maintenance cycle.

Status definitions for each inventory record:

- Planned: recognized in a pinned official source.
- Partial/mock verified: implemented subset with a local synthetic test, not guaranteed complete.
- Schema verified: complete documented typed path, required fields and constraints with native, independently generated positive/negative fixtures.
- Authorized staging verified: actual behavior verified separately on an explicitly authorized test account/guild. Never infer from mock results.
- Platform-gated, preview, deprecated, or unsupported: separate categories with official rationale; do not silently discard from inventories or count as complete.

A full coverage claim requires complete stable REST and non-REST inventories, implementation and passing independent verification for every supported record. Report mock and live verification separately and never treat inventory, generated stub, or partial model as implemented coverage. This release's REST progress is 1/250 partial/mock, 0/250 schema complete, and 0/250 live verified. The other inventories are explicitly pending; do not manufacture a combined percentage.

Next:
1. Add complete session metadata, strict schema/UTF-8/JSON boundary, HTTPS mock with verified certificates via reviewed standard transport and safe bounded read-only retry policies.
2. Enumerate gateway opcodes/events, interactions, voice and OAuth inventories from the pinned docs; expand REST route records with fixture references, implementation state and documented constraints.
3. Build the REST transport and typed route models with rate bucket/global cooldowns, cancellation, limits and no blind mutation retries. Implement authenticated staging only under explicit separate authorization.
4. Implement Gateway lifecycle/heartbeat/resume, interactions and component coverage, webhook and OAuth protocol, and voice using appropriate reviewed standard dependencies and privacy controls. Expand fixtures and staging gates.
5. Periodically audit coverage against official changelogs, update the pinned inventory, then test and ship incremental versions with verified results.
