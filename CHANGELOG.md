# Changelog

All published versions are experimental pre-releases. Coverage claims reflect documented, tested behavior, not the number of generated endpoints.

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
