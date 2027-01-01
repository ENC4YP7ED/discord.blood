# Gateway Bot details: independent Blood package

`Client.new().gateway_bot_details()` uses the documented API v10 Gateway Bot request and a caller-supplied transport. It never authenticates on its own. The separate `gateway_bot` example uses a synthetic envelope provider and no network at all. The SDK's `GatewayBot` now models all required success properties: URL, shard count and all four session-start-limit integers. `GatewayBotOutcome.gateway` is absent on errors.

- The wire integers are bounded to the nonnegative signed-32-bit range documented by the pinned spec. The SDK additionally requires positive shard count and max-concurrency, and remaining starts no larger than total. Zero remaining/total/reset values are permitted.
- `reset_after` represents milliseconds; no local scheduling, Identify, WebSocket, shard creation or rate-bucket implementation follows from the values.
- `parse_gateway()` decodes the shape; `valid_gateway_bot()` separately validates the SDK's semantic range and discovery URL policy. The facade validates before returning metadata. Unknown fields can be ignored to allow additive upstream changes.
- The transport fixture validates strict JSON, framing and TLS independently. The native URL check is a conservative discovery-data policy rather than a complete URI authority parser.
- Legacy `gateway_bot()` returns the existing flat `RestOutcome` but now requires and checks the full mandatory session shape. Old handcrafted two-field success fixtures must be upgraded.

Run `./verify_gateway_bot.sh` using Blood 0.0.30 and Clang. It builds this external package, verifies the exact generated request and checks independently authored positive, missing-field, wrong-type, overflow, semantic and error-response fixtures. No actual bot token or private account data is used. A genuine authenticated integration test needs a separate authorized test application/guild.

Sources: [Gateway Bot and Session Start Limit](https://docs.discord.com/developers/events/gateway#get-gateway-bot), [pinned REST spec](https://github.com/discord/discord-api-spec/blob/860a27080be053cf05dc1a7f810eec5e0631ef43/specs/openapi.json), schemas `GatewayBotResponse` and `GatewayBotSessionStartLimitResponse`.
