# Release checks against the public Discord API

This opt-in check covers **GET /api/v10/gateway** only. It is not the authenticated
`GET /gateway/bot` operation, a WebSocket session, a bot login, or a test of a
particular guild. [Discord documents Get Gateway as publicly accessible](https://docs.discord.com/developers/events/gateway#get-gateway).

Build the separate native Blood consumer under `examples/public_gateway`. Use the
binary built from the **exact code being released**, and retain its build/fixture
receipt. Run the offline receipt checks first:

```sh
./verify_public_gateway.sh /absolute/path/to/new-public-gateway
python3 -m unittest discover -s tests -p test_public_gateway_receipt.py
python3 tools/check_public_gateway.py --consumer /absolute/path/to/new-public-gateway --version X.Y.Z --live
```

Replace `X.Y.Z` with the candidate version. No token, private ID, or test server
is needed. The test validates the native SDK's generated method and path, sends
exactly one credential-free HTTPS GET to the fixed official route, and feeds the
bounded UTF-8 response to the native consumer. A separate JSON parser compares
the observed WSS URL. The URL is never followed. The Python standard library is
the network transport in this test, **not** a production-native transport.
The final consumer is an external Blood package: a scoped response provider
feeds the HTTPS envelope into `Client.get_gateway()`. The SDK's native request
construction and response handling are both exercised. A manual browser visit or successful local fixture is not a live SDK pass.

The runner does not follow redirects, replay 429s, or read bot credentials. It
registers only a 200 JSON response with a valid WSS URL, matching native output,
and plausible freshness as a live pass. Stale/cached or otherwise unconfirmed
freshness yields exit 3, not success. Non-200 responses, network errors or invalid
content yield exit 2. On error, fix the cause or record the lane as **blocked**;
do not retry repeatedly or substitute fabricated payloads. Normal SDK unit tests
remain offline.

For each release, record the tag or exact commit, compiler version, binary hash,
test time, route, status, response byte count/digest, and whether the native result
matched. Report fixtures and live checks separately. A read-only live pass says
nothing about mutation, permission, error, OAuth, voice or event-stream behavior.
A new release does not inherit a previous release's live test result. Authenticated
checks belong in a separately authorized disposable test application and guild;
never use user tokens or ordinary production guilds.
