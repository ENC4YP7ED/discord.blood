# Public Get Gateway candidate check

2026-12-27 21:32:04 UTC, candidate code based on `v0.2.0`, before final
release integration. This is **not a live-pass receipt for any released tag**.

- Native Blood 0.0.23 external consumer generated `GET /api/v10/gateway`.
- One credential-free HTTPS GET was sent via the host's normal network path.
- HTTP 200, JSON, 35 response-body bytes. Response SHA-256:
  `615f4c4797965e109891cfc5c1c8f717693e6f51f07d26a9dfbfd99ec54bb491`.
- Same native executable decoded the actual response. Its WSS URL matched
  the independent JSON oracle. Binary SHA-256:
  `c7f82edd8bfafb20b3b8d87c0c9f861d425ad9193619f7bd6a529cd646f9c480`.
- **Freshness unverified**; runner exited 3. Count this as a successful remote
  request/compatible response observation, **not** a fresh live pass or evidence
  of an authenticated Gateway connection. The first run's receipt did not
  distinguish a cache indicator from a stale or absent Date; don't infer which.
- SDK client service wiring was fixture-tested separately. The live consumer used
  the same route builder and response classifier, not a native HTTPS implementation.
- The finalized native consumer subsequently routed the envelope through an explicit
  `RestTransport` provider into `Client.get_gateway()`. That final facade variant
  still requires its own live release check; do not reuse this earlier receipt.
- No token, guild IDs, WebSocket connection, bot session, or mutation.
