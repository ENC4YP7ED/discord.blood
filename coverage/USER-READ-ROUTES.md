# Typed read-only user route construction

The SDK's first two additional typed request-route constructors target documented Discord API v10 operations `get_my_user` and `get_user`. They are original Blood code and make no network request. User snowflakes are canonical decimal strings bounded to unsigned 64-bit values (0 through 18446744073709551615); syntax checks do not imply that a user exists or that access is permitted. The public route constructor revalidates the snowflake even if the public struct was constructed directly. The `@me` route is separate from the numeric user-ID path.

Sources:

- [Discord user resource](https://docs.discord.com/developers/resources/user)
- [Pinned official REST v10 spec](https://github.com/discord/discord-api-spec/blob/860a27080be053cf05dc1a7f810eec5e0631ef43/specs/openapi.json), operation IDs `get_my_user` and `get_user`, schema `SnowflakeType`.

The module exports `UserSnowflake.parse`, `valid_user_snowflake`, `current_user_route`, and `user_by_id_route`. A `UserReadRoute` has the documented operation ID, HTTP method and API v10 path. The current snapshot builds the request path only; it is not plugged into authenticated transport, does not decode user responses, and does not increase schema or live REST coverage counts.

## Try it

Run `./discord-blood user-routes-demo` after `./verify.sh`; it formats both request paths without contacting Discord.

## Pre-integration component verification

A separate checkout of the public SDK commit `5113f1d2372185ee8032a72b69054c5ae9dba52d` with the two additive source modules and the demonstration branch above passed:

- Blood 0.0.23: check, 0 lint findings, 14/14 VM and 14/14 native tests (11 baseline + 3 new suites).
- New suites cover canonical decimal representation, 64-bit overflow boundaries, invalid path/query delimiters, Unicode and malformed IDs, and direct-construction validation.
- 4/4 independent JSON payloads, 12/12 real localhost HTTP fixtures, 8/8 interaction fixtures and 1/1 existing facade test retained.
- 2/2 independent exact request-route outputs against the published ledger.
- External native consumer package builds and produces 1/1 exact existing facade fixture.

No live or credential-bearing Discord connections were made. In that pre-integration snapshot there was one partial/mock route and zero full-schema/live routes; typed User response contracts, transport integration and authorization-specific staging verification remain separate steps.

The demonstration is integrated in v0.3.0. See [the integrated receipt](../VERIFICATION.txt).

In v0.4.0 the separate public User response decoder and explicit transport facade add synthetic request/response tests for the by-ID route only. Current-user /@me remains route-only. See [the UserResponse documentation](USER-RESPONSE.md).
