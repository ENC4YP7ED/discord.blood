# Voice region discovery (synthetic read-only SDK example)

The pinned standard v10 API has two GET operations, `list_voice_regions` and
`list_guild_voice_regions`, both returning an array of VoiceRegionResponse or
null. All five item fields are required: id, name, custom, deprecated, optimal.
The SDK provides `Client.voice_regions()` and `Client.guild_voice_regions(id)`
with a caller-supplied RestTransport. This example only uses authored synthetic
data; although called discovery, neither endpoint was contacted. The pinned
OpenAPI describes bot-token authorization for both routes. No real token,
voice session, WebSocket, user/guild data or network request is included.

The typed projection distinguishes valid null, an empty array, and a nonempty
array from malformed input. IDs and display names must be nonempty strings
bounded to 256 bytes by SDK policy, and IDs are unique within each response
list. Lists are limited to 128 items, object/array width to 128, body to 64KiB
and JSON nesting to 16. Booleans require true Boolean values. Duplicate object
keys (including nested unknown fields) are rejected; additive unknown fields
may be dropped from the projection. Guild IDs are canonical decimal unsigned
64-bit snowflakes, checked before route construction. These are conservative
SDK boundaries, not claims about every possible upstream future value.

Run `./verify_voice_regions.sh` to compile the independent Blood package and
exercise exact route construction, valid and malformed response projections,
and synthetic facade behavior. No code from other SDKs is included.

Reference: [Discord standard API v10 OpenAPI](https://github.com/discord/discord-api-spec/blob/860a27080be053cf05dc1a7f810eec5e0631ef43/specs/openapi.json),
`VoiceRegionResponse` and both documented route response schemas. Exact spec SHA256:
151e5dccfa5e3d111fe869c8f13859f17366c40513e7322106357cf38765ead3.
